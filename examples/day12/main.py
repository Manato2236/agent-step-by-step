import os
import sys

from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す
GATEWAY_URL = os.environ["GATEWAY_URL"]

# Gateway に、IAM の署名（SigV4）を付けてつなぐ（11日目と同じ）
gateway = MCPClient(
    lambda: aws_iam_streamablehttp_client(
        endpoint=GATEWAY_URL,
        aws_region="ap-northeast-1",
        aws_service="bedrock-agentcore",
    )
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
)

if __name__ == "__main__":
    # 質問は、コマンドの引数で渡す
    agent(sys.argv[1])
    print()
