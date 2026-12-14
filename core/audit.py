"""Audit trail: every agent step and tool call is written to logs/audit.jsonl (one JSON per line).
Used by the Safety & Log page so anyone can see what the AI did and why.
Privacy: emails, phone numbers and Aadhaar-like numbers are hidden before anything is written."""
import json
import re
from datetime import datetime

from core.config import AUDIT_LOG

PII = re.compile(r"(\b[\w.+-]+@[\w-]+\.[\w.]+\b|\b(?:\+91[\s-]?)?[6-9]\d{9}\b|\b\d{4}\s?\d{4}\s?\d{4}\b)")


def redact(text: str) -> str:
    """Hide emails, Indian mobile numbers and 12-digit (Aadhaar-like) numbers."""
    return PII.sub("[hidden]", text or "")


def _clean(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    return value


def log(event: str, agent: str = "system", **data):
    try:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        row = {"time": datetime.now().isoformat(timespec="seconds"), "agent": agent, "event": event, **_clean(data)}
        with AUDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str, ensure_ascii=False) + "\n")
    except OSError:
        pass   # logging must never break the app


def read(last: int = 300) -> list:
    if not AUDIT_LOG.exists():
        return []
    rows = []
    for line in AUDIT_LOG.read_text(encoding="utf-8").splitlines()[-last:]:
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows[::-1]
