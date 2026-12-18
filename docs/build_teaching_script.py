"""Builds "Deploying AI Agents Part 1 - Teaching Script.pdf" (repo root).

Run:  uv run --with reportlab python docs/build_teaching_script.py
Edit the CONTENT section below, then run again.
"""

import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "Deploying AI Agents Part 1 - Teaching Script.pdf"
FONTS = Path("C:/Windows/Fonts")

# ---------------------------------------------------------------- styling
pdfmetrics.registerFont(TTFont("Sans", str(FONTS / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Bold", str(FONTS / "segoeuib.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Italic", str(FONTS / "segoeuii.ttf")))
pdfmetrics.registerFont(TTFont("Mono", str(FONTS / "consola.ttf")))
pdfmetrics.registerFont(TTFont("Mono-Bold", str(FONTS / "consolab.ttf")))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold")

INK = colors.HexColor("#111827")
BODY = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")
ACCENT = colors.HexColor("#B45309")
SAYBG = colors.HexColor("#F4F2EC")
CODEBG = colors.HexColor("#F6F7F9")
RULE = colors.HexColor("#E5E7EB")

S = {
    "eyebrow": ParagraphStyle("eyebrow", fontName="Mono", fontSize=9, textColor=ACCENT, spaceAfter=4),
    "title": ParagraphStyle("title", fontName="Sans-Bold", fontSize=24, leading=29, textColor=INK, spaceAfter=8),
    "lead": ParagraphStyle("lead", fontName="Sans", fontSize=11.5, leading=16, textColor=BODY, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName="Sans-Bold", fontSize=16, leading=20, textColor=INK, spaceBefore=8, spaceAfter=6),
    "slide": ParagraphStyle("slide", fontName="Mono", fontSize=8.5, textColor=ACCENT, spaceBefore=8, spaceAfter=2),
    "h3": ParagraphStyle("h3", fontName="Sans-Bold", fontSize=11.5, leading=15, textColor=INK, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Sans", fontSize=10, leading=14, textColor=BODY, spaceAfter=4),
    "say": ParagraphStyle("say", fontName="Sans", fontSize=10, leading=14, textColor=INK),
    "note": ParagraphStyle("note", fontName="Sans", fontSize=8.5, leading=11.5, textColor=MUTED, spaceAfter=4),
    "bullet": ParagraphStyle("bullet", fontName="Sans", fontSize=10, leading=14, textColor=BODY, leftIndent=12, bulletIndent=2, spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.8, leading=11.5, textColor=BODY, alignment=TA_LEFT),
    "cellb": ParagraphStyle("cellb", fontName="Sans-Bold", fontSize=8.8, leading=11.5, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8.2, leading=10.6, textColor=INK),
}


def md(text: str) -> str:
    """Escape XML, then turn `code` and **bold** into ReportLab markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", r'<font face="Mono" size="9">\1</font>', text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)


story: list = []


def p(text, style="body"):
    story.append(Paragraph(md(text), S[style]))


def bullets(items):
    for it in items:
        story.append(Paragraph(md(it), S["bullet"], bulletText="•"))


def boxed(flowables, bg):
    t = Table([[flowables]], colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def say(*paras):
    flow = []
    for i, t in enumerate(paras):
        flow.append(Paragraph("<b>Say:</b> " + md(t), S["say"]))
        if i < len(paras) - 1:
            flow.append(Spacer(1, 5))
    story.append(boxed(flow, SAYBG))
    story.append(Spacer(1, 4))


def label(kind, text):
    story.append(Paragraph(f'<font color="#B45309"><b>{kind}:</b></font> ' + md(text), S["body"]))


def do(text):
    label("Do", text)


def ask(text):
    label("Ask", text)


def note(text):
    p(text, "note")


def code(text):
    story.append(boxed([Preformatted(text.strip("\n"), S["code"])], CODEBG))
    story.append(Spacer(1, 5))


def table(header, rows, widths, bold_first=True):
    data = [[Paragraph(md(h), S["cellb"]) for h in header]]
    for r in rows:
        data.append([
            Paragraph(md(c), S["cellb"] if (i == 0 and bold_first) else S["cell"])
            for i, c in enumerate(r)
        ])
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 1.2, INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))


def section(eyebrow, title, new_page=True):
    if new_page:
        story.append(PageBreak())
    story.append(Paragraph(md(eyebrow), S["eyebrow"]))
    story.append(Paragraph(md(title), S["h2"]))


def slide(num, clock, title):
    story.append(KeepTogether([
        Paragraph(f"SLIDE {num} · {clock}", S["slide"]),
        Paragraph(md(title), S["h3"]),
    ]))


# ---------------------------------------------------------------- CONTENT
story.append(Paragraph("TEACHING SCRIPT · PART 1 OF 2", S["eyebrow"]))
story.append(Paragraph("Deploying AI Agents: from laptop to production", S["title"]))
p("A 75-minute lecture. One CrewAI crew, deployed live twice: first as a Streamlit web app, "
  "then as a Docker REST API. Then the theory of Amazon Bedrock and AgentCore, the managed "
  "platform that solves what our own deployments can't.", "lead")
table(["", ""], [
    ["Format", "Theory with two live demos, 30 slides"],
    ["Duration", "75 minutes, no break"],
    ["Project", "`crewai-demo`, github.com/iamKaviB/crewai-demo: branch `main` is the Streamlit "
                "app (demo 1), branch `dev` adds the container API (demo 2)"],
    ["Audience", "Students who have built a basic CrewAI crew"],
    ["Live", "Streamlit Community Cloud; Docker on the laptop with a Cloudflare quick tunnel"],
    ["Theory only", "Amazon Bedrock and AgentCore (no AWS account needed today)"],
    ["Facts checked", "December 2026"],
], [35, 135])

story.append(Paragraph("How to use this script", S["h2"]))
bullets([
    "**Say** boxes are suggested words. Use them as a guide, not to read aloud word for word.",
    "**Do** lines are actions: switch windows, run commands, write on the board.",
    "**Ask** lines are questions for the class. Give them 10 to 20 seconds before answering.",
    "Timings are cumulative minutes from the start. If you run late, shorten the AgentCore "
    "service map (slide 24), not the two demos.",
    "File paths and code match the `crewai-demo` repository exactly.",
])

story.append(Paragraph("Timing plan", S["h2"]))
table(["Minutes", "Section", "Slides"], [
    ["00–04", "Opening and goals", "1–3"],
    ["04–12", "Recap: agents, and the crew we deploy", "4–5"],
    ["12–22", "What “deploying an agent” really means", "6–9"],
    ["22–37", "Live demo 1: the crew on Streamlit Community Cloud", "10–14"],
    ["37–42", "Stress test: where Streamlit stops", "15–16"],
    ["42–57", "Live demo 2: the crew as a container API", "17–21"],
    ["57–70", "Amazon Bedrock and AgentCore (theory)", "22–28"],
    ["70–75", "Recap quiz and Q&A", "29–30"],
], [25, 120, 25])

story.append(Paragraph("Before the lecture (do this the day before)", S["h2"]))
bullets([
    "Put `OPENAI_API_KEY=sk-...` and `MODEL=openai/gpt-4o-mini` in a `.env` file in the project "
    "root (it is git-ignored). On `main` the crew's default model is Bedrock, so `MODEL` is "
    "required. Run the crew once with `crewai run` to confirm the key and quota work.",
    "Deploy once on share.streamlit.io: repo `iamKaviB/crewai-demo`, branch `main`, main file "
    "`streamlit_app/app.py`, Python 3.12, Secrets `OPENAI_API_KEY` and `APP_PASSWORD`. Keep the "
    "URL as your backup.",
    "Deploy a second Streamlit app from branch `dev` (same main file, same Secrets). Slide 21 "
    "connects this one to the API, so the `main` app stays untouched.",
    "Run `git checkout dev`, start Docker Desktop and run `docker build -t crewai-api .` once. "
    "The layers are cached, so the live build takes seconds instead of minutes.",
    "Install the tunnel: `winget install Cloudflare.cloudflared`, then test "
    "`cloudflared tunnel --url http://localhost:8000` once.",
    "Record a 3-minute screen capture of both demos. This is your safety net.",
    "Set a monthly spending limit on your OpenAI account. A public link can be used by anyone.",
    "Open in tabs: VS Code with the project, the GitHub repo, the Streamlit Cloud dashboard, the "
    "deployed app, `http://localhost:8000/docs`, and the AgentCore docs page.",
    "Increase VS Code and terminal font size for the projector.",
])

# Section 1
section("00–04 · OPENING", "Section 1: Opening and goals")
slide(1, "00:00", "Deploying AI agents: from laptop to production")
say("Good morning everyone. Over the last sessions you built agents with CrewAI. They work, "
    "but only on your laptop. Today we answer the question every company asks next: how do we "
    "put this in front of real users? This is Part 1 of 2. Today we deploy the same crew twice, "
    "live, and then look at how AWS runs agents in production.")
slide(2, "00:01", "Agenda")
say("Quick recap, then what deployment really means for an agent. Demo one: the crew as a "
    "Streamlit web app. We stress-test it and watch it break. Demo two: we fix what we can by "
    "moving the crew into its own container API. Whatever is still broken after that is exactly "
    "what Amazon Bedrock AgentCore is built for.")
note("Point out the story: each demo exists to show problems, and the next step solves some of them.")
slide(3, "00:03", "Learning goals")
say("By the end you should be able to do four things: explain why agents are harder to deploy "
    "than web apps; deploy a crew behind a Streamlit UI with secrets handled properly; package "
    "the crew as a container API with authentication and background jobs; and map the problems "
    "that remain to AgentCore services. That last one is your bridge to Part 2.")

# Section 2
section("04–12 · RECAP", "Section 2: Recap", new_page=False)
slide(4, "00:04", "An agent is an LLM in a loop with tools")
ask("What are the parts of an agent? Shout them out.")
say("An agent has four parts. The LLM is the brain: it reasons and decides the next step. "
    "Tools are the hands: search, APIs, databases. Memory is the context. And the loop is what "
    "makes it an agent: think, act, observe, repeat until done.",
    "Keep these four in mind, because each one creates a deployment problem. The LLM costs "
    "money per call. Tools need credentials. Memory needs storage. And the loop can run for minutes.")
slide(5, "00:07", "What we are deploying: the crewai-demo crew")
do("Switch to VS Code. Open `src/agent/crew.py`, `src/agent/config/agents.yaml` and "
   "`src/agent/config/tasks.yaml`.")
say("Our crew, `AgentCrew`, has two agents: a `researcher` who finds the ten most relevant "
    "points about a topic, and a `reporting_analyst` who expands them into a full report. Two "
    "tasks, run in order with `Process.sequential`. The `{topic}` and `{current_year}` "
    "placeholders in the YAML are filled in by one call: `kickoff(inputs=...)`.",
    "The model comes from the `MODEL` environment variable; today we use `openai/gpt-4o-mini`. "
    "Remember that: in production, configuration lives in the environment, not in code.")
do("Run `crewai run` in the terminal. While it runs, keep talking.")
say("Notice how long this takes. Notice how many LLM calls are happening. And notice that it "
    "works because my API key is on my laptop. Hold those three thoughts.")
note("Honest detail for curious students: this researcher has no web-search tool, so it answers "
     "from the model's own knowledge. Adding SerperDevTool would make runs slower and more real.")

# Section 3
section("12–22 · WHAT DEPLOYMENT MEANS", "Section 3: What “deploying an agent” really means")
slide(6, "00:12", "Deploying means it runs for someone else")
ask("What is the difference between running `crewai run` on your laptop and deploying it?")
do("Write their answers on the board: other users, always on, keys, cost, logs, speed.")
say("A working definition: deploying means it runs for someone else, reliably, safely, and you "
    "can see what it did. “It works on my laptop” is step zero, not the finish line.")
slide(7, "00:14", "A web request vs an agent run")
table(["", "Web request", "Agent run"], [
    ["Duration", "Milliseconds", "Seconds to many minutes"],
    ["Output", "Same input, same output", "Non-deterministic"],
    ["Cost", "A fraction of a cent", "Many paid LLM calls"],
    ["State", "Usually stateless", "Needs memory"],
    ["Acts as", "Itself", "The user, through tools"],
    ["Debugging", "A stack trace", "A trace of every thought and tool call"],
], [30, 60, 80])
say("So an agent is less like an HTTP endpoint and more like a long-running worker that spends "
    "money and acts for users.")
slide(8, "00:17", "The six deployment challenges")
say("From that comparison we get six challenges. **Runtime**: long runs, many users, isolated. "
    "**Security**: secrets and identity. **Memory**: state that survives. **Tools**: safe access "
    "without hard-coding. **Observability**: seeing what happened. **Cost**: who can spend your money.",
    "These six are our scorecard for today. We'll score each deployment against them.")
slide(9, "00:19", "The deployment ladder")
table(["Level", "Where the agent lives", "Today"], [
    ["1", "Your laptop: great for building, useless for users", "Slide 5"],
    ["2", "A UI host such as Streamlit Community Cloud: a shareable link in minutes", "Demo 1"],
    ["3", "Your own container: FastAPI + Docker, runs on Render, Cloud Run, ECS or any host. "
          "Full control, but you build jobs, auth and logging yourself", "Demo 2"],
    ["4", "An agent platform: Amazon Bedrock AgentCore, or CrewAI AMP. Runtime, identity, "
          "memory and tracing come as managed services", "Theory"],
], [14, 126, 30])
say("Each step up the ladder you build less yourself, and you can trust more in production.")

# Section 4
section("22–37 · LIVE DEMO 1", "Section 4: Live demo on Streamlit Community Cloud")
slide(10, "00:22", "Deploy the crew on Streamlit")
say("Time to deploy. Watch for anything that feels fragile and write it down. We come back to "
    "your list in fifteen minutes.")
slide(11, "00:23", "Five steps from folder to URL")
say("Wrap the crew in `app.py`, list the dependencies, move the keys into secrets, push to "
    "GitHub, deploy on share.streamlit.io.")
slide(12, "00:24", "streamlit_app/app.py: the wrapper")
do("Open `streamlit_app/app.py`. These are the lines that matter:")
code('''
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))  # src layout

# Streamlit Cloud keeps keys in st.secrets; CrewAI reads environment variables.
for key in ("OPENAI_API_KEY", "MODEL", "APP_PASSWORD"):
    if key in st.secrets and key not in os.environ:
        os.environ[key] = str(st.secrets[key])

from agent.crew import AgentCrew

topic = st.text_input("Topic", value="AI Agents", max_chars=100)
if st.button("Generate report", type="primary"):
    with st.status(f"Crew is working on {topic}…") as status:
        result = AgentCrew().crew().kickoff(
            inputs={"topic": topic, "current_year": str(datetime.now().year)})
    st.markdown(result.tasks_output[-1].raw)
''')
say("Four things. The `sys.path` line, because CrewAI projects use a `src` layout. The secrets "
    "loop: the key never appears in the code. Streamlit's model: the whole script reruns on every "
    "click, and `st.button` is True only on the rerun the click caused. And `kickoff`: exactly the "
    "same call `crewai run` makes. The crew doesn't change; we only added a wrapper.")
do("Scroll through the rest of the file: the password gate (`st.session_state` plus `st.stop()`), "
   "and the result tabs for report, research notes and token usage.")
do("Run it locally: `uv run --env-file .env --with streamlit streamlit run streamlit_app/app.py`.")
slide(13, "00:28", "Three small files that matter a lot")
code('''
# streamlit_app/requirements.txt
crewai==1.14.4
streamlit

# .streamlit/secrets.toml   (local only, git-ignored)
OPENAI_API_KEY = "sk-..."
APP_PASSWORD = "..."

# .gitignore
.env
.streamlit/secrets.toml
__pycache__/
''')
say("`requirements.txt` tells the cloud what to install. CrewAI is pinned, so a rebuild next "
    "month installs the same version. Secrets live in a git-ignored file locally, and in the "
    "Secrets box in the cloud.")
do("Run `git status` to prove no secret file is tracked.")
say("Deployment rule number one: code goes to Git, secrets go to the platform. If a key ever "
    "reaches GitHub, treat it as leaked: revoke it and make a new one.")
slide(14, "00:31", "Deploy, then show these five things")
do("On share.streamlit.io: Create app → repo `iamKaviB/crewai-demo`, branch `main`, main file "
   "path `streamlit_app/app.py`. Advanced settings: Python **3.12** (CrewAI needs a version "
   "below 3.14). Paste the secrets. Deploy.")
p("While it builds, show the class:")
bullets([
    "**The build log**: dependencies install in the cloud, not on your laptop.",
    "**The Secrets box**: where keys live in production.",
    "**The password gate**: without `APP_PASSWORD`, anyone with the link spends your tokens.",
    "**A full crew run**: ask the class to time it. Show the Usage tab: tokens and LLM requests.",
    "**Two tabs, and a refresh mid-run**: run in two tabs at once, then refresh one while it runs. "
    "Where did the work go?",
])
say("Don't explain the last one yet. Just notice it.")
note("If the build fails: read the log together, it's a real teaching moment. If it isn't fixed in "
     "two minutes, switch to your pre-deployed URL. Common causes: Python 3.14 selected, a missing "
     "package, or a secret name that doesn't match the code.")

# Section 5
section("37–42 · STRESS TEST", "Section 5: Where Streamlit stops")
slide(15, "00:37", "Scoring Streamlit against our six challenges")
ask("For each of the six challenges, what did you see in the demo?")
do("Collect answers for each row, then reveal the slide.")
table(["Challenge", "What we saw", "Verdict"], [
    ["Runtime", "The crew runs inside the web app process; a refresh loses the run; free apps "
                "sleep when idle", "Weak"],
    ["Security", "One shared API key for every visitor; one shared password", "Weak"],
    ["Memory", "`st.session_state` lives in one browser tab and disappears on refresh", "Weak"],
    ["Tools", "Each tool and its key is hard-wired into the code", "Manual"],
    ["Observability", "Only the app log", "Weak"],
    ["Cost", "Anyone with the link and password can start runs", "Risky"],
], [30, 115, 25])
say("Let's be fair to Streamlit. It is excellent for prototypes, internal demos and teaching. "
    "It simply isn't an agent runtime.")
slide(16, "00:40", "Streamlit gave us a UI. Production needs an agent runtime.")
say("This is the key idea of today. The UI and the agent runtime are two separate layers. Keep "
    "Streamlit as the face of the app, and move the crew behind a service built to run it. "
    "Let's build that service ourselves, right now.")

# Section 6
section("42–57 · LIVE DEMO 2", "Section 6: The crew as a container API")
slide(17, "00:42", "Level 3: the crew as an API")
say("We move the crew out of the UI into its own service. It follows the same pattern as "
    "CrewAI's own platform: start a run, get an ID back immediately, then ask for its status.")
table(["Endpoint", "What it does"], [
    ["`GET /health`", "Liveness check for the host. No token needed."],
    ["`GET /inputs`", "Which inputs the crew needs: `topic`."],
    ["`POST /kickoff`", "Starts a run in the background and returns a `kickoff_id` at once."],
    ["`GET /status/{id}`", "`RUNNING`, `SUCCESS` with the report and token usage, or `FAILED` with the error."],
], [40, 130], bold_first=False)
slide(18, "00:44", "api/main.py: four production ideas")
do("Switch branches: `git checkout dev`. Open `api/main.py`. The core is short:")
code('''
API_TOKEN = os.getenv("API_TOKEN")
executor = ThreadPoolExecutor(max_workers=MAX_PARALLEL_RUNS)   # caps LLM spend
jobs: dict[str, dict] = {}       # demo only: use Redis or a database in production

@app.post("/kickoff", dependencies=[Depends(require_token)])
def kickoff(req: KickoffRequest) -> dict:
    kickoff_id = str(uuid.uuid4())
    jobs[kickoff_id] = {"kickoff_id": kickoff_id, "state": "RUNNING", ...}
    executor.submit(run_crew, kickoff_id, req.inputs.topic.strip())
    return {"kickoff_id": kickoff_id}

@app.get("/status/{kickoff_id}", dependencies=[Depends(require_token)])
def status(kickoff_id: str) -> dict:
    return jobs[kickoff_id]
''')
say("Four ideas. **Background jobs**: the request returns in milliseconds and the long run happens "
    "in a worker, so a refresh no longer loses it. **A bearer token**: no token, 401. **Input "
    "validation**: Pydantic rejects an empty or 500-character topic with a 422 before we spend a cent. "
    "**A concurrency cap**: at most two crews run at once, which is cost control. And failures are "
    "recorded as `FAILED` with the error, never silently lost.")
slide(19, "00:47", "Dockerfile: the unit every cloud runs")
code('''
FROM python:3.12-slim
WORKDIR /app
COPY api/requirements.txt api/requirements.txt
RUN pip install -r api/requirements.txt      # cached layer: rebuilds are fast
COPY src/ src/
COPY api/ api/
RUN useradd --create-home --uid 1000 appuser
USER appuser                                 # never run as root
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
''')
say("Dependencies are installed before the code is copied, so changing code doesn't reinstall "
    "CrewAI. It runs as a non-root user. And it reads the port from `$PORT`, which is how "
    "Render, Cloud Run and most hosts tell a container where to listen. This image is what every "
    "cloud runs, including AgentCore Runtime.")
do("Build and run it. Use `--env-file` so the key never appears on the projector:")
code('''
docker build -t crewai-api .
docker run --env-file .env -e API_TOKEN=demo123 -p 8000:8000 crewai-api
''')
slide(20, "00:50", "Make it public and call it")
code('''
cloudflared tunnel --url http://localhost:8000
# prints a public URL like https://<random-words>.trycloudflare.com
''')
do("Open `<tunnel-url>/docs`. Call `POST /kickoff` without authorizing: show the **401**. Click "
   "**Authorize**, enter `demo123`, call it again, copy the `kickoff_id`, then call "
   "`GET /status/{id}` until it says `SUCCESS`.")
say("That `/docs` page is generated from our code by FastAPI: the API documents itself.")
note("Why a tunnel and not a cloud host? In 2026 most free container hosts ask for a card "
     "(Render) or moved Docker to paid plans (Hugging Face Spaces). That is a real deployment "
     "constraint worth telling students. The same image runs unchanged on Render, Cloud Run or ECS. "
     "A quick tunnel's URL changes every run and needs the laptop on, so it's for demos only.")
slide(21, "00:53", "Streamlit becomes the front end")
do("Open the second Streamlit app, the one deployed from `dev`. Settings → Secrets, add "
   "`API_URL = \"<tunnel-url>\"` and "
   "`API_TOKEN = \"demo123\"`. Reboot the app, pick **Remote API** in the sidebar, run a topic. "
   "The `kickoff_id` appears while it polls.")
say("Now the UI and the runtime are separate layers: Streamlit draws the page, our container runs "
    "the crew. That is the production architecture. What got better? The run survives a refresh. "
    "Callers need a token. Spending is capped.",
    "What's still missing? Jobs live in memory, so a restart loses them. One instance, no "
    "scaling. One shared OpenAI key and no idea which user is calling. No memory between runs. "
    "No traces of what each agent thought. Everything left on this list is what an agent platform "
    "gives you as a managed service.")
note("Fallbacks: if Docker fails live, `docker run` the image you built yesterday. If the tunnel "
     "fails, show `localhost:8000/docs` on your own screen and skip the Streamlit remote step.")

# Section 7
section("57–70 · BEDROCK AND AGENTCORE", "Section 7: Amazon Bedrock and AgentCore (theory)")
slide(22, "00:57", "Three layers of Amazon Bedrock to keep apart")
say("“Bedrock” means three different things. Layer one: **Bedrock models**, one API for "
    "foundation models from several providers, paid per token. “Call a model.” Layer two: "
    "**Bedrock Agents**, the original managed agent, configured in the console with instructions, "
    "action groups and knowledge bases. “AWS builds the agent for you.” Layer three: **Bedrock "
    "AgentCore**, a platform to run and operate agents you build yourself, in any framework, with "
    "any model. “Bring your own agent, AWS runs it.”",
    "Our crew is already CrewAI code, so AgentCore is the natural fit. AWS lists CrewAI among the "
    "supported frameworks, with LangGraph, LlamaIndex, Strands and others, and it works with models "
    "inside or outside Bedrock.")
slide(23, "00:59", "Bedrock Agents vs AgentCore, and CrewAI AMP")
say("One sentence to remember: you **configure** a Bedrock Agent; you **deploy** to AgentCore. "
    "CrewAI also sells its own managed platform, AMP, which uses the same kickoff-and-status API "
    "we just built. AMP is crew-specific; AgentCore runs any framework inside your AWS account.")
slide(24, "01:01", "The AgentCore service map")
say("AgentCore is a set of modular services: use one or all. Five map directly onto our "
    "leftover problems: Runtime, Memory, Identity, Gateway and Observability.",
    "The others, in one breath each: Code Interpreter is a sandbox for running code. Browser is a "
    "cloud browser for web tasks. Policy sets rules on which tools an agent may call. Evaluations "
    "measures agent quality. AWS adds services often.")
note("Check the “What is Amazon Bedrock AgentCore?” page the week you teach, and update this slide.")
slide(25, "01:03", "Runtime: where the crew would run")
say("Runtime is the heart of it: serverless, each user session isolated, built for runs of "
    "minutes or hours, and it runs any framework as a container, like the one we just built.")
do("Open `agentcore_app.py` in the repo:")
code('''
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from agent.crew import AgentCrew

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload: dict) -> dict:
    topic = payload.get("topic") or payload.get("prompt") or "AI LLMs"
    result = AgentCrew().crew().kickoff(
        inputs={"topic": topic, "current_year": str(datetime.now().year)})
    return {"topic": topic, "report": result.raw}

if __name__ == "__main__":
    app.run()
''')
say("Three wrappers today: `app.py` for Streamlit, `api/main.py` for our container, "
    "`agentcore_app.py` for AgentCore. The same `kickoff` call in all three. The crew itself never "
    "changes. The deploy steps are in `DEPLOY_AWS.md`; we run them in Part 2.")
slide(26, "01:05", "Memory and Identity")
say("**Memory** gives the agent context that survives a restart: short-term memory for the current "
    "conversation, long-term memory for facts and preferences across sessions. Our `jobs` "
    "dictionary that vanishes on restart? This replaces it.",
    "**Identity** answers two questions. Inbound: who may call the agent? Only signed-in users from "
    "your identity provider, not one shared `demo123` token. Outbound: when the agent calls a tool, "
    "whose credentials does it use? Scoped credentials for that user, not one shared key.")
slide(27, "01:07", "Gateway, Observability and Policy")
say("**Gateway** turns things a company already has, such as REST APIs, Lambda functions or MCP "
    "servers, into MCP tools behind one secure endpoint. You register a tool once instead of "
    "hard-wiring it and its key into the code.",
    "**Observability** traces every step: each thought, model call and tool call, with tokens and "
    "timing, OpenTelemetry-compatible, viewed in CloudWatch. That replaces our container logs. "
    "**Policy** sets hard rules on which tools an agent may call.")
ask("Why is a platform rule safer than an instruction in the prompt?")
note("Answer: an LLM can be talked around an instruction in its prompt, for example by prompt "
     "injection. A rule enforced by the platform, outside the model, can't be argued with.")
slide(28, "01:09", "Our six challenges, three deployments")
table(["Challenge", "Streamlit", "Our container API", "AgentCore"], [
    ["Runtime", "Inside the web process; refresh loses the run", "Background jobs; one instance; lost on restart", "Serverless, isolated sessions, long runs"],
    ["Security", "Shared key and password", "Bearer token; still one shared key", "Identity: user sign-in, scoped tool credentials"],
    ["Memory", "One browser tab", "In-memory dictionary", "Short- and long-term Memory"],
    ["Tools", "Hard-wired", "Hard-wired", "Gateway: APIs and Lambda as MCP tools"],
    ["Observability", "App log", "Container logs", "Traces in CloudWatch"],
    ["Cost", "Anyone with the link", "Concurrency cap", "Pay per use, Policy, AWS budgets"],
], [27, 42, 48, 53])
say("Here is the whole lecture on one slide. Read each row left to right: what we built, what "
    "we improved by hand, and what a platform gives you. Take a photo of this one.")

# Section 8
section("70–75 · WRAP-UP", "Section 8: Recap and Q&A")
slide(29, "01:10", "Check yourself")
p("Give students one minute to discuss in pairs, then take answers.")
table(["Question", "Answer"], [
    ["Q1. Two ways an agent run differs from a web request?",
     "Any two: duration, non-determinism, cost per call, state, acting for a user, debugging needs."],
    ["Q2. Where does the OpenAI key live on Streamlit, and where never?",
     "In the Streamlit Secrets box, or a git-ignored secrets file locally. Never in code or in Git."],
    ["Q3. Why does `POST /kickoff` return an ID instead of the report?",
     "A run takes minutes, longer than a request should wait. The client polls `/status`, and a "
     "refresh doesn't lose the run."],
    ["Q4. Which AgentCore service fixes “one shared key for every user”? And “jobs lost on restart”?",
     "Identity for the first. Memory and Runtime sessions for the second."],
], [70, 100])
slide(30, "01:12", "Homework and Q&A")
say("Before Part 2: deploy your own copy of the crew on Streamlit Community Cloud. Run the "
    "container on your laptop and call it from `/docs`. Read the “What is Amazon Bedrock "
    "AgentCore?” page. And think: which of the six challenges matters most for your own project?")
do("Leave slide 28 up during Q&A.")

story.append(Paragraph("Likely student questions", S["h2"]))
table(["Question", "Short answer"], [
    ["Can't I just use Docker on EC2?", "Yes, that's level 3, which is demo 2. You then build jobs, auth, scaling and tracing yourself."],
    ["Why a tunnel and not a real cloud?", "Free container hosts mostly need a card now. The same image runs unchanged on Render, Cloud Run or ECS."],
    ["Why not CrewAI AMP?", "It's a good option if you're all-in on CrewAI. It gives the same kickoff and status API as a managed service."],
    ["Does AgentCore only work with Bedrock models?", "No. AWS says it works with models inside or outside Bedrock."],
    ["Do I have to rewrite my crew for AgentCore?", "No. You add a small entrypoint wrapper (`agentcore_app.py`); the crew stays the same."],
    ["What does AgentCore cost?", "It's consumption-based. Check the AWS pricing page and set a budget alert."],
    ["What's MCP?", "Model Context Protocol: a standard way for agents to discover and call tools. Gateway exposes your APIs as MCP tools."],
], [60, 110])

story.append(Paragraph("Sources to check before teaching", S["h2"]))
bullets([
    "AWS: “What is Amazon Bedrock AgentCore?” (docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)",
    "Streamlit Community Cloud docs: docs.streamlit.io/deploy",
    "FastAPI docs: fastapi.tiangolo.com",
    "Cloudflare quick tunnels: developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare",
    "CrewAI docs: docs.crewai.com",
])


# ---------------------------------------------------------------- build
def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, "Deploying AI Agents · Part 1 · Teaching script")
    canvas.drawRightString(190 * mm, 12 * mm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
    topMargin=18 * mm, bottomMargin=20 * mm,
    title="Deploying AI Agents · Part 1 · Teaching Script", author="crewai-demo",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"wrote {OUT}")
