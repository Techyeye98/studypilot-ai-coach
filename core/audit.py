"""Audit trail: every agent step and tool call is written to logs/audit.jsonl (one JSON per line).
Used by the Agent Log page so anyone can see what the AI did and why."""
import json
from datetime import datetime

from core.config import AUDIT_LOG


def log(event: str, agent: str = "system", **data):
    try:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
        row = {"time": datetime.now().isoformat(timespec="seconds"), "agent": agent, "event": event, **data}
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
