// 店長だけが、承認とスタッフの連絡先を使える
permit (
  principal,
  action in [AgentCore::Action::"advent-message___approve_message",
             AgentCore::Action::"advent-staff___get_staff_contact"],
  resource == AgentCore::Gateway::"<Gateway の ARN>"
) when {
  principal.hasTag("cognito:groups") &&
  principal.getTag("cognito:groups") like "*\"manager\"*"
};
