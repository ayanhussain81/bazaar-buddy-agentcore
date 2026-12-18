import json

import aws_helpers
import tools

MAX_HANDOFFS = 8

DIM, CYAN, YELLOW, RESET = "\033[2m", "\033[36m", "\033[33m", "\033[0m"


def _stream(response, resolved: set, verbose: bool):
    blocks, calls, stop_reason, usage = {}, [], None, None
    for event in response["stream"]:
        if "contentBlockStart" in event:
            start = event["contentBlockStart"].get("start", {})
            if "toolUse" in start:
                call = {"toolUseId": start["toolUse"]["toolUseId"], "name": start["toolUse"]["name"], "input": ""}
                blocks[event["contentBlockStart"]["contentBlockIndex"]] = call
                calls.append(call)
                print(f"\n{YELLOW}  model calls tool: {call['name']}{RESET}", flush=True)
            elif "toolResult" in start:
                resolved.add(start["toolResult"]["toolUseId"])
        elif "contentBlockDelta" in event:
            idx = event["contentBlockDelta"]["contentBlockIndex"]
            delta = event["contentBlockDelta"].get("delta", {})
            if "text" in delta:
                print(delta["text"], end="", flush=True)
            elif "toolUse" in delta and idx in blocks:
                blocks[idx]["input"] += delta["toolUse"].get("input", "")
        elif "messageStop" in event:
            stop_reason = event["messageStop"].get("stopReason")
        elif "metadata" in event:
            usage = event["metadata"].get("usage")
        else:
            for key in ("internalServerException", "validationException", "runtimeClientError"):
                if key in event:
                    print(f"\n  {key}: {event[key].get('message', event[key])}")
    if verbose and usage:
        print(f"\n{DIM}  [stop={stop_reason} in={usage.get('inputTokens')} out={usage.get('outputTokens')}]{RESET}", end="")
    return stop_reason, calls, usage


def run_turn(harness_arn: str, session_id: str, actor_id: str, user_text: str,
             model_id: str | None = None, verbose: bool = True, **limits) -> None:
    client = aws_helpers.data_client()
    messages = [{"role": "user", "content": [{"text": user_text}]}]
    pending, resolved = [], set()

    for _ in range(MAX_HANDOFFS + 1):
        kwargs = dict(
            harnessArn=harness_arn,
            runtimeSessionId=session_id,
            actorId=actor_id,
            messages=messages,
            **limits,
        )
        if model_id:
            kwargs["model"] = {"bedrockModelConfig": {"modelId": model_id}}
        response = client.invoke_harness(**kwargs)

        stop_reason, calls, _ = _stream(response, resolved, verbose)
        known = {c["toolUseId"] for c in pending}
        pending += [c for c in calls if c["toolUseId"] not in known]

        if stop_reason != "tool_use":
            print()
            return

        call = next((c for c in pending if c["toolUseId"] not in resolved), None)
        if call is None:
            print("\n  stopped for tool_use but no pending inline call found")
            return
        try:
            args = json.loads(call["input"] or "{}")
        except json.JSONDecodeError:
            args = {}
        result, status = tools.execute(call["name"], args)
        resolved.add(call["toolUseId"])
        print(f"{CYAN}  ran {call['name']}({args}) locally -> {json.dumps(result)}{RESET}")

        messages = [{"role": "user", "content": [{"toolResult": {
            "toolUseId": call["toolUseId"],
            "content": [{"text": json.dumps(result)}],
            "status": status,
        }}]}]

    print(f"\n  stopped after {MAX_HANDOFFS} tool handoffs")
