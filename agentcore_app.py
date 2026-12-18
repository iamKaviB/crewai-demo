"""Amazon Bedrock AgentCore Runtime entrypoint for the CrewAI crew.

Local test:   uv run python agentcore_app.py
              curl -X POST localhost:8080/invocations -H 'Content-Type: application/json' -d '{"topic": "AI Agents"}'
Deploy:       see DEPLOY_AWS.md
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Make `agent` importable when running from the project root without installing it.
sys.path.insert(0, str(Path(__file__).parent / "src"))

# The container's /app folder is read-only for the runtime user, so write the report to /tmp.
os.environ.setdefault("REPORT_PATH", "/tmp/report.md")

from bedrock_agentcore.runtime import BedrockAgentCoreApp  # noqa: E402

from agent.crew import AgentCrew  # noqa: E402

app = BedrockAgentCoreApp()


@app.entrypoint
def invoke(payload: dict) -> dict:
    topic = payload.get("topic") or payload.get("prompt") or "AI LLMs"
    result = AgentCrew().crew().kickoff(
        inputs={"topic": topic, "current_year": str(datetime.now().year)}
    )
    return {"topic": topic, "report": result.raw}


if __name__ == "__main__":
    app.run()
