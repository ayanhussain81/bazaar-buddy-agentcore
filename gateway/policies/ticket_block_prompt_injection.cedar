permit (
  principal,
  action == AgentCore::Action::"bazaar-tools___create_support_ticket",
  resource == AgentCore::Gateway::"<GATEWAY_ARN>"
) when guardrails {
  BedrockGuardrails::PromptAttack(["PROMPT_INJECTION"], [context.input.summary])["PROMPT_INJECTION"].confidenceScore.lessThanOrEqual(decimal("0.4"))
};
