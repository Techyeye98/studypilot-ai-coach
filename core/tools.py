"""Tool registry: the only functions agents may call to reach the notes, the calendar and the memory.
Each agent has an allow-list (least privilege): an agent that asks for a tool outside its list is refused.
Every call is written to the audit log, so the Safety & Log page shows which agent used which tool, with what input."""
from datetime import date

from core import audit
from memory import memory_manager as mem
from tools.retriever import get_index


def search_notes(query: str, k: int = 4) -> list:
    return get_index().search(query, k)


def list_topics() -> list:
    return get_index().topics()


def topic_notes(topic: str) -> str:
    return get_index().topic_text(topic)


def days_left(exam_date: str, today: str = "") -> int:
    t = date.fromisoformat(today) if today else date.today()
    return (date.fromisoformat(exam_date) - t).days


def topic_mastery() -> dict:
    return mem.mastery()


def past_lessons(topic: str) -> list:
    return [r["lesson"] for r in mem.reflections(topic, limit=3)]


def save_attempt(topic: str, score: int, total: int, mistakes: list) -> int:
    mem.save_attempt(topic, score, total, mistakes)
    return score


def save_lesson(topic: str, lesson: str) -> str:
    mem.add_reflection(topic, lesson)
    return lesson


TOOLS = {
    "search_notes": (search_notes, "Find note chunks relevant to a question (RAG)"),
    "list_topics": (list_topics, "List topic headings found in the notes"),
    "topic_notes": (topic_notes, "All note text of one topic"),
    "days_left": (days_left, "Days between today and the exam date"),
    "topic_mastery": (topic_mastery, "Mastery 0-1 per topic from past quiz attempts"),
    "past_lessons": (past_lessons, "Lessons the Critic wrote after earlier mistakes on a topic"),
    "save_attempt": (save_attempt, "Store a graded quiz attempt in episodic memory"),
    "save_lesson": (save_lesson, "Store a Critic lesson (reflection) in memory"),
}

ALLOWED = {
    "planner": {"list_topics", "days_left", "topic_mastery"},
    "tutor": {"search_notes", "past_lessons"},
    "quiz": {"topic_notes", "past_lessons", "save_attempt"},
    "critic": {"save_lesson"},
}


class ToolNotAllowed(PermissionError):
    pass


def use(name: str, agent: str, **kwargs):
    if name not in ALLOWED.get(agent, set()):
        audit.log("tool_denied", agent, tool=name)
        raise ToolNotAllowed(f"Agent '{agent}' is not allowed to use tool '{name}'")
    result = TOOLS[name][0](**kwargs)
    size = len(result) if isinstance(result, (list, dict, str)) else result
    audit.log("tool_call", agent, tool=name, args=kwargs, result=size)
    return result
