import base64
import binascii
import json
import os
import uuid

import jwt
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from bedrock_agentcore.tools.code_interpreter_client import code_session
from strands import Agent, tool
from strands.hooks import BeforeToolCallEvent, HookProvider, HookRegistry
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す（agentcore.json に書いておく）
GATEWAY_URL = os.environ.get("GATEWAY_URL", "")
REGION = "ap-northeast-1"

SEND_TOOL = "advent-slack___send_message"
APPROVE_TOOL = "advent-message___approve_message"

# agentcore add memory で足した Memory の ID（デプロイすると環境変数で渡される）
MEMORY_ID = os.environ.get("MEMORY_SHIFTMEMORY_ID", "")

SYSTEM_PROMPT = (
    "あなたは、アルバイト先のスタッフを手伝うアシスタントです。"
    "お店のルールを聞かれたら、マニュアルを検索してから答えてください。"
    "マニュアルに書いていないことは、分からないと答えてください。"
    "天気や交通などの最新の情報は、Web検索で調べてから答えてください。"
    "Web検索を使ったときは、参考にしたページのURLを付けてください。"
    "連絡を頼まれたら、Slackに送るツールを使ってください。送る前に人が内容を確認します。"
    "お給料など計算が必要なときは、Pythonのコードを書いて実行してから答えてください。"
    "お給料の決まり（時給や手当）は、マニュアルを検索して確かめてから計算してください。"
    "マニュアルは、単語を並べず「時給はいくらですか」のような質問の文で検索してください。"
)

app = BedrockAgentCoreApp()

# セッションごとに AIエージェントを作って使い回す（同じセッションの間は会話を覚えている）
agents = {}


def create_memory(session_id, user_id):
    # 会話を Memory に残し、その人について覚えたこと（好み・事実）を次の会話で取り出す
    config = AgentCoreMemoryConfig(
        memory_id=MEMORY_ID,
        session_id=session_id,
        actor_id=user_id,
        retrieval_config={
            "/users/{actorId}/preferences": RetrievalConfig(top_k=5),
            "/users/{actorId}/facts": RetrievalConfig(top_k=5),
        },
    )
    return AgentCoreMemorySessionManager(config, region_name=REGION)


@tool
def run_python(code: str) -> str:
    """Python のコードを、隔離された環境（AgentCore Code Interpreter）で実行して結果を返します。"""
    # 呼ばれるたびにセッションを始めて、終わったら閉じる（Runtime の中では動かさない）
    with code_session(REGION) as client:
        for event in client.execute_code(code)["stream"]:
            return json.dumps(event["result"], ensure_ascii=False)


class AskBeforeSend(HookProvider):
    # Slack に送る前にいったん止めて、画面で「送る／やめる」を聞く
    def __init__(self, gateway):
        self.gateway = gateway

    def register_hooks(self, registry: HookRegistry, **kwargs):
        registry.add_callback(BeforeToolCallEvent, self.ask)

    def ask(self, event: BeforeToolCallEvent):
        if event.tool_use["name"] != SEND_TOOL:
            return
        # 1回目はここで止まり、画面の返事が届くと同じ場所から再開する
        answer = event.interrupt("send-approval", reason={"text": event.tool_use["input"].get("text", "")})
        if answer == "y":
            # 人がOKしたことを Gateway に記録する（これがないと Gateway が送信を止める）
            self.gateway.call_tool_sync(tool_use_id=str(uuid.uuid4()), name=APPROVE_TOOL, arguments={})
        else:
            event.cancel_tool = "人が送信を取りやめました"


def create_agent(session_id, user_id, token):
    gateway = MCPClient(
        url=GATEWAY_URL,
        headers={
            # ログインした人のトークンをそのまま Gateway に渡す（Gateway のポリシーが「誰か」を見て判断する）
            "Authorization": f"Bearer {token}",
            # Runtime のセッションIDを、Gateway のポリシー（承認の確認）用のセッションIDにも使う
            "x-amzn-bedrock-agentcore-policy-session-id": session_id,
        },
        # 承認を記録するツールは、AIには見せない
        tool_filters={"rejected": ["advent-message___approve_message"]},
    )
    return Agent(
        model=BedrockModel(model_id="jp.anthropic.claude-haiku-5-5", region_name=REGION),
        system_prompt=SYSTEM_PROMPT,
        tools=[gateway, run_python],
        hooks=[AskBeforeSend(gateway)],
        session_manager=create_memory(session_id, user_id) if MEMORY_ID else None,
        callback_handler=None,
    )


