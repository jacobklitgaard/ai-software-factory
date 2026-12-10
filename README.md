# ai-software-factory

A small software factory. You write a rough idea as a GitHub issue, an AI step turns it
into a specification, a coding agent builds it in a container, and you review the pull
request. Only the human approves a task and merges.

## How it works

1. **Idea:** create an issue with the label `Ideas`.
2. **Refine:** n8n workflow `01` lets an AI step rewrite it into a specification (comment).
3. **Approve:** read the specification, then set the label `Approved` (only the human does this).
4. **Build:** workflow `02` sets `Building` and calls the runner, which starts Claude Code
   in a container with a closed network and no credentials.
5. **Check:** the runner runs the tests itself, flags changes to existing tests, and pushes
   the branch `issue-N`. Workflow `04` opens the pull request and sets `Your QA`.
6. **Review:** you read the pull request, write a QA comment and merge. Workflow `03` sets `Done`.

States are GitHub labels: `Ideas`, `Refining`, `Ready for approval`, `Approved`, `Building`,
`Your QA`, `Done`, plus `Waiting for you`, `Stuck` and `Flagged`.

## Repository

| Folder | Content |
| --- | --- |
| `chess/` | The product the factory builds (a chess game in plain JavaScript) |
| `n8n/` | The four n8n workflows as JSON files |
| `runner/` | The runner (FastAPI) and the agent image, proxy and network (`runner/agent/`) |
| `docs/` | Design, architecture diagrams, specification template and prompts |
| `tools/` | `metrics.py` (numbers from GitHub events) and `security-probe.sh` |

## Running it

You need Docker, n8n, `uv`, the GitHub CLI (`gh`) and a Claude Pro or Max plan.

1. **Labels and protection:** create the labels above, and protect `main` (a pull request is required).
2. **Agent image and proxy:**
   ```bash
   docker build -t factory-agent runner/agent
   (cd runner/agent && docker compose up -d)
   ```
3. **Model token:** run `claude setup-token`, and put the result in `runner/.env` as
   `CLAUDE_CODE_OAUTH_TOKEN=...` (the file is not committed).
4. **Runner:**
   ```bash
   cd runner && uv run uvicorn runner:app --port 8010
   ```
5. **n8n:** import the workflows in `n8n/`, add a GitHub credential (a fine-grained token with
   Issues, Pull requests and Contents) and an OpenAI credential, and publish them. n8n in Docker
   reaches the runner at `http://host.docker.internal:8010`.
6. **Use it:** create an issue with the label `Ideas`, read the specification, set `Approved`.

## Notes

- Metrics: `uv run tools/metrics.py` (needs `gh` to be logged in).
- Security: the agent runs as a normal user in a container on a closed network, sees only its
  clone and the issue text (read-only), and has no GitHub login. The model token is inside the
  container and can only be used against the allowed address. See `docs/` and the report.
- The factory does not clean up after itself (work folders and branches), and the runner keeps
  results in memory.

## Workflows

### 01 Refine task
![01 Refine task](docs/screenshots/01-refine-task.png)

### 02 Start task
![02 Start task](docs/screenshots/02-start-task.png)

### 03 Track pull requests
![03 Track pull requests](docs/screenshots/03-track-pull-requests.png)

### 04 Collect results
![04 Collect results](docs/screenshots/04-collect-results.png)