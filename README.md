# Incident Triage Agent

An AI agent that automates on-call incident investigation end-to-end. Given an alert,
the agent gathers logs, metrics, and service context, diagnoses the root cause, proposes
remediation steps, and executes them after operator approval — all observable in real time
through a web UI.

## Quick Start

```bash
# 1. Clone and enter project
cd incident-triage-agent

# 2. Install dependencies (Python 3.11+)
pip install -r requirements.txt

# 3. Set your Anthropic API key
cp .env.example .env
# edit .env — set ANTHROPIC_API_KEY

# 4. Run
make dev

# 5. Open http://localhost:8000
```

All external services (monitoring, logging, CMDB) are mocked locally — no cloud accounts needed.

## Use Case

Platform engineers lose significant on-call time to manual incident investigation:
grep logs, check dashboards, read runbooks, decide to restart or rollback.
This agent automates the investigation phase while keeping humans in control
of irreversible actions.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md).

## Project Structure

```
incident-triage-agent/
├── backend/
│   ├── main.py            # FastAPI app entry point
│   ├── config.py          # Settings (pydantic-settings)
│   ├── database.py        # SQLAlchemy async engine
│   ├── models/            # ORM table definitions
│   ├── schemas/           # Pydantic request/response shapes
│   ├── api/               # FastAPI routers
│   │   ├── incidents.py   # Incident CRUD + trigger
│   │   ├── agent.py       # Agent control (approve/reject/pause)
│   │   └── ws.py          # WebSocket: real-time agent stream
│   ├── agent/
│   │   ├── orchestrator.py  # ReAct loop, Claude tool-use
│   │   ├── state.py         # State machine + persistence
│   │   ├── memory.py        # Context window management
│   │   └── tools/           # Each file = one agent tool
│   └── services/            # Mock external systems
└── frontend/
    ├── index.html
    └── static/
        ├── css/styles.css
        └── js/              # Vanilla JS, no build step
```
