import aws_helpers
import config
import tools

print("== 1/3  IAM execution role (the agent's identity inside AWS)")
role_arn = aws_helpers.ensure_execution_role()

state = aws_helpers.load_state(required=False)
if state.get("harness_id"):
    raise SystemExit(f"Agent already exists ({state['harness_id']}). Run step9_cleanup.py first to recreate it.")

print("== 2/3  CreateHarness (one API call declares the whole agent)")
harness = aws_helpers.control_client().create_harness(
    harnessName=config.AGENT_NAME,
    executionRoleArn=role_arn,
    model={"bedrockModelConfig": {"modelId": config.MODEL_FAST, "temperature": 0.2}},
    systemPrompt=[{"text": config.SYSTEM_PROMPT}],
    tools=tools.TOOL_SPECS,
    memory={"managedMemoryConfiguration": {"strategies": ["SEMANTIC", "USER_PREFERENCE", "SUMMARIZATION"]}},
    truncation={"strategy": "summarization",
                "config": {"summarization": {"summaryRatio": 0.3, "preserveRecentMessages": 6}}},
    maxIterations=10,
    timeoutSeconds=120,
    maxTokens=4000,
    tags={"project": "aws-community-day-karachi", "demo": "harness"},
)["harness"]

aws_helpers.save_state(harness_id=harness["harnessId"], harness_arn=harness["arn"], role_arn=role_arn)
print(f"  harness id : {harness['harnessId']}")
print(f"  harness arn: {harness['arn']}")

print("== 3/3  Waiting for READY (about 2-3 minutes the first time)")
ready = aws_helpers.wait_until_ready(harness["harnessId"])
mem = ready.get("memory", {}).get("managedMemoryConfiguration", {}).get("arn")
if mem:
    print(f"  managed memory: {mem}")
print("\nAgent is live. Next: python step2_chat.py")
