"""Small helpers shared by the pages."""
from datetime import date, datetime

import streamlit as st

from core import llm
from memory import memory_manager as mem
from tools.retriever import get_index


def go(name):
    st.switch_page(st.session_state["pages"][name])


def plan():
    return mem.latest_plan()


def days_left(p):
    return (date.fromisoformat(p["exam_date"]) - date.today()).days if p else None


def today_items(p):
    if not p:
        return []
    t = date.today().isoformat()
    items = [it for d in p["days"] if d["date"] == t for it in d["items"]]
    if not items:   # behind schedule: show the next open day
        for d in p["days"]:
            if d["date"] >= t and d["items"]:
                return d["items"]
    return items


def progress_counts(p):
    if not p:
        return 0, 0
    learned = {i["topic"] for i in p.get("done_log", []) + [x for d in p["days"] for x in d["items"]]
               if i["kind"] == "learn" and i["done"]}
    return len(learned & set(p["topics"])), len(p["topics"])


@st.cache_data(ttl=20, show_spinner=False)
def _llm_online(provider: str) -> bool:
    """Checked at most every 20 s, so an offline Ollama does not add a 2 s wait to every click."""
    return llm.is_online()


def status_chips():
    online = _llm_online(llm.model_name())
    idx = get_index()
    return [("", f"LLM {llm.model_name()}", "on" if online else "off"),
            ("menu_book", f"{idx.stats()['chunks']} note chunks · {idx.backend}"),
            ("shield", "Safety guard on")]


def greeting():
    h = datetime.now().hour
    return "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"


def nice_date(iso):
    return date.fromisoformat(iso).strftime("%a, %d %b")
