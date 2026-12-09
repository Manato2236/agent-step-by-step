import os
import sys

from mcp import StdioServerParameters, stdio_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# manual_server.py を別のプロセスとして起動し、標準入出力（stdio）でつなぐ
manual_server = MCPClient(
    lambda: stdio_client(
        StdioServerParameters(
            command=sys.executable,
            args=["manual_server.py"],
            # サーバー側でも使う環境変数を渡す
            env={key: os.environ[key] for key in ("KNOWLEDGE_BASE_ID", "AWS_PROFILE") if key in os.environ},
        )
    )
)

model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(
    model=model,
    system_prompt=(
        "あなたは、アルバイト先のマニュアルについての質問に答えるアシスタントです。"
        "お店のルールを聞かれたら、必ずマニュアルを検索してから答えてください。"
        "マニュアルに書いていないことは、分からないと答えてください。"
    ),
    tools=[manual_server],  # ← ツールの代わりに、MCPクライアントを渡す
)

if __name__ == "__main__":
    agent("シフトを代わってほしいときは、どうすればいいですか？")
    print()
