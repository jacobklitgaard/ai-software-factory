import json
import re
import subprocess
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

REPO = Path(__file__).resolve().parent.parent
WORK_DIR = Path.home() / "factory-work"
TIMEOUT_SECONDS = 30 * 60

# Valg A: smal liste. Agenten kan ikke pushe, ændre labels eller køre andet.
ALLOWED_TOOLS = ",".join([
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(git add:*)", "Bash(git commit:*)", "Bash(git status:*)",
    "Bash(git diff:*)", "Bash(git log:*)",
    "Bash(gh issue view:*)", "Bash(node --test:*)", "Bash(ls:*)",
])

results = {}  # issue-nummer -> resultat
lock = threading.Lock()


class Task(BaseModel):
    issue: int


def git(*args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    )


def prepare_worktree(issue):
    branch = f"issue-{issue}"
    path = WORK_DIR / branch
    WORK_DIR.mkdir(exist_ok=True)
    git("fetch", "origin", cwd=REPO)
    if path.exists():
        return path  # genoptaget opgave: brug den eksisterende mappe
    branch_exists = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", branch], cwd=REPO
    ).returncode == 0
    if branch_exists:
        git("worktree", "add", str(path), branch, cwd=REPO)
    else:
        git("worktree", "add", "-b", branch, str(path), "origin/main", cwd=REPO)
    return path


def parse_status(text):
    matches = re.findall(
        r"^STATUS:\s*(DONE|QUESTION|STUCK)\b(.*)$", text, re.MULTILINE
    )
    if not matches:
        return "STUCK", "Agent did not end with a STATUS line"
    status, rest = matches[-1]
    return status, rest.strip()


def run_task(issue):
    branch = f"issue-{issue}"
    try:
        path = prepare_worktree(issue)
        prompt = (path / "docs" / "agent-prompt.md").read_text()
        prompt = prompt.replace("{ISSUE_NUMBER}", str(issue))
        proc = subprocess.run(
            ["claude", "-p", prompt,
             "--allowedTools", ALLOWED_TOOLS,
             "--output-format", "json"],
            cwd=path, capture_output=True, text=True, timeout=TIMEOUT_SECONDS,
        )
        try:
            text = json.loads(proc.stdout).get("result", "")
        except json.JSONDecodeError:
            text = proc.stdout
        status, message = parse_status(text)
        if status == "DONE":
            commits = int(git("rev-list", "--count", "origin/main..HEAD",
                              cwd=path).stdout.strip())
            if commits == 0:
                status, message = "STUCK", "Agent said DONE but made no commits"
            else:
                git("push", "-u", "origin", branch, cwd=path)
        results[issue] = {"status": status, "message": message,
                          "summary": text[-2000:]}
    except subprocess.TimeoutExpired:
        results[issue] = {"status": "STUCK", "message": "Timed out after 30 minutes"}
    except Exception as exc:
        results[issue] = {"status": "STUCK", "message": f"Runner error: {exc}"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/task")
def start_task(task: Task):
    with lock:
        if any(r["status"] == "running" for r in results.values()):
            raise HTTPException(status_code=409, detail="busy")
        results[task.issue] = {"status": "running"}
    threading.Thread(target=run_task, args=(task.issue,), daemon=True).start()
    return {"started": True}


@app.get("/results")
def get_results():
    return results