// スタッフと店長は、マニュアル検索・Web検索・Slackへの連絡を使える
permit (
  principal,
  action in [AgentCore::Action::"advent-manual", AgentCore::Action::"advent-web-search",
             AgentCore::Action::"advent-slack___send_message"],
  resource == AgentCore::Gateway::"<Gateway の ARN>"
) when {
  principal.hasTag("cognito:groups") &&
  (principal.getTag("cognito:groups") like "*\"staff\"*" ||
   principal.getTag("cognito:groups") like "*\"manager\"*")
};
