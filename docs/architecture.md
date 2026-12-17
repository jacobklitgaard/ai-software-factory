# Architecture

## Components

```mermaid
flowchart LR
  human(["You"])
  subgraph github ["GitHub"]
    issues["Issues and labels"]
    prs["Pull requests"]
    main["main (protected)"]
  end
  subgraph n8n ["n8n in Docker"]
    w1["01 Refine task"]
    w2["02 Start task"]
    w3["03 Track PRs"]
    w4["04 Collect results"]
  end
  ai["AI step<br/>OpenAI gpt-5-mini"]
  subgraph local ["Local machine"]
    runner["Runner (FastAPI)"]
    subgraph box ["Closed Docker network"]
      agent["Agent container<br/>Claude Code"]
      proxy["Proxy<br/>only api.anthropic.com"]
    end
  end
  api["Anthropic API"]

  human -->|"idea, Approved, QA"| issues
  human -->|"merge"| prs
  prs --> main
  w1 <-->|"Ideas to Ready for approval"| issues
  w1 -->|"rough task + prompt"| ai
  w2 -->|"Approved to Building"| issues
  w2 -->|"POST /task"| runner
  w4 -->|"GET /results"| runner
  w4 -->|"creates PR, sets Your QA"| prs
  w3 -->|"Done after merge"| issues
  runner -->|"clone, issue text"| agent
  agent --> proxy --> api
  runner -->|"tests, push branch issue-N"| prs
```

## One task from idea to Done

```mermaid
sequenceDiagram
  actor You
  participant GH as GitHub
  participant N as n8n
  participant AI as AI step
  participant R as Runner
  participant A as Agent container
  participant P as Proxy
  You->>GH: issue with label Ideas
  N->>GH: poll Ideas, set Refining
  N->>AI: rough task + prompt
  AI-->>N: specification
  N->>GH: comment, set Ready for approval
  You->>GH: read the specification, set Approved
  N->>GH: poll Approved, set Building
  N->>R: POST /task
  R->>R: clone repo, fetch issue text
  R->>A: start container with prompt, /workspace and /task
  A->>P: model calls (only api.anthropic.com allowed)
  A-->>R: STATUS line and commits
  R->>R: run tests in a container without network, find flags
  R->>GH: push branch issue-N
  N->>R: GET /results
  N->>GH: create pull request, set Your QA
  You->>GH: QA comment, merge
  N->>GH: poll closed pull requests, set Done
```