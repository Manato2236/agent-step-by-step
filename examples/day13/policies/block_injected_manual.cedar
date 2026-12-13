// マニュアル検索の結果にAIへの不審な指示（プロンプトインジェクション）が入っていたら、結果ごと止める
suppressOutput (
    principal,
    action == AgentCore::Action::"advent-manual___Retrieve",
    resource == AgentCore::Gateway::"<Gateway の ARN>"
)
when guardrails {
    BedrockGuardrails::PromptAttack(
        ["PROMPT_INJECTION"],
        ["$.content[*].text", "$.result.content[*].text"]
    )["PROMPT_INJECTION"].confidenceScore.greaterThan(decimal("0.4"))
};
