import sys

import aws_helpers

if len(sys.argv) != 2:
    raise SystemExit("Usage: python use_console_agent.py <harness-id>")
harness = aws_helpers.control_client().get_harness(harnessId=sys.argv[1])["harness"]
aws_helpers.save_state(harness_id=harness["harnessId"], harness_arn=harness["arn"], created_in="console")
print(f"Using {harness['harnessName']} ({harness['status']}). Now run: python step2_chat.py")
