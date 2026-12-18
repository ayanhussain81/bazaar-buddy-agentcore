import datetime as dt

import boto3

import aws_helpers
import config

state = aws_helpers.load_state()
hid = state["harness_id"]
logs = boto3.client("logs", region_name=config.REGION)

print("Log groups for this agent")
groups = []
for page in logs.get_paginator("describe_log_groups").paginate(logGroupNamePrefix="/aws/bedrock-agentcore/runtimes/"):
    groups += [g["logGroupName"] for g in page["logGroups"] if hid in g["logGroupName"]]
for g in groups:
    print(f"  {g}")
if not groups:
    print("  (none yet: chat with the agent first, logs appear within a minute)")

if groups:
    print("\nLast 15 log lines")
    since = int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=1)).timestamp() * 1000)
    events = logs.filter_log_events(logGroupName=groups[0], startTime=since, limit=15).get("events", [])
    for e in events:
        print("  " + e["message"].strip()[:160])

print("\nRecent traces (X-Ray)")
xray = boto3.client("xray", region_name=config.REGION)
end = dt.datetime.now(dt.timezone.utc)
try:
    summaries = xray.get_trace_summaries(StartTime=end - dt.timedelta(minutes=30), EndTime=end).get("TraceSummaries", [])
    print(f"  {len(summaries)} trace(s) in the last 30 minutes")
    for t in summaries[:5]:
        print(f"  {t['Id']}  {t.get('Duration', 0):.2f}s")
except Exception as e:
    print(f"  could not read traces: {e}")

print("\nOpen the dashboards")
print(f"  GenAI Observability: https://{config.REGION}.console.aws.amazon.com/cloudwatch/home?region={config.REGION}#gen-ai-observability/agent-core")
print(f"  Harness in console : https://{config.REGION}.console.aws.amazon.com/bedrock-agentcore/home?region={config.REGION}")
