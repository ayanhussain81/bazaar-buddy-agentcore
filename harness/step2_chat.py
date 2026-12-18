import argparse
import uuid

import agent_loop
import aws_helpers
import config

p = argparse.ArgumentParser()
p.add_argument("--actor", default="ayesha", help="customer identity used for long-term memory")
p.add_argument("--session", default=None, help="session ID to resume (33+ chars)")
p.add_argument("--model", choices=["fast", "smart"], default=None)
args = p.parse_args()

state = aws_helpers.load_state()
session_id = args.session or str(uuid.uuid4())
model_id = {"fast": config.MODEL_FAST, "smart": config.MODEL_SMART}.get(args.model)

print(f"Session : {session_id}   (same ID = same conversation + same microVM)")
print(f"Customer: {args.actor}   Model: {model_id or 'harness default'}")
print("Type 'exit' to quit.\n")

while True:
    try:
        text = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if text.lower() in {"exit", "quit"}:
        break
    if not text:
        continue
    print("Bazaar Buddy: ", end="", flush=True)
    agent_loop.run_turn(state["harness_arn"], session_id, args.actor, text, model_id=model_id)

print(f"\nResume later with: python step2_chat.py --actor {args.actor} --session {session_id}")
