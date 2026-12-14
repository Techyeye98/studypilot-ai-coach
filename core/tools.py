"""Tool registry: the functions agents are allowed to call. Every call is written to the audit log,
so the Agent Log page shows exactly which tool an agent used, with what input (tool-use + transparency)."""
from datetime import date

from core import audit
from core.config import ALLOW_WEB_SEARCH
from memory import memory_manager as mem
from tools.retriever import get_index


def search_notes(query: str, k: int = 4) -> list:
    return get_index().search(query, k)


def list_topics() -> list:
    return get_index().topics()


def days_left(exam_date: str, today: str = "") -> int:
    t = date.fromisoformat(today) if today else date.today()
    return (date.fromisoformat(exam_date) - t).days


def topic_mastery() -> dict:
    return mem.mastery()


def past_lessons(topic: str) -> list:
    return [r["lesson"] for r in mem.reflections(topic, limit=3)]


def web_search(query: str) -> str:
    if not ALLOW_WEB_SEARCH:
        return "Web search is turned off (ALLOW_WEB_SEARCH=false). The coach only uses your notes."
    try:
        from ddgs import DDGS
        return "\n".join(r["body"] for r in DDGS().text(query, max_results=3))
    except Exception as e:
        return f"Web search failed: {e}"


TOOLS = {
    "search_notes": (search_notes, "Find note chunks relevant to a question (RAG)"),
    "list_topics": (list_topics, "List topic headings found in the notes"),
    "days_left": (days_left, "Days between today and the exam date"),
    "topic_mastery": (topic_mastery, "Mastery 0-1 per topic from past quiz attempts"),
    "past_lessons": (past_lessons, "Lessons the coach wrote after earlier mistakes on a topic"),
    "web_search": (web_search, "Optional web search for extra examples (off by default)"),
}


def use(name: str, agent: str, **kwargs):
    fn = TOOLS[name][0]
    result = fn(**kwargs)
    size = len(result) if isinstance(result, (list, dict, str)) else result
    audit.log("tool_call", agent, tool=name, args=kwargs, result=size)
    return result
