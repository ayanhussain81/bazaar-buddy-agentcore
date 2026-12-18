import json
import time

import boto3
from botocore.config import Config

import config

_DATA_PLANE_CONFIG = Config(read_timeout=900, retries={"max_attempts": 3})


def control_client():
    return boto3.client("bedrock-agentcore-control", region_name=config.REGION)


def data_client():
    return boto3.client("bedrock-agentcore", region_name=config.REGION, config=_DATA_PLANE_CONFIG)


def account_id() -> str:
    return boto3.client("sts", region_name=config.REGION).get_caller_identity()["Account"]


def save_state(**values):
    state = load_state(required=False)
    state.update(values)
    with open(config.STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def load_state(required: bool = True) -> dict:
    try:
        with open(config.STATE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        if required:
            raise SystemExit("No agent found. Run: python step1_create_agent.py")
        return {}


def ensure_execution_role() -> str:
    iam = boto3.client("iam")
    acct = account_id()
    trust = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
            "Action": "sts:AssumeRole",
            "Condition": {"StringEquals": {"aws:SourceAccount": acct}},
        }],
    }
    permissions = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "CallModels",
                "Effect": "Allow",
                "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                "Resource": [
                    "arn:aws:bedrock:*::foundation-model/*",
                    "arn:aws:bedrock:*:*:inference-profile/*",
                ],
            },
            {
                "Sid": "Logs",
                "Effect": "Allow",
                "Action": ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"],
                "Resource": [
                    "arn:aws:logs:*:*:log-group:/aws/bedrock-agentcore/runtimes/*",
                    "arn:aws:logs:*:*:log-group:/aws/bedrock-agentcore/runtimes/*:log-stream:*",
                ],
            },
            {
                "Sid": "Traces",
                "Effect": "Allow",
                "Action": ["xray:PutTraceSegments", "xray:PutTelemetryRecords"],
                "Resource": "*",
            },
            {
                "Sid": "PullHarnessImage",
                "Effect": "Allow",
                "Action": [
                    "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage",
                    "ecr:BatchCheckLayerAvailability", "ecr:GetAuthorizationToken",
                    "ecr-public:GetAuthorizationToken", "sts:GetServiceBearerToken",
                ],
                "Resource": "*",
            },
            {
                "Sid": "Memory",
                "Effect": "Allow",
                "Action": [
                    "bedrock-agentcore:CreateMemory", "bedrock-agentcore:GetMemory",
                    "bedrock-agentcore:ListMemories", "bedrock-agentcore:DeleteMemory",
                    "bedrock-agentcore:CreateEvent", "bedrock-agentcore:ListEvents",
                    "bedrock-agentcore:GetEvent", "bedrock-agentcore:RetrieveMemoryRecords",
                ],
                "Resource": "*",
            },
        ],
    }
    try:
        arn = iam.create_role(
            RoleName=config.ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(trust),
            Description="Execution role for the Karachi Bazaar AgentCore harness demo",
        )["Role"]["Arn"]
        print(f"  Created IAM role {config.ROLE_NAME}")
        fresh = True
    except iam.exceptions.EntityAlreadyExistsException:
        arn = iam.get_role(RoleName=config.ROLE_NAME)["Role"]["Arn"]
        iam.update_assume_role_policy(RoleName=config.ROLE_NAME, PolicyDocument=json.dumps(trust))
        print(f"  Reusing IAM role {config.ROLE_NAME}")
        fresh = False
    iam.put_role_policy(
        RoleName=config.ROLE_NAME,
        PolicyName="HarnessPermissions",
        PolicyDocument=json.dumps(permissions),
    )
    if fresh:
        print("  Waiting 15 s for IAM to propagate...")
        time.sleep(15)
    return arn


def delete_execution_role():
    iam = boto3.client("iam")
    try:
        for name in iam.list_role_policies(RoleName=config.ROLE_NAME)["PolicyNames"]:
            iam.delete_role_policy(RoleName=config.ROLE_NAME, PolicyName=name)
        iam.delete_role(RoleName=config.ROLE_NAME)
        print(f"  Deleted IAM role {config.ROLE_NAME}")
    except iam.exceptions.NoSuchEntityException:
        print("  IAM role already gone")


def wait_until_ready(harness_id: str, timeout: int = 600) -> dict:
    control = control_client()
    deadline = time.monotonic() + timeout
    last = None
    while True:
        harness = control.get_harness(harnessId=harness_id)["harness"]
        status = harness["status"]
        if status != last:
            print(f"  status: {status}")
            last = status
        if status == "READY":
            return harness
        if status.endswith("_FAILED"):
            raise SystemExit(f"Harness {status}: {harness.get('failureReason', 'no reason given')}")
        if time.monotonic() > deadline:
            raise SystemExit(f"Harness still {status} after {timeout}s")
        time.sleep(5)
