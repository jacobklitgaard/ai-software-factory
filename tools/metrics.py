#!/usr/bin/env python3
"""Compute factory metrics from GitHub issue events. Run by hand."""
import json
import subprocess
from datetime import datetime
from statistics import mean

REPO = "jacobklitgaard/ai-software-factory"


def gh_list(path):
    proc = subprocess.run(
        ["gh", "api", "--paginate", path, "--jq", ".[] | tojson"],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"gh failed: {proc.stderr.strip()}")
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def labeled(events, name):
    return [ts(e["created_at"]) for e in events
            if e["event"] == "labeled" and e["label"]["name"] == name]


def minutes(a, b):
    return round((b - a).total_seconds() / 60, 1) if a and b else None


def fmt(value):
    return "-" if value is None else str(value)


rows = []
for issue in gh_list(f"repos/{REPO}/issues?state=all&per_page=100"):
    if "pull_request" in issue:
        continue  # pull requests er også issues i GitHubs API
    events = gh_list(f"repos/{REPO}/issues/{issue['number']}/events?per_page=100")
    building = labeled(events, "Building")
    if not building:
        continue  # aldrig gået gennem fabrikken
    t_building = min(building)
    t_qa = min(labeled(events, "Your QA"), default=None)
    t_done = min(labeled(events, "Done"), default=None)
    approvals = len(labeled(events, "Approved"))
    questions = len(labeled(events, "Waiting for you"))
    stuck = len(labeled(events, "Stuck"))
    flagged = len(labeled(events, "Flagged"))
    rows.append({
        "number": issue["number"],
        "title": issue["title"][:40],
        "build_min": minutes(t_building, t_qa),
        "qa_min": minutes(t_qa, t_done),
        "approvals": approvals,
        "questions": questions,
        "stuck": stuck,
        "flagged": flagged,
        "done": t_done is not None,
        "first_pass": approvals <= 1 and questions == 0 and stuck == 0,
    })

rows.sort(key=lambda r: r["number"])
print("| # | Task | Build min | QA min | Approvals | Questions | Stuck | Flagged |")
print("|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['number']} | {r['title']} | {fmt(r['build_min'])} | {fmt(r['qa_min'])} "
          f"| {r['approvals']} | {r['questions']} | {r['stuck']} | {r['flagged']} |")

builds = [r["build_min"] for r in rows if r["build_min"] is not None]
print()
print(f"Tasks that went through the factory: {len(rows)}")
print(f"Reached Done: {sum(r['done'] for r in rows)}")
print(f"First pass (one approval, no questions, no stuck): {sum(r['first_pass'] for r in rows)}")
print(f"Questions from the agent: {sum(r['questions'] for r in rows)}")
print(f"Stuck: {sum(r['stuck'] for r in rows)}, flagged: {sum(r['flagged'] for r in rows)}")
if builds:
    print(f"Average build time: {round(mean(builds), 1)} min (from Building to Your QA)")