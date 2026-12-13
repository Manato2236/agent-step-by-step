import os
import sys
import uuid

from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す
GATEWAY_URL = os.environ["GATEWAY_URL"]

APPROVE_TOOL = "advent-message___approve_message"

# 1回の実行を1つのセッションにする（Gateway は、このセッションの中で承認があったかを見る）
SESSION_ID = str(uuid.uuid4())

gateway = MCPClient(
    lambda: aws_iam_streamablehttp_client(
        endpoint=GATEWAY_URL,
        aws_region="ap-northeast-1",
        aws_service="bedrock-agentcore",
        headers={"x-amzn-bedrock-agentcore-policy-session-id": SESSION_ID},
    ),
    # 承認を記録するツールは、AIには見せない
    tool_filters={"rejected": [APPROVE_TOOL]},
)



model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(
    model=model,
    system_prompt=(
        "あなたは、アルバイト先のスタッフを手伝うアシスタントです。"
        "お店のルールを聞かれたら、マニュアルを検索してから答えてください。"
        "マニュアルに書いていないことは、分からないと答えてください。"
        "天気や交通などの最新の情報は、Web検索で調べてから答えてください。"
        "Web検索を使ったときは、参考にしたページのURLを付けてください。"
    ),
    tools=[gateway],
    # interventions を付けない（人に確認しない）
)

if __name__ == "__main__":
    agent(sys.argv[1])
    print()
