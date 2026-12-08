"""chat.py のチャットで、AIが今なにをしているかを分かる言葉で表示する版。"""

from strands import Agent

from chat import agent as base_agent, model, search_manual  # chat.py のものをそのまま使う

# ツールの名前を、使う人に分かる言葉に置きかえる
TOOL_LABELS = {"search_manual": "マニュアルを調べています"}


def show_progress(**kwargs):
    # ツールを使い始めたら、今やっていることを表示する
    tool_use = kwargs.get("event", {}).get("contentBlockStart", {}).get("start", {}).get("toolUse")
    if tool_use:
        print(f"\n（{TOOL_LABELS.get(tool_use['name'], tool_use['name'])}…）\n", flush=True)

    # 答えの文字は、届いた分からすぐ表示する
    if kwargs.get("data"):
        print(kwargs["data"], end="", flush=True)


agent = Agent(
    model=model,
    system_prompt=base_agent.system_prompt,
    tools=[search_manual],
    callback_handler=show_progress,
)

if __name__ == "__main__":
    print("まなてぃカフェのマニュアルに答えるチャットです。終わるときは exit と入力してください。")
    while True:
        question = input("\nあなた > ")
        if question.strip() == "exit":
            break
        agent(question)
        print()
