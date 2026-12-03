from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

prompts = {
    "あいまい": "あなたは中学生に教える先生です。むずかしい言葉は使わず、身近なたとえを入れて答えてください。",
    "はっきり": "あなたは中学生に教える先生です。むずかしい言葉は使わず、必ず身近なたとえを1つ入れて答えてください。",
}

for name, system_prompt in prompts.items():
    print(f"===== {name} =====")
    for i in range(10):
        # callback_handler=None で画面に流す仕組みをオフにして、printでまとめて表示
        agent = Agent(model=model, system_prompt=system_prompt, callback_handler=None)
        result = agent("AIエージェントって何？1文で教えて")
        print(f"{i + 1}: {result}".strip())
