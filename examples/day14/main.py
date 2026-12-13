import os
import sys
import uuid

from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient
from strands.vended_interventions.hitl import HumanInTheLoop

# Gateway の URL は、環境変数 GATEWAY_URL で渡す
GATEWAY_URL = os.environ["GATEWAY_URL"]

SEND_TOOL = "advent-message___send_message"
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


def ask(prompt):
    # そのままだと日本語が \u5e97 のように表示されるので、読める文字に戻して見せる
    print(prompt.encode().decode("unicode_escape"))
    answer = input("この内容で送ってもいいですか？ (y/n): ")
    if answer == "y":
        # 人がOKしたことを Gateway に記録する（これがないと Gateway が送信を止める）
        gateway.call_tool_sync(tool_use_id=str(uuid.uuid4()), name=APPROVE_TOOL, arguments={})
    return answer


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
    # 連絡を送るツールだけ、実行の前に人に確認する
    interventions=[HumanInTheLoop(allowed_tools=["*", f"!{SEND_TOOL}"], ask=ask)],
)

if __name__ == "__main__":
    agent(sys.argv[1])
    print()
