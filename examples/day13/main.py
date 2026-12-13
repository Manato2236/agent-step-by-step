import os
import sys

from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す
GATEWAY_URL = os.environ["GATEWAY_URL"]

# 使うモデルは、環境変数 MODEL_ID で切り替えられるようにする（12日目までは Claude Haiku 5.5）
MODEL_ID = os.environ.get("MODEL_ID", "jp.anthropic.claude-haiku-5-5")

gateway = MCPClient(
    lambda: aws_iam_streamablehttp_client(
        endpoint=GATEWAY_URL,
        aws_region="ap-northeast-1",
        aws_service="bedrock-agentcore",
    )
)

model = BedrockModel(
    model_id=MODEL_ID,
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
)

if __name__ == "__main__":
    agent(sys.argv[1])
    print()
