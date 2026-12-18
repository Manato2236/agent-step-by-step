import os
import uuid

from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す（agentcore.json に書いておく）
GATEWAY_URL = os.environ.get("GATEWAY_URL", "")
REGION = "ap-northeast-1"

# agentcore add memory で足した Memory の ID（デプロイすると環境変数で渡される）
MEMORY_ID = os.environ.get("MEMORY_SHIFTMEMORY_ID", "")

SYSTEM_PROMPT = (
    "あなたは、アルバイト先のスタッフを手伝うアシスタントです。"
    "お店のルールを聞かれたら、マニュアルを検索してから答えてください。"
    "マニュアルに書いていないことは、分からないと答えてください。"
    "天気や交通などの最新の情報は、Web検索で調べてから答えてください。"
    "Web検索を使ったときは、参考にしたページのURLを付けてください。"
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


def create_agent(session_id, user_id):
    gateway = MCPClient(
        lambda: aws_iam_streamablehttp_client(
            endpoint=GATEWAY_URL,
            aws_region=REGION,
            aws_service="bedrock-agentcore",
            # Runtime のセッションIDを、Gateway のポリシー（承認の確認）用のセッションIDにも使う
            headers={"x-amzn-bedrock-agentcore-policy-session-id": session_id},
        ),
        # 承認を記録するツールは、AIには見せない
        tool_filters={"rejected": ["advent-message___approve_message"]},
    )
    return Agent(
        model=BedrockModel(model_id="jp.anthropic.claude-haiku-5-5", region_name=REGION),
        system_prompt=SYSTEM_PROMPT,
        tools=[gateway],
        session_manager=create_memory(session_id, user_id) if MEMORY_ID else None,
        callback_handler=None,
    )


@app.entrypoint
async def invoke(payload, context):
    session_id = context.session_id or str(uuid.uuid4())
    # 誰と話しているか（20日目にログインした人のIDに置き換える）
    user_id = payload.get("user_id", "guest")
    if session_id not in agents:
        agents[session_id] = create_agent(session_id, user_id)

    # 答えを待たずに、AIエージェントの動きを1つずつ返す（yield した分がそのまま画面に届く）
    tool_use_id = None
    async for event in agents[session_id].stream_async(payload.get("prompt", "")):
        tool = event.get("current_tool_use")
        if tool and tool.get("toolUseId") != tool_use_id:
            # ツールを使い始めた（同じツールのイベントは何度も届くので、最初の1回だけ返す）
            tool_use_id = tool.get("toolUseId")
            yield {"type": "tool", "name": tool.get("name")}
        elif "data" in event:
            # 答えの文字が少しずつ届く
            yield {"type": "text", "text": event["data"]}


if __name__ == "__main__":
    app.run()
