import json
import pathlib

_RUNBOOKS_PATH = pathlib.Path(__file__).parent.parent.parent.parent / "data" / "runbooks.json"

_cache: list[dict] | None = None


def _load() -> list[dict]:
    global _cache
    if _cache is None:
        if _RUNBOOKS_PATH.exists():
            _cache = json.loads(_RUNBOOKS_PATH.read_text())
        else:
            _cache = _DEFAULT_RUNBOOKS
    return _cache


async def search_runbooks(query: str, **_) -> dict:
    runbooks = _load()
    q = query.lower()
    matches = [
        rb for rb in runbooks
        if q in rb["title"].lower() or any(q in kw.lower() for kw in rb["keywords"])
    ]
    return {"query": query, "matches": matches[:5]}


_DEFAULT_RUNBOOKS = [
    {
        "id": "rb-001",
        "title": "High CPU — Node.js service",
        "keywords": ["cpu", "high cpu", "cpu spike", "node", "event loop"],
        "symptoms": "CPU > 80% sustained for >5 minutes",
        "likely_causes": ["Infinite loop in request handler", "Blocking I/O on main thread"],
        "resolution": "1. Check flame graph. 2. Restart pod to recover. 3. Rollback last deploy.",
    },
    {
        "id": "rb-002",
        "title": "OOMKilled — container out of memory",
        "keywords": ["oom", "out of memory", "killed", "memory leak"],
        "symptoms": "Container repeatedly restarting with OOMKilled reason",
        "likely_causes": ["Memory leak", "Unexpected traffic spike", "Under-provisioned limits"],
        "resolution": "1. Increase memory limits. 2. Analyse heap dump. 3. Rollback if leak introduced in recent deploy.",
    },
    {
        "id": "rb-003",
        "title": "Database connection pool exhausted",
        "keywords": ["database", "db", "connection pool", "timeout", "postgres", "mysql"],
        "symptoms": "5xx errors on DB queries, 'connection refused' or 'pool exhausted' in logs",
        "likely_causes": ["Connection leak", "Slow queries holding connections", "DB overloaded"],
        "resolution": "1. Restart application to reset pool. 2. Check for long-running queries. 3. Scale DB read replicas.",
    },
    {
        "id": "rb-004",
        "title": "Deployment rollback procedure",
        "keywords": ["rollback", "deploy", "regression", "bad release"],
        "symptoms": "Error rate spike following a recent deployment",
        "likely_causes": ["Bug in new code", "Incompatible config change", "Schema migration issue"],
        "resolution": "1. Identify last known good version. 2. Trigger rollback deploy. 3. Verify metrics recover.",
    },
    {
        "id": "rb-005",
        "title": "Cascading failure — upstream dependency down",
        "keywords": ["cascade", "dependency", "upstream", "timeout", "circuit breaker"],
        "symptoms": "Service latency spikes; upstream dependency returning 5xx",
        "likely_causes": ["Upstream service outage", "Network partition", "Circuit breaker not configured"],
        "resolution": "1. Check upstream service health. 2. Enable circuit breaker / fallback. 3. Reduce timeout aggressively.",
    },
]
