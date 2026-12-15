import os
import uuid

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す（agentcore.json に書いておく）
GATEWAY_URL = os.environ.get("GATEWAY_URL", "")
REGION = "ap-northeast-1"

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


def create_agent(session_id):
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
        callback_handler=None,
    )


@app.entrypoint
def invoke(payload, context):
    session_id = context.session_id or str(uuid.uuid4())
    if session_id not in agents:
        agents[session_id] = create_agent(session_id)

    result = agents[session_id](payload.get("prompt", ""))
    return {"answer": str(result)}


if __name__ == "__main__":
    app.run()
