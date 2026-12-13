// 人の承認が記録されるまで、連絡の送信を止める（承認1回で1通まで）
forbid (
  principal,
  action == AgentCore::Action::"advent-message___send_message",
  resource == AgentCore::Gateway::"<Gateway の ARN>"
)
unless {
  temporal {
    !AgentCore::Action::"advent-message___send_message"::response{ eventResource: resource }
    since within 10m AgentCore::Action::"advent-message___approve_message"::response{ eventResource: resource }
  }
};
