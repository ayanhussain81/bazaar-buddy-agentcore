# Bazaar Buddy

Customer support agent for a demo electronics store, built on Amazon Bedrock AgentCore for AWS Community Day Karachi. It looks up orders, checks refunds and opens support tickets.

![Architecture](docs/architecture.png)

## Setup (us-east-1)

1. **Lambda:** create `bazaar-tools` (Python 3.13) from `lambda/lambda_function.py` and test it with `lambda/test_event.json`.
2. **Gateway:** create `bazaar-gateway-v2` with IAM inbound auth. Add the Lambda as target `bazaar-tools` using `lambda/tool_schema.json`.
3. **Policy:** create a policy engine with the files in `gateway/policies`. Add the gateway role policy below, then attach the engine in ENFORCE mode.
4. **Skill:** upload `skills/angry-customer-handling` to `s3://<bucket>/skills/angry-customer-handling/`.
5. **Harness:** Claude Haiku 4.5, memory on, the gateway and skill attached, and the system prompt from `harness/config.py`. Limits: 10 iterations, 2 minutes, 1024 tokens.

## IAM policies

Add these as inline policies, on top of the roles the console creates:

- `iam/harness_role_policy.json`: harness role, reads the skill from S3 and calls the gateway.
- `iam/gateway_role_policy.json`: gateway role, invokes the Lambda and runs the policy and guardrail checks.
- `iam/user_policy.json`: your IAM user, enables the Claude model on first use and runs the gateway test.

Replace the `<...>` placeholders with your own values.

## Try it

- Where is my order KB-1003?
- Can I return KB-1004?
- KB-1003 kab tak aaye ga?
- I want to talk to a human

Test the gateway policies directly:

```bash
pip install -r requirements.txt
export GATEWAY_URL=<gateway-url>
python gateway/test_gateway.py
```

## Python version

`harness/` creates a similar agent with boto3. Its tools run locally, without the gateway or skill.

```bash
cd harness
python step1_create_agent.py
python step2_chat.py
python step9_cleanup.py
```
