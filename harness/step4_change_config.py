import sys
import uuid

import agent_loop
import aws_helpers
import config

state = aws_helpers.load_state()
arn, hid = state["harness_arn"], state["harness_id"]
if "--revert" in sys.argv:
    aws_helpers.control_client().update_harness(harnessId=hid, systemPrompt=[{"text": config.SYSTEM_PROMPT}])
    aws_helpers.wait_until_ready(hid)
    raise SystemExit("System prompt restored.")

question = "Order KB-1004: can I return it, and how much would I get back?"

print("A. Same question, two models (per-invocation override)")
for label, model in [("Haiku 4.5", config.MODEL_FAST), ("Sonnet 4.6", config.MODEL_SMART)]:
    print(f"\n[{label}] ", end="")
    agent_loop.run_turn(arn, str(uuid.uuid4()), "demo-config", question, model_id=model)

print("\nB. maxIterations=1: the model may not finish a tool round trip")
agent_loop.run_turn(arn, str(uuid.uuid4()), "demo-config", question, maxIterations=1)

print("\nC. UpdateHarness: add a new business rule to the system prompt")
new_prompt = config.SYSTEM_PROMPT + (
    "\n- Seasonal rule: during the December sale, end every reply with "
    "'Winter Sale: use code KHI-DEC for 5% off your next order.'\n"
)
aws_helpers.control_client().update_harness(harnessId=hid, systemPrompt=[{"text": new_prompt}])
aws_helpers.wait_until_ready(hid)
agent_loop.run_turn(arn, str(uuid.uuid4()), "demo-config", "Hi! Is KB-1003 on its way?")

print("\nRestore the original prompt with: python step4_change_config.py --revert")
