"""Tests never touch the real memory/log files and never need Ollama: a fake LLM answers instead."""
import json
import os
import sys
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ["COACH_DB"] = str(Path(_tmp) / "test.db")
os.environ["AUDIT_LOG"] = str(Path(_tmp) / "audit.jsonl")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

from core import llm  # noqa: E402
from memory import memory_manager as mem  # noqa: E402

GOOD_ANSWER = ("ReAct stands for Reasoning and Acting [S1].\n- The model writes a Thought, then an Action, then "
               "receives an Observation from the tool [S1].\n- The cycle repeats until the model writes a Final "
               "Answer [S1].\nRemember: ReAct checks facts with tools instead of guessing [S1].")


def fake_llm(prompt, system):
    if "Critic agent that checks" in system:
        return '{"score": 9, "issues": []}'
    if "Quiz Master" in system:
        return json.dumps({"questions": [{"q": f"Sample question {i}?", "options": ["w", "x", "y", f"z{i}"],
                                          "answer": 3, "why": "because"} for i in range(5)]})
    if "Planner" in system and "JSON" in system:
        return '{"topics": [1, 2, 3, 4]}'
    if "Tutor" in system:
        return GOOD_ANSWER
    return "A short lesson."


@pytest.fixture(autouse=True)
def fake(monkeypatch):
    llm.set_fake(fake_llm)
    mem.forget_all()
    yield
    llm.set_fake(None)
