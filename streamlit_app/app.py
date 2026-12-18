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
    for key in ("OPENAI_API_KEY", "MODEL", "APP_PASSWORD"):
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

if not os.getenv("OPENAI_API_KEY") and os.environ["MODEL"].startswith("openai/"):
    st.error("OPENAI_API_KEY is not set. Add it to the app's Secrets.")
    st.stop()

topic = st.text_input("Topic", value="AI Agents", max_chars=100)

if st.button("Generate report", type="primary", disabled=not topic.strip()):
    started = time.time()
    with st.status(f"Crew is working on **{topic}**…", expanded=True) as status:
        st.write("🔎 Researcher is gathering the 10 most relevant points…")
        st.write("📝 Reporting Analyst will then expand them into a report…")
        try:
            result = AgentCrew().crew().kickoff(
                inputs={"topic": topic.strip(), "current_year": str(datetime.now().year)}
            )
        except Exception as e:
            status.update(label="Crew failed", state="error")
            st.exception(e)
            st.stop()
        status.update(
            label=f"Done in {time.time() - started:.0f}s", state="complete", expanded=False
        )

    research, report = result.tasks_output[0], result.tasks_output[-1]
    tab_report, tab_research, tab_stats = st.tabs(["📄 Report", "🔎 Research notes", "📊 Usage"])
    with tab_report:
        st.markdown(report.raw)
        st.download_button("Download report.md", report.raw, file_name="report.md")
    with tab_research:
        st.markdown(research.raw)
    with tab_stats:
        usage = result.token_usage
        c1, c2, c3 = st.columns(3)
        c1.metric("Total tokens", f"{usage.total_tokens:,}")
        c2.metric("LLM requests", usage.successful_requests)
        c3.metric("Model", os.environ["MODEL"].split("/")[-1])
