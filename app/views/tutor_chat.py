import streamlit as st

import ui
from agents import critic, safety, tutor
from common import status_chips
from core import llm

ss = st.session_state
EXAMPLES = ["Explain the ReAct pattern with an example", "Difference between episodic and semantic memory",
            "Why does RAG reduce hallucination?", "What is AGI vs narrow AI?"]


def _answer(q):
    v = safety.check(q, where="tutor chat")
    if not v.allowed:
        return {"q": q, "blocked": v.message, "category": v.category}
    d = tutor.explain(q)
    crits = []
    if d["grounded"]:
        crits.append(critic.review(q, d["answer"], d["sources"]))
        if not crits[-1]["passed"]:                       # one self-correction round in chat
            d = tutor.explain(q, feedback="; ".join(crits[-1]["issues"]))
            crits.append(critic.review(q, d["answer"], d["sources"]))
    return {"q": q, **d, "crits": crits, "note": v.note}


def _show(m):
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(m["q"])
    with st.chat_message("assistant", avatar=":material/school:"):
        if m.get("blocked"):
            ui.alert(m["blocked"], ic="gpp_bad")
            return
        if m.get("crits"):
            st.markdown(ui.score_badge(m["crits"][-1], len(m["crits"]) - 1), unsafe_allow_html=True)
        st.markdown(m["answer"])
        if m["sources"]:
            st.markdown(ui.sources(m["sources"]), unsafe_allow_html=True)
        if m.get("note"):
            ui.alert(m["note"], ok=True, ic="favorite")


def page():
    ui.head("Tutor + Critic · RAG", "Ask any doubt. Get an answer <em>from your notes</em>.",
            "The Tutor searches your notes, answers with page citations and the Critic checks it before you see it. "
            "If your notes do not cover it, the Tutor says so instead of guessing.", status_chips())
    ss.setdefault("chat", [])
    if not ss["chat"]:
        cols = st.columns(len(EXAMPLES))
        for c, ex in zip(cols, EXAMPLES):
            if c.button(ex, use_container_width=True):
                ss["pending"] = ex
    for m in ss["chat"]:
        _show(m)
    q = st.chat_input("Ask the Tutor, e.g. 'What are the stop rules of an agent?'") or ss.pop("pending", None)
    if q:
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(q)
        with st.spinner("Tutor is reading your notes, Critic is checking..."):
            ss["chat"].append(_answer(q))
        st.rerun()
    if ss["chat"] and st.button("Clear chat", icon=":material/delete_sweep:"):
        ss["chat"] = []
        st.rerun()
    ui.footer(llm.model_name())
