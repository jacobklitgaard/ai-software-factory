# Architecture

## Components

```mermaid
flowchart LR
  H(["Human"])
  subgraph GH["GitHub"]
    IS["Issues and labels<br/>(task states)"]
    PR["Pull requests"]
    MAIN["main (protected)"]
  end
  subgraph N8N["n8n (Docker)"]
    W1["01 Refine task"]
    W2["02 Start task"]
    W3["03 Track pull requests"]
    W4["04 Collect results"]
  end
  AI["AI step<br/>(OpenAI gpt-5-mini)"]
  subgraph MAC["Local machine"]
    R["Runner<br/>(FastAPI, port 8010)"]
    WT["Git worktree per task<br/>(factory-work/issue-N)"]
    CC["Coding agent<br/>(Claude Code, headless)"]
  end

  H -- "idea, approval,<br/>QA and merge" --> IS
  W1 <-- "polls Ideas,<br/>sets labels, comments" --> IS
  W1 -- "rough task + prompt" --> AI
  W2 -- "polls Approved,<br/>sets Building" --> IS
  W2 -- "POST /task" --> R
  R --> WT
  WT --> CC
  R -- "checks, tests,<br/>push branch issue-N" --> GH
  W4 -- "GET /results" --> R
  W4 -- "creates pull request,<br/>sets Your QA" --> PR
  W3 -- "Your QA / Done" --> IS
  H -- "merges" --> PR
  PR --> MAIN
```

## One task from idea to done

```mermaid
sequenceDiagram
  actor You as Human
  participant GH as GitHub
  participant N as n8n
  participant R as Runner
  participant A as Coding agent
  You->>GH: issue with label Ideas
  N->>GH: poll, label Refining
  N->>GH: AI specification as comment, label Ready for approval
  You->>GH: read it, label Approved
  N->>GH: label Building
  N->>R: POST /task
  R->>A: start in its own worktree
  A-->>R: commits and STATUS line
  R->>R: run tests, look for flags
  R->>GH: push branch issue-N
  N->>R: GET /results
  N->>GH: create pull request, label Your QA
  You->>GH: QA comment and merge
  N->>GH: label Done
```

## Human gates

- `Approved`: only the human sets it, before anything is built.
- QA and merge: only the human merges, and `main` is protected.