"""質問のたびに新しいエージェントを作る（＝会話を覚えていない）版。chat.py と比べる用。"""

from strands import Agent

from chat import agent as base_agent, model, search_manual  # chat.py のものをそのまま使う

print("会話を覚えていない版です。終わるときは exit と入力してください。")
while True:
    question = input("\nあなた > ")
    if question.strip() == "exit":
        break
    # 質問のたびにエージェントを作り直すので、前の会話は残らない
    agent = Agent(
        model=model,
        system_prompt=base_agent.system_prompt,
        tools=[search_manual],
    )
    agent(question)
    print()
