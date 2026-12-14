"""Long-term memory of the coach (SQLite, memory/coach.db).
- episodic: every quiz attempt (topic, score, mistakes) -> the coach remembers weak topics across days
- reflections: short lessons written after each quiz (Reflexion style) -> fed back into the next lesson
- plans: every study plan version -> shows how the plan adapted over time
Semantic memory (the notes) lives in tools/retriever.py."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from core.config import EPISODIC_DB

SCHEMA = """
CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, ts TEXT, topic TEXT, score INTEGER, total INTEGER,
                                    mistakes TEXT, demo INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS reflections(id INTEGER PRIMARY KEY, ts TEXT, topic TEXT, lesson TEXT);
CREATE TABLE IF NOT EXISTS plans(id INTEGER PRIMARY KEY, ts TEXT, reason TEXT, plan TEXT);
"""


@contextmanager
def _con(path=EPISODIC_DB):
    """Open, create tables if needed, commit on success and always close (no locked file on Windows)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    try:
        con.executescript(SCHEMA)
        yield con
        con.commit()
    finally:
        con.close()


def _now():
    return datetime.now().isoformat(timespec="seconds")


def save_attempt(topic, score, total, mistakes="", path=EPISODIC_DB, ts=None, demo=False):
    if isinstance(mistakes, (list, dict)):
        mistakes = json.dumps(mistakes, ensure_ascii=False)
    with _con(path) as con:
        con.execute("INSERT INTO attempts(ts, topic, score, total, mistakes, demo) VALUES (?,?,?,?,?,?)",
                    (ts or _now(), topic, int(score), int(total), mistakes, int(demo)))


def attempts(path=EPISODIC_DB) -> list:
    with _con(path) as con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute("SELECT * FROM attempts ORDER BY ts")]


def mastery(path=EPISODIC_DB) -> dict:
    """Topic -> mastery 0..1. Recent attempts count more (weights 1, 2, 3 for the last three)."""
    by_topic = {}
    for a in attempts(path):
        by_topic.setdefault(a["topic"], []).append(a["score"] / max(a["total"], 1))
    out = {}
    for t, scores in by_topic.items():
        last = scores[-3:]
        w = range(1, len(last) + 1)
        out[t] = round(sum(s * k for s, k in zip(last, w)) / sum(w), 2)
    return out


def weak_topics(threshold=0.6, path=EPISODIC_DB):
    """Topics whose mastery is below the threshold, weakest first: [(topic, mastery), ...]."""
    return sorted(((t, m) for t, m in mastery(path).items() if m < threshold), key=lambda x: x[1])


def add_reflection(topic, lesson, path=EPISODIC_DB):
    with _con(path) as con:
        con.execute("INSERT INTO reflections(ts, topic, lesson) VALUES (?,?,?)", (_now(), topic, lesson))


def reflections(topic=None, limit=50, path=EPISODIC_DB) -> list:
    q, args = "SELECT ts, topic, lesson FROM reflections", ()
    if topic:
        q, args = q + " WHERE topic = ?", (topic,)
    with _con(path) as con:
        rows = con.execute(q + " ORDER BY id DESC LIMIT ?", args + (limit,)).fetchall()
    return [{"ts": a, "topic": b, "lesson": c} for a, b, c in rows]


def save_plan(plan: dict, reason="new goal", path=EPISODIC_DB):
    with _con(path) as con:
        con.execute("INSERT INTO plans(ts, reason, plan) VALUES (?,?,?)", (_now(), reason, json.dumps(plan)))


def latest_plan(path=EPISODIC_DB):
    with _con(path) as con:
        row = con.execute("SELECT plan FROM plans ORDER BY id DESC LIMIT 1").fetchone()
    return json.loads(row[0]) if row else None


def plan_history(path=EPISODIC_DB) -> list:
    with _con(path) as con:
        return [{"ts": a, "reason": b} for a, b in con.execute("SELECT ts, reason FROM plans ORDER BY id DESC")]


def forget_all(path=EPISODIC_DB):
    """Privacy: the student can wipe everything the coach remembers."""
    with _con(path) as con:
        con.executescript("DELETE FROM attempts; DELETE FROM reflections; DELETE FROM plans;")
