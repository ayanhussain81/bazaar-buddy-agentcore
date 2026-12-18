import os
import time

import aws_helpers
import config

state = aws_helpers.load_state(required=False)
control = aws_helpers.control_client()

if state.get("harness_id"):
    hid = state["harness_id"]
    try:
        control.delete_harness(harnessId=hid)
        print(f"  Deleting harness {hid}...")
        for _ in range(60):
            try:
                status = control.get_harness(harnessId=hid)["harness"]["status"]
            except control.exceptions.ResourceNotFoundException:
                break
            if status == "DELETE_FAILED":
                print("  DELETE_FAILED, check the AgentCore console")
                break
            time.sleep(5)
        print("  Harness deleted")
    except control.exceptions.ResourceNotFoundException:
        print("  Harness already gone")

if state.get("created_in") != "console":
    aws_helpers.delete_execution_role()
if os.path.exists(config.STATE_FILE):
    os.remove(config.STATE_FILE)
print("Clean.")
