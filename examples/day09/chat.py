import os

import boto3
from strands import Agent, tool
from strands.models import BedrockModel

# ナレッジベースのIDは、環境変数 KNOWLEDGE_BASE_ID で渡す
KNOWLEDGE_BASE_ID = os.environ["KNOWLEDGE_BASE_ID"]

bedrock_agent_runtime = boto3.client("bedrock-agent-runtime", region_name="ap-northeast-1")


@tool
def search_manual(query: str) -> str:
    """まなてぃカフェのアルバイトマニュアルを検索して、関係のありそうな部分を返す。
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


model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(
    model=model,
    system_prompt=(
        "あなたは、まなてぃカフェで働くアルバイトの質問に答えるアシスタントです。"
        "お店のルールを聞かれたら、必ずマニュアルを検索してから答えてください。"
        "マニュアルに書いていないことは、分からないと答えてください。"
    ),
    tools=[search_manual],
)

if __name__ == "__main__":
    print("まなてぃカフェのマニュアルに答えるチャットです。終わるときは exit と入力してください。")
    while True:
        question = input("\nあなた > ")
        if question.strip() == "exit":
            break
        agent(question)
        print()
