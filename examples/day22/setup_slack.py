"""Slack の Bot トークンを AgentCore Identity に預けて、Gateway に Slack のターゲットを足す

使い方（値は環境変数で渡す。トークンをコードやファイルに書かない）:
  export SLACK_BOT_TOKEN=xoxb-...
  export SLACK_CHANNEL_ID=C...
  export GATEWAY_ID=<Gateway の ID>
  python setup_slack.py

※ API で作ったターゲットの分は、Gateway のロールに権限が自動で付かない。
  GetWorkloadAccessToken・GetResourceApiKey・このキーのシークレットの GetSecretValue を自分で付ける。
  https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-outbound-auth.html
"""
import os
from pathlib import Path

import boto3

client = boto3.client("bedrock-agentcore-control", region_name="ap-northeast-1")

# 1. Bot トークンを AgentCore Identity（Token Vault）に預ける
provider = client.create_api_key_credential_provider(
    name="advent-slack-bot",
    apiKey=os.environ["SLACK_BOT_TOKEN"],
)
print("secret:", provider["apiKeySecretArn"]["secretArn"])

# 2. Slack の chat.postMessage を、Gateway のツールにする（送り先のチャンネルは1つに固定）
schema = Path(__file__).with_name("slack_openapi.json").read_text(encoding="utf-8")
schema = schema.replace("<SlackのチャンネルID>", os.environ["SLACK_CHANNEL_ID"])

client.create_gateway_target(
    gatewayIdentifier=os.environ["GATEWAY_ID"],
    name="advent-slack",
    targetConfiguration={"mcp": {"openApiSchema": {"inlinePayload": schema}}},
    credentialProviderConfigurations=[{
        "credentialProviderType": "API_KEY",
        "credentialProvider": {"apiKeyCredentialProvider": {
            "providerArn": provider["credentialProviderArn"],
            # Gateway が送るときに「Authorization: Bearer <トークン>」を付ける
            "credentialLocation": "HEADER",
            "credentialParameterName": "Authorization",
            "credentialPrefix": "Bearer",
        }},
    }],
)
print("ターゲット advent-slack を作りました")
