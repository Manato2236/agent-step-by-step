"""質問に答えたあと、どのツールをどんな言葉で呼んだかを表示する。"""

import sys

from main import agent

agent(sys.argv[1])
print()
print("----- 使ったツール -----")

# 会話の履歴（9日目）から、ツールを呼んだところだけを取り出す
for message in agent.messages:
    for content in message["content"]:
        if "toolUse" in content:
            print(content["toolUse"]["name"], content["toolUse"]["input"])