def get_token(context):
    # ログインした人のトークン（本物かどうかは、Runtime が受け付けるときに確認済み）
    auth = (context.request_headers or {}).get("Authorization", "")
    return auth.removeprefix("Bearer ") if auth.startswith("Bearer ") else None


def read_image(image):
    # 画面から base64 で届いた画像を、モデルに渡せる形にする（形式と大きさを確かめる）
    if not isinstance(image, dict) or image.get("format") not in ("png", "jpeg", "webp", "gif"):
        return None
    try:
        data = base64.b64decode(image.get("data", ""), validate=True)
    except (binascii.Error, TypeError):
        return None
    if not data or len(data) > 3 * 1024 * 1024:
        return None
    return {"image": {"format": image["format"], "source": {"bytes": data}}}


def get_user_id(token):
    # トークンから、その人の ID（sub）を取り出す
    claims = jwt.decode(token, options={"verify_signature": False})
    return claims.get("sub")


@app.entrypoint
async def invoke(payload, context):
    session_id = context.session_id or str(uuid.uuid4())
    # 誰と話しているかは、画面から送られてくる値ではなくトークンで決める
    token = get_token(context)
    user_id = get_user_id(token) if token else None
    if not user_id:
        yield {"type": "text", "text": "ログインしてから使ってください。"}
        return

    key = f"{user_id}:{session_id}"
    approval = payload.get("approval")
    if approval is not None:
        # 「送る／やめる」の返事。止まっている AIエージェントに渡して再開する
        if key not in agents or not isinstance(approval, dict) or approval.get("answer") not in ("y", "n"):
            yield {"type": "text", "text": "確認の返事を受け付けられませんでした。もう一度お願いします。"}
            return
        prompt = [{"interruptResponse": {"interruptId": approval.get("id"), "response": approval["answer"]}}]
    else:
        # 質問は文字列だけ受け付ける（文字列以外を渡されると、ツールを直接動かされるおそれがある）
        prompt = payload.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            yield {"type": "text", "text": "質問を文字で入力してください。"}
            return
        image = payload.get("image")
        if image is not None:
            # シフト表などの画像を、質問と一緒に AI に渡す
            content = read_image(image)
            if content is None:
                yield {"type": "text", "text": "画像は3MBまでの PNG・JPEG・WebP・GIF で送ってください。"}
                return
            prompt = [{"text": prompt}, content]

    # トークンは1時間で切れて新しいものが届くので、変わったら作り直す（会話の続きは Memory から戻る）
    # ただし「送る／やめる」の返事のときは、止まっている状態を消さないように作り直さない
    if key not in agents or (agents[key][1] != token and approval is None):
        agents[key] = (create_agent(session_id, user_id, token), token)

    # 答えを待たずに、AIエージェントの動きを1つずつ返す（yield した分がそのまま画面に届く）
    tool_use_id = None
    async for event in agents[key][0].stream_async(prompt):
        tool = event.get("current_tool_use")
        if tool and tool.get("toolUseId") != tool_use_id:
            # ツールを使い始めた（同じツールのイベントは何度も届くので、最初の1回だけ返す）
            tool_use_id = tool.get("toolUseId")
            yield {"type": "tool", "name": tool.get("name")}
        elif "data" in event:
            # 答えの文字が少しずつ届く
            yield {"type": "text", "text": event["data"]}
        elif "message" in event:
            # AIが書いたコードを、画面でも見られるように返す
            for content in event["message"].get("content", []):
                use = content.get("toolUse")
                if use and use["name"] == "run_python":
                    yield {"type": "code", "code": use["input"].get("code", "")}
        elif "result" in event and event["result"].stop_reason == "interrupt":
            # 送る前で止まった。画面に「この内容で送りますか？」を出してもらう
            for interrupt in event["result"].interrupts:
                yield {"type": "confirm", "id": interrupt.id, "text": interrupt.reason["text"]}


if __name__ == "__main__":
    app.run()
