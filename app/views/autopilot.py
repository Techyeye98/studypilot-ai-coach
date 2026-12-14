import uuid

import streamlit as st

import ui
from common import go, plan, status_chips
from core import graph, llm
from core.config import CRITIC_MIN_SCORE, MAX_LOOP_STEPS

ss = st.session_state


@st.cache_resource
def get_graph():
    return graph.build()


def _cfg():
    return {"configurable": {"thread_id": ss["ap_thread"]}}


def _stream(inp, box):
    """Run the graph and show each agent step live as it happens."""
    g = get_graph()
    events = list(g.get_state(_cfg()).values.get("trace", [])) if inp is None else []
    for upd in g.stream(inp, _cfg(), stream_mode="updates"):
        for node, val in upd.items():
            if isinstance(val, dict):
                events += val.get("trace", [])
        with box.container():
            ui.trace(events)


def _phase(vals, nxt):
    done = {t["phase"] for t in vals.get("trace", [])}
    if vals.get("stop"):
        return None, done
    if nxt == ("grade",):
        return "Execute", {"Goal", "Plan"}
    if not nxt and vals.get("changes") is not None:
        return None, {"Goal", "Plan", "Execute", "Reflect"}
    return None, done


def page():
    p = plan()
    ui.head("Autonomous loop · LangGraph", "One click. The agents <em>run the session</em> themselves.",
            f"Planner picks the next topic, Tutor teaches it, Critic scores the lesson (rewrite if below "
            f"{CRITIC_MIN_SCORE}/10), Quiz Master tests you, then the Critic writes a lesson and the Planner re-plans. "
            f"Hard stop after {MAX_LOOP_STEPS} steps.", status_chips())
    if not p:
        ui.alert("Make a study plan first, so the agents know your goal.", ic="info")
        if st.button("Go to Study Plan", type="primary"):
            go("plan")
        return

    g = get_graph()
    state = g.get_state(_cfg()) if ss.get("ap_thread") else None
    vals, nxt = (state.values, state.next) if state else ({}, ())
    active, done = _phase(vals, nxt)
    ui.loop(active, done)

    c1, c2 = st.columns([1, 3])
    running = bool(nxt)
    autostart = ss.pop("ap_autostart", False) and not running
    if c1.button("Run next session" if vals else "Start session", type="primary", icon=":material/play_arrow:",
                 disabled=running, width="stretch") or autostart:
        ss["ap_thread"] = str(uuid.uuid4())
        ss.pop("ap_box", None)
        with st.status("Agents are working...", expanded=True) as s:
            _stream({"goal": p["goal"], "plan": p}, st.empty())
            s.update(label="Lesson ready, quiz waiting for you", state="complete", expanded=False)
        st.rerun()
    if running and c1.button("Abandon this session", icon=":material/close:", width="stretch"):
        ss.pop("ap_thread", None)
        st.rerun()
    if vals:
        c2.markdown(f'<div class="chips" style="margin-top:6px"><span class="chip">{ui.icon("route")}'
                    f'Step {vals.get("steps", 0)} of max {MAX_LOOP_STEPS}</span>'
                    + (f'<span class="chip">{ui.icon("school")}{ui.e(vals["topic"])}</span>' if vals.get("topic") else "")
                    + "</div>", unsafe_allow_html=True)
    if not vals:
        nxt_day = next(((d["date"], it) for d in p["days"] for it in d["items"]
                        if not it["done"] and it["kind"] in ("learn", "revise")), None)
        if nxt_day:
            ui.note("Up next from your plan", f"{nxt_day[1]['kind'].title()}: {nxt_day[1]['topic']} (planned for {nxt_day[0]})")
        return
    if vals.get("stop"):
        ui.alert(vals["stop"], ic="front_hand")
    if vals.get("note"):
        ui.alert(vals["note"], ok=True, ic="favorite")

    left, right = st.columns([1.7, 1], gap="large")
    with right, ui.card("trace"):
        ui.title("timeline", "Agent trace", "Every step, in order.")
        ui.trace(vals.get("trace", []))
    with left:
        draft, crits = vals.get("draft"), vals.get("critiques", [])
        if draft:
            with ui.card("lesson"):
                ui.title("school", f"Lesson: {vals['topic']}")
                if crits:
                    st.markdown(ui.score_badge(crits[-1], len(crits) - 1), unsafe_allow_html=True)
                st.markdown(draft["answer"])
                st.markdown(ui.sources(draft["sources"]), unsafe_allow_html=True)
            if len(crits) > 1 or (crits and crits[-1]["issues"]):
                with st.expander(f"Self-reflection: {len(crits)} Critic review(s)"):
                    for i, c in enumerate(crits, 1):
                        st.markdown(f"**Draft {i}: {c['score']}/10** ({'approved' if c['passed'] else 'rewrite'})  \n"
                                    + ("".join(f"- {x}\n" for x in c["issues"]) or "- No issues"))
        if nxt == ("grade",):
            _quiz(vals)
        elif vals.get("result"):
            _result(vals)
    ui.footer(llm.model_name())


def _quiz(vals):
    q = vals["quiz"]
    with ui.card("quiz"):
        ui.title("quiz", "Your turn: quick quiz", f"{len(q['questions'])} questions by the Quiz Master. "
                 "The loop is paused until you submit (human-in-the-loop).")
        with st.form("quiz_form", border=False):
            picks = [st.radio(f"**Q{i}.** {x['q']}", x["options"], index=None, key=f"aq{i}")
                     for i, x in enumerate(q["questions"], 1)]
            sent = st.form_submit_button("Submit answers", type="primary", icon=":material/send:")
    if sent and None in picks:
        ui.alert(f"Please answer all {len(picks)} questions before you submit. "
                 f"{picks.count(None)} still open.", ic="error")
    elif sent:
        answers = [x["options"].index(a) for x, a in zip(q["questions"], picks)]
        get_graph().update_state(_cfg(), {"answers": answers})
        with st.status("Grading, reflecting and re-planning...", expanded=True) as s:
            _stream(None, st.empty())
            s.update(label="Done", state="complete", expanded=False)
        st.rerun()


def _result(vals):
    r = vals["result"]
    pct = r["score"] / max(r["total"], 1)
    with ui.card("result"):
        ui.title("military_tech", "Result")
        ui.stats([("check", "Score", f"{r['score']}<small>/ {r['total']}</small>", f"{int(pct * 100)}% correct", pct * 100),
                  ("psychology", "Verdict", "Strong" if pct >= 0.8 else "Okay" if pct >= 0.6 else "Weak",
                   "saved to memory", None)])
        for m in r["mistakes"]:
            st.markdown(f"**{m['q']}**  \nYou chose *{m['chosen']}*. Correct: **{m['correct']}**. {m['why']}")
    c1, c2 = st.columns(2)
    with c1:
        ui.note("Lesson learned · Critic (Reflexion)", vals.get("lesson", ""))
    with c2:
        ch = vals.get("changes") or ["No change needed, plan stays on track"]
        ui.note("Plan update · Planner", "\n".join(f"• {c}" for c in ch))
