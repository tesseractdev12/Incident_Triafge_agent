"""
Tool registry — maps Claude tool names to async Python callables.
Each tool must accept **kwargs and return a JSON-serialisable dict.
"""
from backend.agent.tools.log_fetcher import fetch_logs
from backend.agent.tools.metrics_query import query_metrics
from backend.agent.tools.remediation import execute_action, propose_actions
from backend.agent.tools.runbook_search import search_runbooks
from backend.agent.tools.service_graph import check_service_graph

TOOL_REGISTRY = {
    "fetch_logs": fetch_logs,
    "query_metrics": query_metrics,
    "check_service_graph": check_service_graph,
    "search_runbooks": search_runbooks,
    "propose_actions": propose_actions,
    "execute_action": execute_action,
}

TOOL_SCHEMAS = [
    {
        "name": "fetch_logs",
        "description": "Fetch recent log lines for a service. Returns errors, warnings, and key events.",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string", "description": "Service name to fetch logs for"},
                "minutes": {"type": "integer", "description": "How many minutes back to look", "default": 30},
                "level": {"type": "string", "enum": ["error", "warn", "info", "all"], "default": "error"},
            },
            "required": ["service"],
        },
    },
    {
        "name": "query_metrics",
        "description": "Query time-series metrics for a service (CPU, memory, latency, error rate).",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "metric": {
                    "type": "string",
                    "enum": ["cpu", "memory", "latency_p99", "error_rate", "request_rate"],
                },
                "minutes": {"type": "integer", "default": 30},
            },
            "required": ["service", "metric"],
        },
    },
    {
        "name": "check_service_graph",
        "description": "Get the service dependency graph — upstream callers and downstream dependencies.",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
            },
            "required": ["service"],
        },
    },
    {
        "name": "search_runbooks",
        "description": "Search the runbook knowledge base for known issues matching symptoms.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Symptom or error keywords to search"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "propose_actions",
        "description": (
            "FINAL STEP: Propose remediation actions for human approval. "
            "Call this when you have determined the root cause and know what actions to take. "
            "The agent will pause until the operator approves or rejects."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "root_cause": {"type": "string", "description": "Clear explanation of what caused the incident"},
                "confidence": {"type": "number", "description": "Confidence 0-1"},
                "actions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "action_type": {"type": "string", "enum": ["restart", "rollback", "scale", "config_change", "manual"]},
                            "target": {"type": "string"},
                            "parameters": {"type": "object"},
                            "rationale": {"type": "string"},
                        },
                        "required": ["action_type", "target", "rationale"],
                    },
                },
            },
            "required": ["root_cause", "confidence", "actions"],
        },
    },
]
