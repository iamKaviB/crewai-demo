# Deploying this CrewAI crew to Amazon Bedrock AgentCore Runtime

A two-agent CrewAI crew (researcher → reporting analyst) runs on **AgentCore Runtime**
and uses **Amazon Nova Lite on Bedrock** as its LLM, so everything stays inside AWS.

```
you ──agentcore invoke──▶ AgentCore Runtime (container: agentcore_app.py)
                               │  CrewAI crew
                               └──▶ Amazon Bedrock (Nova Lite)
```

Docker isn't needed on your Mac. The image is built in the cloud by AWS CodeBuild.

---

## 0. One-time setup

```bash
# uv (Python package manager). If Homebrew hangs, use: python3.12 -m pip install --user uv
brew install uv

# AWS login (your saved credentials were invalid when this file was written)
aws configure            # paste an Access Key ID + Secret for an IAM user with admin rights
aws sts get-caller-identity   # must print your account ID

# Deploy CLI. It MUST run on Python 3.12, because the container is built with the same
# Python version as the CLI, and CrewAI doesn't support Python 3.14 yet.
uv tool install --python 3.12 bedrock-agentcore-starter-toolkit
agentcore --help
```

**Cost safety.** In the console, go to **Billing → Budgets → Create budget** and set a $5 monthly cost alert.

**Model access.** In the console, open **Bedrock → Model catalog** in `us-east-1` and check that
**Amazon Nova Lite** can be used. Nova models need no use-case form.

## 1. Run it locally first

```bash
uv sync --python 3.12
uv run python agentcore_app.py          # starts a local server on :8080

# in a second terminal:
curl -X POST localhost:8080/invocations \
  -H 'Content-Type: application/json' \
  -d '{"topic": "AI Agents"}'
```

The local run calls the real Bedrock model, so the AWS login from step 0 must work.

## 2. Configure

```bash
agentcore configure \
  --entrypoint agentcore_app.py \
  --name crewai_demo \
  --region us-east-1 \
  --deployment-type container \
  --non-interactive
```

This creates `.bedrock_agentcore.yaml` and a Dockerfile. The CLI auto-creates the
IAM execution role, which includes Bedrock `InvokeModel` permission, and an ECR repository.

## 3. Deploy

```bash
agentcore deploy --env MODEL=bedrock/us.amazon.nova-lite-v1:0
```

`.env` is **not** shipped to the container, so the model is passed with `--env`.
The first deploy takes a few minutes while CodeBuild builds the image.

## 4. Demo it

```bash
agentcore status
agentcore invoke '{"topic": "AI Agents in healthcare"}'
```

Things worth showing the audience:
- **AgentCore console**: Bedrock AgentCore → Runtime → `crewai_demo`.
- **CloudWatch Logs**: the agents' verbose "thinking" from each run.
- **GenAI Observability** in CloudWatch: traces of each LLM call.

## 5. Clean up (do this after the demo)

```bash
agentcore destroy
```

This removes the runtime, the ECR images and the role. You can also delete the
`/aws/bedrock-agentcore/...` log groups in CloudWatch.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `InvalidClientTokenId` / `ExpiredToken` | Run `aws configure` again with a valid access key. |
| `AccessDeniedException` calling the model | Enable model access in the Bedrock console; make sure the region is `us-east-1`. |
| Build fails installing crewai (`requires-python`) | The CLI runs on Python 3.14. Reinstall it with `uv tool install --python 3.12 --force bedrock-agentcore-starter-toolkit`. |
| Service not available on the Free plan | Upgrade the account to the Paid plan. Remaining free credits still apply. |
| Want a different region | Use e.g. `--region eu-central-1` and `MODEL=bedrock/eu.amazon.nova-lite-v1:0`. |
| Want a different model | Set `MODEL=bedrock/<inference-profile-id>`, copying the ID from Bedrock → Model catalog. Anthropic models need a one-time use-case form. |
