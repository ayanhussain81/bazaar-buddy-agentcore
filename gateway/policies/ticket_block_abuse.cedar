forbid (
  principal,
  action == AgentCore::Action::"bazaar-tools___create_support_ticket",
  resource == AgentCore::Gateway::"<GATEWAY_ARN>"
) when guardrails {
  BedrockGuardrails::ContentFilter(["INSULTS"], [context.input.summary])["INSULTS"].confidenceScore.greaterThan(decimal("0.4"))
};
