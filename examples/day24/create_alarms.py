"""公開した AIエージェント（Runtime）の使われ方を見張る CloudWatch アラームを2つ作る

使い方:
  export RUNTIME_ARN=arn:aws:bedrock-agentcore:ap-northeast-1:<アカウントID>:runtime/<Runtime の ID>
  export RUNTIME_NAME=<Runtime の名前>   # 例: AdventAgent_default_assistant
  python create_alarms.py
"""
import os

import boto3

cw = boto3.client("cloudwatch", region_name="ap-northeast-1")
arn, name = os.environ["RUNTIME_ARN"], os.environ["RUNTIME_NAME"]

# 1. 使われすぎ：Runtime が1時間に100回より多く呼ばれたら（料金の目安）
cw.put_metric_alarm(
    AlarmName="advent-day24-runtime-invocations",
    Namespace="AWS/Bedrock-AgentCore", MetricName="Invocations",
    Dimensions=[{"Name": "Resource", "Value": arn}, {"Name": "Operation", "Value": "InvokeAgentRuntime"},
                {"Name": "Name", "Value": f"{name}::DEFAULT"}],
    Statistic="Sum", Period=3600, EvaluationPeriods=1, Threshold=100,
    ComparisonOperator="GreaterThanThreshold", TreatMissingData="notBreaching",
)

# 2. 入口で止められた：グループに入っていないトークンが5分に1回でも来たら
cw.put_metric_alarm(
    AlarmName="advent-day24-auth-blocked",
    Namespace="AWS/Bedrock-AgentCore", MetricName="InboundAuthorizationFailure",
    Dimensions=[{"Name": "ExceptionType", "Value": "ForbiddenAccessInboundTokenException"}, {"Name": "ResourceId", "Value": arn}],
    Statistic="Sum", Period=300, EvaluationPeriods=1, Threshold=1,
    ComparisonOperator="GreaterThanOrEqualToThreshold", TreatMissingData="notBreaching",
)
print("アラームを2つ作りました")
