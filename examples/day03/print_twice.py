from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(model=model)
print(agent("「こんにちは」とだけ返して"))
