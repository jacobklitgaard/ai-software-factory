import json
import re
import subprocess
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

REPO = Path(__file__).resolve().parent.parent
ENV_FILE = Path(__file__).resolve().parent / ".env"
WORK_DIR = Path.home() / "factory-work"
CLONES_DIR = WORK_DIR / "clones"
TASKS_DIR = WORK_DIR / "task"
TIMEOUT_SECONDS = 30 * 60
TEST_TIMEOUT_SECONDS = 120
PRODUCT_DIR = "chess"
IMAGE = "factory-agent"
NETWORK = "factory-internal"
PROXY = "http://factory-proxy:8888"

# Ekstra lag: containeren er den egentlige spærring.
ALLOWED_TOOLS = ",".join([
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(git add:*)", "Bash(git commit:*)", "Bash(git status:*)",
    "Bash(git diff:*)", "Bash(git log:*)",
    "Bash(node --test:*)", "Bash(ls:*)",
])

TEST_FILE = re.compile(r"(^|/)(tests?/|[^/]*\.test\.[cm]?js$)")

results = {}  # issue-nummer -> resultat
lock = threading.Lock()


class Task(BaseModel):
    issue: int


def run(args, cwd=None, timeout=None):
    return subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, timeout=timeout
    )


def git(*args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    )


def prepare_clone(issue):
    branch = f"issue-{issue}"
    path = CLONES_DIR / branch
    CLONES_DIR.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        url = git("remote", "get-url", "origin", cwd=REPO).stdout.strip()
        git("clone", url, str(path), cwd=CLONES_DIR)
    git("fetch", "origin", cwd=path)
    has_local = run(["git", "rev-parse", "--verify", "--quiet", branch],
                    cwd=path).returncode == 0
    has_remote = run(["git", "rev-parse", "--verify", "--quiet", f"origin/{branch}"],
                     cwd=path).returncode == 0
    if has_local:
        git("switch", branch, cwd=path)
    elif has_remote:
        git("switch", "-c", branch, f"origin/{branch}", cwd=path)
    else:
        git("switch", "-c", branch, "origin/main", cwd=path)
    return path


def write_task_files(issue):
    task_dir = TASKS_DIR / f"issue-{issue}"
    task_dir.mkdir(parents=True, exist_ok=True)
    proc = run(["gh", "issue", "view", str(issue), "--comments"],
               cwd=REPO, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"gh issue view failed: {proc.stderr.strip()}")
    (task_dir / "issue.md").write_text(proc.stdout)
    return task_dir


def run_agent(issue, clone, task_dir, prompt):
    name = f"factory-agent-{issue}"
    cmd = [
        "docker", "run", "--rm", "--name", name,
        "--network", NETWORK,
        "--env-file", str(ENV_FILE),
        "-e", f"HTTPS_PROXY={PROXY}", "-e", f"HTTP_PROXY={PROXY}",
        "--memory", "2g", "--cpus", "2", "--pids-limit", "256",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "-v", f"{clone}:/workspace",
        "-v", f"{task_dir}:/task:ro",
        IMAGE, "claude", "-p", prompt,
        "--allowedTools", ALLOWED_TOOLS,
        "--output-format", "json",
    ]
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        raise


def parse_status(text):
    matches = re.findall(
        r"^STATUS:\s*(DONE|QUESTION|STUCK)\b(.*)$", text, re.MULTILINE
    )
    if not matches:
        return "STUCK", "Agent did not end with a STATUS line"
    status, rest = matches[-1]
    return status, rest.strip()


def changed_files(path):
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


def run_tests(issue, clone):
    product = clone / PRODUCT_DIR
    if not product.exists() or not any(product.rglob("*.test.*")):
        return "none", "No test files found"
    name = f"factory-tests-{issue}"
    cmd = [
        "docker", "run", "--rm", "--name", name, "--network", "none",
        "--memory", "1g", "--pids-limit", "128", "--cap-drop", "ALL",
        "-v", f"{clone}:/workspace", "-w", f"/workspace/{PRODUCT_DIR}",
        IMAGE, "node", "--test",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=TEST_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return "failed", "Tests timed out"
    output = (proc.stdout + proc.stderr)[-1500:]
    return ("passed" if proc.returncode == 0 else "failed"), output


def run_task(issue):
    branch = f"issue-{issue}"
    result = {"tests": "n/a", "test_output": "", "files": [], "flags": []}
    try:
        if not ENV_FILE.exists():
            raise RuntimeError("runner/.env is missing (model token)")
        git("fetch", "origin", cwd=REPO)
        clone = prepare_clone(issue)
        task_dir = write_task_files(issue)
        prompt = git("show", "origin/main:docs/agent-prompt.md", cwd=REPO).stdout
        prompt = prompt.replace("{ISSUE_NUMBER}", str(issue))
        proc = run_agent(issue, clone, task_dir, prompt)
        try:
            text = json.loads(proc.stdout).get("result", "")
        except json.JSONDecodeError:
            text = proc.stdout + proc.stderr
        status, message = parse_status(text)
        if status == "DONE":
            files = changed_files(clone)
            if not files:
                status, message = "STUCK", "Agent said DONE but made no commits"
            else:
                tests, output = run_tests(issue, clone)
                result.update(
                    tests=tests,
                    test_output=output,
                    files=sorted({p for _, p in files}),
                    flags=find_flags(files),
                )
                if git("status", "--porcelain", cwd=clone).stdout.strip():
                    result["flags"].append(
                        "uncommitted changes were left in the clone"
                    )
                if tests == "failed":
                    status, message = "STUCK", "Tests failed when the runner ran them"
                else:
                    git("push", "-u", "origin", branch, cwd=clone)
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