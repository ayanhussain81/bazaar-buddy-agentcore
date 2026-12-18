import argparse
import time
import uuid

import agent_loop
import aws_helpers

p = argparse.ArgumentParser()
p.add_argument("--wait", type=int, default=90, help="seconds to let memory extraction finish")
args = p.parse_args()

state = aws_helpers.load_state()
actor = f"customer-{uuid.uuid4().hex[:6]}"

session_a = str(uuid.uuid4())
print(f"Session A ({session_a[:8]}...), actor {actor}")
for msg in [
    "Hi, I'm Usman Ali. Please always reply to me in Roman Urdu, and keep it short.",
    "I bought a JBL speaker, order KB-1004. I opened it but I don't like the sound. Can I return it?",
]:
    print(f"\n{msg}")
    agent_loop.run_turn(state["harness_arn"], session_a, actor, msg)

print(f"\nWaiting {args.wait}s for AgentCore Memory to extract long-term facts...")
time.sleep(args.wait)

session_b = str(uuid.uuid4())
print(f"\nSession B ({session_b[:8]}...), SAME actor {actor}, brand-new conversation")
msg = "Hello again! Do you remember my name, how I like replies, and which order I asked about?"
print(f"\n{msg}")
agent_loop.run_turn(state["harness_arn"], session_b, actor, msg)

print("\nIf session B knew the name / Roman Urdu preference / KB-1004, long-term memory worked.")
print("If not, memory extraction was still running: re-run with --wait 150.")
