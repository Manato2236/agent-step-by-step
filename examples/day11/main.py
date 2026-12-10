import os

from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# Gateway の URL は、環境変数 GATEWAY_URL で渡す
GATEWAY_URL = os.environ["GATEWAY_URL"]

# Gateway に、IAM の署名（SigV4）を付けてつなぐ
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
        "あなたは、最新の情報を調べて答えるアシスタントです。"
        "新しい出来事や最近の発表について聞かれたら、Web検索で調べてから答えてください。"
        "答えには、参考にしたページのURLを付けてください。"
    ),
    tools=[gateway],
)

if __name__ == "__main__":
    agent("re:Invent 2026 で発表された Amazon Bedrock AgentCore の新機能を、3つだけ1行ずつ教えてください。")
    print()
