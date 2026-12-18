"""Streamlit UI for the CrewAI research + reporting crew.

Local:  uv run --env-file .env --with streamlit streamlit run streamlit_app/app.py
Cloud:  Streamlit Community Cloud, main file path = streamlit_app/app.py, Python 3.12
"""

import os
import sys
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

# Make the crew in ../src importable.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

# On Streamlit Cloud, settings come from the app's Secrets; copy them into env vars.
try:
    for key in ("OPENAI_API_KEY", "MODEL", "APP_PASSWORD", "API_URL", "API_TOKEN"):
        if key in st.secrets and key not in os.environ:
            os.environ[key] = str(st.secrets[key])
except Exception:  # no secrets file locally; .env is used instead
    pass

os.environ.setdefault("MODEL", "openai/gpt-4o-mini")
os.environ.setdefault("REPORT_PATH", "/tmp/report.md")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from agent.crew import AgentCrew  # noqa: E402

st.set_page_config(page_title="CrewAI Research Crew", page_icon="🤖", layout="centered")
st.title("🤖 CrewAI Research Crew")
st.caption(
    "Two AI agents work as a team: a **Researcher** finds the key facts, "
    "then a **Reporting Analyst** turns them into a full report."
)

# Optional password so strangers can't spend your OpenAI credits.
password = os.getenv("APP_PASSWORD")
if password and st.session_state.get("authed") is not True:
    entered = st.text_input("Password", type="password")
    if entered == password:
        st.session_state.authed = True
        st.rerun()
    elif entered:
        st.error("Wrong password")
    st.stop()

api_url = os.getenv("API_URL", "").rstrip("/")
with st.sidebar:
    st.header("⚙️ Where does the crew run?")
    mode = st.radio(
        "Backend",
        ["In this Streamlit app", "Remote API (FastAPI on Hugging Face)"],
        index=1 if api_url else 0,
        help="Remote API needs API_URL (and API_TOKEN) in the app's Secrets.",
    )
use_api = mode.startswith("Remote")

if use_api and not api_url:
    st.error("API_URL is not set. Add it to the app's Secrets.")
    st.stop()
if not use_api and not os.getenv("OPENAI_API_KEY") and os.environ["MODEL"].startswith("openai/"):
    st.error("OPENAI_API_KEY is not set. Add it to the app's Secrets.")
    st.stop()


def run_local(topic: str) -> dict:
    """Run the crew inside this Streamlit process."""
    result = AgentCrew().crew().kickoff(
        inputs={"topic": topic, "current_year": str(datetime.now().year)}
    )
    usage = result.token_usage
    return {
        "report": result.tasks_output[-1].raw,
        "research": result.tasks_output[0].raw,
        "total_tokens": usage.total_tokens,
        "llm_requests": usage.successful_requests,
        "model": os.environ["MODEL"],
    }


def run_remote(topic: str) -> dict:
    """Start the crew on the API, then poll /status until it finishes."""
    import requests

    headers = {"Authorization": f"Bearer {os.getenv('API_TOKEN', '')}"}
    # Free hosting plans sleep when idle, so the first call can take about a minute.
    r = requests.post(
        f"{api_url}/kickoff", json={"inputs": {"topic": topic}}, headers=headers, timeout=120
    )
    r.raise_for_status()
    kickoff_id = r.json()["kickoff_id"]
    st.write(f"🛰️ Started on the API · kickoff_id `{kickoff_id}`")
    while True:
        time.sleep(3)
        job = requests.get(f"{api_url}/status/{kickoff_id}", headers=headers, timeout=30).json()
        if job["state"] == "SUCCESS":
            return {**job["result"], **job["usage"]}
        if job["state"] == "FAILED":
            raise RuntimeError(job.get("error", "Crew failed on the API"))


topic = st.text_input("Topic", value="AI Agents", max_chars=100)

if st.button("Generate report", type="primary", disabled=not topic.strip()):
    started = time.time()
    where = "the remote API" if use_api else "this app"
    with st.status(f"Crew is working on **{topic}** in {where}…", expanded=True) as status:
        st.write("🔎 Researcher is gathering the 10 most relevant points…")
        st.write("📝 Reporting Analyst will then expand them into a report…")
        try:
            out = run_remote(topic.strip()) if use_api else run_local(topic.strip())
        except Exception as e:
            status.update(label="Crew failed", state="error")
            st.exception(e)
            st.stop()
        status.update(
            label=f"Done in {time.time() - started:.0f}s", state="complete", expanded=False
        )

    tab_report, tab_research, tab_stats = st.tabs(["📄 Report", "🔎 Research notes", "📊 Usage"])
    with tab_report:
        st.markdown(out["report"])
        st.download_button("Download report.md", out["report"], file_name="report.md")
    with tab_research:
        st.markdown(out["research"])
    with tab_stats:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total tokens", f"{out['total_tokens']:,}")
        c2.metric("LLM requests", out["llm_requests"])
        c3.metric("Model", out["model"].split("/")[-1])
