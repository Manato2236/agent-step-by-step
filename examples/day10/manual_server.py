"""アルバイトマニュアルの検索を、MCPサーバーとして公開する。"""

import os

import boto3
from mcp.server.mcpserver import MCPServer

# ナレッジベースのIDは、環境変数 KNOWLEDGE_BASE_ID で渡す
KNOWLEDGE_BASE_ID = os.environ["KNOWLEDGE_BASE_ID"]

bedrock_agent_runtime = boto3.client("bedrock-agent-runtime", region_name="ap-northeast-1")

mcp = MCPServer("manual")


@mcp.tool()
def search_manual(query: str) -> str:
    """アルバイトマニュアルを検索して、関係のありそうな部分を返す。
    シフト、休み方、服装、休憩、まかない、閉店作業など、お店のルールを聞かれたときに使う。

    Args:
        query: 調べたいこと（例：シフトを代わってほしいときの決まり）
    """
    response = bedrock_agent_runtime.retrieve(
        knowledgeBaseId=KNOWLEDGE_BASE_ID,
        retrievalQuery={"text": query},
    )

    results = response["retrievalResults"]
    if not results:
        return "マニュアルに関係のありそうな部分は見つかりませんでした。"
    return "\n\n---\n\n".join(result["content"]["text"] for result in results[:3])


if __name__ == "__main__":
    mcp.run(transport="stdio")
