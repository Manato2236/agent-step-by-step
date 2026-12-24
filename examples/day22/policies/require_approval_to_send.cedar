// 人の承認が記録されるまで、Slack への送信を止める（承認1回で1通まで。14日目のルールの送信先を Slack に変えたもの）
forbid (
  principal is AgentCore::OAuthUser,
  action == AgentCore::Action::"advent-slack___send_message",
  resource == AgentCore::Gateway::"<Gateway の ARN>"
)
unless {
  temporal {
    !AgentCore::Action::"advent-slack___send_message"::response{ eventResource: resource }
    since within 10m AgentCore::Action::"advent-message___approve_message"::response{ eventResource: resource }
  }
};
