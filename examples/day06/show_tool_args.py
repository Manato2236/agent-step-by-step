"""エージェントに依頼して、AIがツールに渡した引数を表示する。

使い方:
    python show_tool_args.py "~/work/todo-app の今日の日報を書いて"
"""

import json
import sys

from main import agent

agent(sys.argv[1])
print()

print("----- AIがツールに渡した引数 -----")
for message in agent.messages:
    for content in message.get("content", []):
        if "toolUse" in content:
            tool_use = content["toolUse"]
            print(tool_use["name"], json.dumps(tool_use["input"], ensure_ascii=False))
