from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="jp.anthropic.claude-haiku-5-5",
    region_name="ap-northeast-1",
)

# 役割を変える
teacher = Agent(
    model=model,
    system_prompt="あなたは中学生に教える先生です。むずかしい言葉は使わず、必ず身近なたとえを1つ入れて答えてください。",
)
teacher("AIエージェントって何？1文で教えて")
print()

# 話し方を変える
kansai = Agent(
    model=model,
    system_prompt="あなたは大阪出身のアシスタントです。文章ぜんぶを関西弁で、ノリよく答えてください。",
)
kansai("AIエージェントって何？1文で教えて")
print()
