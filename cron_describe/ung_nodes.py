"""UNG node adapters for cron-describe — JSON-in/JSON-out cron description and scheduling.

Pure top-level functions over the documented public API (``CronExpression``).
Reference instants are passed as ISO-8601 parameters, so every node is fully
deterministic — no hidden dependence on the wall clock.  Each function returns
a dict keyed by its declared output port names.
"""
from __future__ import annotations

from datetime import datetime

from cron_describe import CronExpression


def describe_cron(expr: str) -> dict:
    """Describe a 5-field cron expression in plain English."""
    return {"report": {"description": CronExpression.parse(expr).describe()}}


def next_runs(expr: str, now: str, count: int = 5) -> dict:
    """List the next fire times of a cron expression after an ISO-8601 instant."""
    after = datetime.fromisoformat(now)
    runs = CronExpression.parse(expr).next_runs(after, int(count))
    return {"runs": [dt.isoformat() for dt in runs]}


def check_expression(expr: str) -> dict:
    """Validate a cron expression; report the parse error instead of raising."""
    try:
        CronExpression.parse(expr)
    except ValueError as exc:
        return {"verdict": {"valid": False, "error": str(exc)}}
    return {"verdict": {"valid": True, "error": ""}}


def matches_instant(expr: str, at: str) -> dict:
    """Test whether a cron expression fires at an exact ISO-8601 instant."""
    dt = datetime.fromisoformat(at)
    return {"verdict": {"matches": CronExpression.parse(expr).matches(dt)}}


_TAGS = ["license.mit", "runtime.python", "dependency-free"]

NODES = [
    {
        "fn": describe_cron,
        "id": "amarel.crondescribe.describe-cron",
        "capabilities": ["cron.describe"],
        "summary": "Turn a 5-field cron expression into a plain-English description.",
        "inputs": [
            {"name": "expr", "type_id": "amarel.types.text",
             "description": "5-field cron expression, e.g. '30 9 * * 1-5'."},
        ],
        "outputs": [
            {"name": "report", "type_id": "amarel.types.report",
             "description": "{'description': str} — the plain-English schedule."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": next_runs,
        "id": "amarel.crondescribe.next-runs",
        "capabilities": ["cron.next-runs"],
        "summary": "Compute the next N fire times of a cron expression after a fixed ISO instant.",
        "inputs": [
            {"name": "expr", "type_id": "amarel.types.text",
             "description": "5-field cron expression."},
        ],
        "outputs": [
            {"name": "runs", "type_id": "amarel.types.vector",
             "description": "ISO-8601 timestamps of the next fire times, ascending."},
        ],
        "parameters": [
            {"name": "now", "value_type": "string", "required": True},
            {"name": "count", "value_type": "integer", "default": 5,
             "required": False},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": check_expression,
        "id": "amarel.crondescribe.check-expression",
        "capabilities": ["cron.check"],
        "summary": "Validate a cron expression, reporting the parse error instead of raising.",
        "inputs": [
            {"name": "expr", "type_id": "amarel.types.text",
             "description": "Candidate cron expression."},
        ],
        "outputs": [
            {"name": "verdict", "type_id": "amarel.types.verdict",
             "description": "{'valid': bool, 'error': str}."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": matches_instant,
        "id": "amarel.crondescribe.matches-instant",
        "capabilities": ["cron.matches"],
        "summary": "Test whether a cron expression fires at an exact ISO-8601 instant.",
        "inputs": [
            {"name": "expr", "type_id": "amarel.types.text",
             "description": "5-field cron expression."},
        ],
        "outputs": [
            {"name": "verdict", "type_id": "amarel.types.verdict",
             "description": "{'matches': bool}."},
        ],
        "parameters": [
            {"name": "at", "value_type": "string", "required": True},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
]
