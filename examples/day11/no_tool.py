from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

agent = Agent(model=model)

if __name__ == "__main__":
    agent("re:Invent 2026 で発表された Amazon Bedrock AgentCore の新機能を、3つだけ1行ずつ教えてください。")
    print()
