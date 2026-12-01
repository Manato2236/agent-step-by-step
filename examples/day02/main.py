import boto3

client = boto3.client("bedrock-runtime", region_name="ap-northeast-1")

response = client.converse(
    modelId="jp.anthropic.claude-haiku-5-5",
    messages=[
        {"role": "user", "content": [{"text": "AIエージェントって何？1文で教えて"}]},
    ],
)

print(response["output"]["message"]["content"][0]["text"])
