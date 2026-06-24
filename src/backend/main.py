from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uuid

from models import Scenario, GameSession, IssueSubmission, GameProgress, Score
from scenarios import list_scenarios, get_scenario
from config import settings
from ai_org_os import AIorgOSClient
from boss_ai import BossAI

app = FastAPI(title="dev-vendor-sim API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, GameSession] = {}
ai_org_os = AIorgOSClient()
boss_ai = BossAI()


@app.get("/")
async def root():
    return {"message": "dev-vendor-sim API"}


@app.get("/health")
async def health():
    resolved_path = ai_org_os.ai_org_os_path
    ai_org_os_exists = resolved_path.exists()
    return {
        "status": "ok",
        "ai_org_os_path": str(resolved_path),
        "ai_org_os_exists": ai_org_os_exists
    }


@app.get("/scenarios", response_model=list[Scenario])
async def get_scenarios():
    return list_scenarios()


@app.post("/game/start", response_model=GameSession)
async def start_game(scenario_id: str, org_template: str):
    if org_template not in ["speed", "quality"]:
        raise HTTPException(status_code=400, detail="org_template must be 'speed' or 'quality'")

    try:
        get_scenario(scenario_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    guild = f"{org_template}-guild"

    session_id = str(uuid.uuid4())
    session = GameSession(
        session_id=session_id,
        scenario_id=scenario_id,
        org_template=org_template,
        created_at=datetime.now(),
        status="waiting_issue",
        guild=guild
    )
    sessions[session_id] = session
    return session


@app.post("/game/{session_id}/issue")
async def submit_issue(session_id: str, issue: IssueSubmission):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != "waiting_issue":
        raise HTTPException(status_code=400, detail="Session is not waiting for issue")

    try:
        issue_id = ai_org_os.submit_issue(
            title=issue.title,
            body=issue.body,
            guild=session.guild
        )
        session.issue_id = issue_id
        session.status = "processing"
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit issue to ai-org-os: {str(e)}")

    return {"message": "Issue submitted", "session_id": session_id, "issue_id": issue_id}


@app.get("/game/{session_id}/status", response_model=GameProgress)
async def get_game_status(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    minds = []
    current_step = "Waiting for issue"
    pr_url = None

    if session.status == "processing" and session.guild:
        minds = ai_org_os.get_minds_status(guild=session.guild)
        current_step = f"Processing ({len(minds)} minds active)"

        pr_url = ai_org_os.check_pr_created(session_id)
        if pr_url:
            session.status = "completed"
            current_step = "Completed"

    return GameProgress(
        session_id=session_id,
        status=session.status,
        current_step=current_step,
        minds_active=len(minds),
        pr_url=pr_url
    )


@app.post("/game/{session_id}/score", response_model=Score)
async def score_game(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != "completed":
        raise HTTPException(status_code=400, detail="Session is not completed yet")

    try:
        scenario = get_scenario(session.scenario_id)
        boss_request = "\n".join(scenario.boss_requests)

        issue_file = ai_org_os.ai_org_os_home / "issues" / "inbox" / f"{session.issue_id}.md"
        if not issue_file.exists():
            issue_file = ai_org_os.ai_org_os_home / "issues" / "archive" / f"{session.issue_id}.md"

        issue_title = ""
        issue_body = ""
        if issue_file.exists():
            with open(issue_file, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.split("\n")
                in_frontmatter = False
                body_lines = []

                for line in lines:
                    if line.strip() == "---":
                        if not in_frontmatter:
                            in_frontmatter = True
                        else:
                            in_frontmatter = False
                        continue

                    if in_frontmatter and line.startswith("title:"):
                        issue_title = line.split(":", 1)[1].strip()
                    elif not in_frontmatter:
                        body_lines.append(line)

                issue_body = "\n".join(body_lines).strip()

        elapsed_minutes = int((datetime.now() - session.created_at).total_seconds() / 60)

        score_result = boss_ai.score_issue(
            boss_request=boss_request,
            issue_title=issue_title,
            issue_body=issue_body,
            pr_diff="",
            execution_time_minutes=elapsed_minutes
        )

        return Score(
            session_id=session_id,
            **score_result
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to score: {str(e)}")
