"""REST API for the CrewAI research crew (same pattern as CrewAI AMP).

    GET  /health               -> liveness check (no auth)
    GET  /inputs               -> which inputs the crew needs
    POST /kickoff              -> start a run, returns {"kickoff_id": ...}
    GET  /status/{kickoff_id}  -> RUNNING / SUCCESS / FAILED + result

Local:  uv run --with fastapi --with uvicorn uvicorn api.main:app --reload
Docker: docker build -t crewai-api . && docker run -p 8000:8000 -e OPENAI_API_KEY=sk-... crewai-api
"""

import os
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

os.environ.setdefault("MODEL", "openai/gpt-4o-mini")
os.environ.setdefault("REPORT_PATH", "/tmp/report.md")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from agent.crew import AgentCrew  # noqa: E402

API_TOKEN = os.getenv("API_TOKEN")  # if set, every call except /health needs it
MAX_PARALLEL_RUNS = int(os.getenv("MAX_PARALLEL_RUNS", "2"))  # caps LLM spend

app = FastAPI(title="CrewAI Research Crew API", version="1.0.0")
executor = ThreadPoolExecutor(max_workers=MAX_PARALLEL_RUNS)

# In-memory job store: fine for a demo. In production use Redis or a database,
# because this is lost on restart and not shared between multiple instances.
jobs: dict[str, dict] = {}


def require_token(authorization: str | None = Header(default=None)) -> None:
    if API_TOKEN and authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(status_code=401, detail="Missing or invalid bearer token")


class CrewInputs(BaseModel):
    topic: str = Field(..., min_length=1, max_length=100, examples=["AI Agents"])


class KickoffRequest(BaseModel):
    inputs: CrewInputs


def run_crew(kickoff_id: str, topic: str) -> None:
    job = jobs[kickoff_id]
    try:
        result = AgentCrew().crew().kickoff(
            inputs={"topic": topic, "current_year": str(datetime.now().year)}
        )
        usage = result.token_usage
        job.update(
            state="SUCCESS",
            result={
                "report": result.tasks_output[-1].raw,
                "research": result.tasks_output[0].raw,
            },
            usage={
                "total_tokens": usage.total_tokens,
                "llm_requests": usage.successful_requests,
                "model": os.environ["MODEL"],
            },
        )
    except Exception as e:  # report the failure to the caller instead of losing it
        job.update(state="FAILED", error=f"{type(e).__name__}: {e}")
    finally:
        job["duration_s"] = round(time.time() - job["started_at"], 1)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": os.environ["MODEL"]}


@app.get("/inputs", dependencies=[Depends(require_token)])
def inputs() -> dict:
    return {"inputs": ["topic"]}


@app.post("/kickoff", dependencies=[Depends(require_token)])
def kickoff(req: KickoffRequest) -> dict:
    kickoff_id = str(uuid.uuid4())
    jobs[kickoff_id] = {
        "kickoff_id": kickoff_id,
        "state": "RUNNING",
        "topic": req.inputs.topic.strip(),
        "started_at": time.time(),
    }
    executor.submit(run_crew, kickoff_id, req.inputs.topic.strip())
    return {"kickoff_id": kickoff_id}


@app.get("/status/{kickoff_id}", dependencies=[Depends(require_token)])
def status(kickoff_id: str) -> dict:
    job = jobs.get(kickoff_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Unknown kickoff_id")
    return job
