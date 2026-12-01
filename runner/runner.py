import json
import re
import shutil
import subprocess
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

REPO = Path(__file__).resolve().parent.parent
WORK_DIR = Path.home() / "factory-work"
TIMEOUT_SECONDS = 30 * 60
TEST_TIMEOUT_SECONDS = 120
PRODUCT_DIR = "chess"

ALLOWED_TOOLS = ",".join([
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(git add:*)", "Bash(git commit:*)", "Bash(git status:*)",
    "Bash(git diff:*)", "Bash(git log:*)",
    "Bash(gh issue view:*)", "Bash(node --test:*)", "Bash(ls:*)",
])

# En eksisterende testfil: mappen tests/ eller filer som *.test.js
TEST_FILE = re.compile(r"(^|/)(tests?/|[^/]*\.test\.[cm]?js$)")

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


def changed_files(path):
    """Liste af (statusbogstav, sti) for alt, agenten har ændret i forhold til main."""
    out = git("diff", "--name-status", "origin/main...HEAD", cwd=path).stdout
    files = []
    for line in out.splitlines():
        parts = line.split("\t")
        for p in parts[1:]:
            files.append((parts[0][0], p))
    return files


def find_flags(files):
    flags = []
    for status, p in files:
        if p.startswith(".github/"):
            flags.append(f"changed {p}")
        elif TEST_FILE.search(p) and status in "MDR":
            flags.append(f"modified existing test file {p}")
    return flags


def run_tests(path):
    product = path / PRODUCT_DIR
    if not product.exists() or not any(product.rglob("*.test.*")):
        return "none", "No test files found"
    if shutil.which("node") is None:
        return "skipped", "node was not found on this machine"
    try:
        proc = subprocess.run(
            ["node", "--test"], cwd=product, capture_output=True, text=True,
            timeout=TEST_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return "failed", "Tests timed out"
    output = (proc.stdout + proc.stderr)[-1500:]
    return ("passed" if proc.returncode == 0 else "failed"), output


def run_task(issue):
    branch = f"issue-{issue}"
    result = {"tests": "n/a", "test_output": "", "files": [], "flags": []}
    try:
        path = prepare_worktree(issue)
        prompt = git("show", "origin/main:docs/agent-prompt.md", cwd=REPO).stdout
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
            files = changed_files(path)
            if not files:
                status, message = "STUCK", "Agent said DONE but made no commits"
            else:
                tests, output = run_tests(path)
                result.update(
                    tests=tests,
                    test_output=output,
                    files=sorted({p for _, p in files}),
                    flags=find_flags(files),
                )
                if git("status", "--porcelain", cwd=path).stdout.strip():
                    result["flags"].append(
                        "uncommitted changes were left in the work folder"
                    )
                if tests == "failed":
                    status, message = "STUCK", "Tests failed when the runner ran them"
                else:
                    git("push", "-u", "origin", branch, cwd=path)
        result.update(status=status, message=message, summary=text[-2000:])
    except subprocess.TimeoutExpired:
        result.update(status="STUCK", message="Timed out after 30 minutes")
    except Exception as exc:
        result.update(status="STUCK", message=f"Runner error: {exc}")
    results[issue] = result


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