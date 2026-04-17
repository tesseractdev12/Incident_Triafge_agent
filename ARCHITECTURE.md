# Architecture Overview

## Agent Design

The agent uses the **ReAct** (Reasoning + Acting) pattern via Claude's native tool-use API.
Each iteration: think → pick tool → execute → observe → repeat.

```
Incident Created
      │
      ▼
┌─────────────────────────────────────────┐
│           Agent Orchestrator            │
│                                         │
│  1. Generate investigation plan         │
│  2. Loop (max N steps):                 │
│     a. Call Claude with tool schema     │
│     b. Claude returns tool_use block    │
│     c. Execute tool, append result      │
│     d. Stream step to WebSocket clients │
│  3. Reach AWAITING_APPROVAL             │
│     → pause, surface to operator        │
│  4. On approval: execute remediation    │
│  5. Verify → RESOLVED or FAILED         │
└─────────────────────────────────────────┘
```

## State Machine

```
PENDING ──► INVESTIGATING ──► AWAITING_APPROVAL ──► EXECUTING ──► RESOLVED
                │                      │                 │
                ▼                      ▼                 ▼
            FAILED               ESCALATED           FAILED
```

State is stored in SQLite so the server can crash and resume.
Each state transition is recorded as an `AgentStep` row with full tool input/output.

## Tool Set

| Tool | Purpose | Mock source |
|---|---|---|
| `fetch_logs` | Pull error/warn lines from log store | `services/mock_logging.py` |
| `query_metrics` | CPU, memory, latency, error-rate time series | `services/mock_monitoring.py` |
| `check_service_graph` | Upstream/downstream service dependencies | `services/mock_cmdb.py` |
| `search_runbooks` | Keyword search over runbook knowledge base | Static JSON fixtures |
| `execute_action` | Restart service / rollback deploy / scale up | Gated by approval flag |

## API Layer

```
GET  /api/incidents              list all incidents
POST /api/incidents              create + auto-trigger agent
GET  /api/incidents/{id}         incident detail + steps
POST /api/incidents/{id}/approve approve proposed actions
POST /api/incidents/{id}/reject  reject with reason
POST /api/incidents/{id}/pause   pause running agent
POST /api/incidents/{id}/resume  resume paused agent

WS   /ws/incidents/{id}          stream agent steps in real time
```

## State Persistence

- `Incident` table: metadata, current state, assigned severity
- `AgentStep` table: each tool call with inputs, outputs, timestamp, token cost
- `ProposedAction` table: actions awaiting approval, execution result

## Frontend

Single HTML page, vanilla JS. No build step — open directly via FastAPI's `StaticFiles`.
WebSocket connection streams agent steps as JSON events rendered into a live console.
Approval gate surfaces a modal when the agent reaches `AWAITING_APPROVAL`.

## What I Would Build Next

1. **Persistent memory across incidents** — vector store of past triage sessions so the
   agent learns from prior incidents affecting the same service
2. **Slack / PagerDuty integration** — real webhook intake and notification on resolution
3. **Multi-agent collaboration** — separate specialist agents (log analyst, metrics analyst)
   coordinated by a supervisor agent
4. **Feedback loop** — operators rate agent diagnosis quality; used to fine-tune prompts
5. **Audit trail export** — downloadable PDF incident report with full reasoning trace
