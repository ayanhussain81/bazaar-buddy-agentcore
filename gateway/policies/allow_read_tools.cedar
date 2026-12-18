permit (
  principal,
  action in [AgentCore::Action::"bazaar-tools___lookup_order",
             AgentCore::Action::"bazaar-tools___check_refund_policy"],
  resource == AgentCore::Gateway::"<GATEWAY_ARN>"
);
