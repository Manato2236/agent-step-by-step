"""2回質問したあと、エージェントが覚えている会話（agent.messages）の中身を表示する。"""

from chat import agent

agent("シフトを代わってほしいときは、どうすればいいですか？")
print()
agent("それって、前日の夜9時になっちゃったらどうなりますか？")
print()

print(f"\n----- 覚えている会話（{len(agent.messages)}件） -----")
for message in agent.messages:
    for content in message["content"]:
        if "text" in content:
            kind = "文章"
            body = content["text"]
        elif "toolUse" in content:
            kind = "ツールを使う"
            body = f'{content["toolUse"]["name"]} {content["toolUse"]["input"]}'
        elif "toolResult" in content:
            kind = "ツールの結果"
            body = content["toolResult"]["content"][0].get("text", "")
        else:
            continue
        print(f'{message["role"]:9} {kind:6} {body[:30].replace(chr(10), " ")}…')
