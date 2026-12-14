from datetime import date, timedelta

import streamlit as st

import ui
from agents import planner, safety
from common import days_left, nice_date, plan, status_chips
from core import llm
from memory import memory_manager as mem
from tools.retriever import get_index


def _week(p):
    today = date.today().isoformat()
    cells = ""
    for i, d in enumerate(p["days"]):
        mins = sum(it["minutes"] for it in d["items"])
        items = "".join(f'<div class="it {"done" if it["done"] else ""}"><span class="kind {it["kind"]}">{it["kind"]}</span>'
                        f'<span>{ui.e(it["topic"])}</span></div>' for it in d["items"])
        cls = "today" if d["date"] == today else "" if d["items"] else "empty"
        wd = "Today" if d["date"] == today else date.fromisoformat(d["date"]).strftime("%A")
        cells += (f'<div class="day {cls}" style="animation-delay:{min(i, 12) * 30}ms"><div class="dh">'
                  f'<span class="dn">{date.fromisoformat(d["date"]).strftime("%d %b")}</span><span class="dw">{wd}</span></div>'
                  f'{items or "<div class=it>Free day / buffer</div>"}'
                  f'<div class="tot">{mins} min planned</div></div>')
    st.markdown(f'<div class="week">{cells}</div>', unsafe_allow_html=True)


def page():
    p = plan()
    if st.session_state.get("plan_note"):
        ui.alert(st.session_state.pop("plan_note"), ok=True, ic="favorite")
    ui.head("Planner agent · task decomposition", "Your goal, turned into a <em>day-wise</em> plan.",
            "The Planner picks the topics from your notes, puts weak ones first, adds spaced revision and a mock "
            "test, and keeps every day within healthy limits. It re-plans by itself after each quiz.", status_chips())

    with ui.card("goal"):
        ui.title("flag", "Set your goal")
        with st.form("goal_form", border=False):
            goal = st.text_area("What do you want to achieve?", value=p["goal"] if p else
                                "Prepare the full AI-603 Autonomous & AGI syllabus for my semester exam", height=80)
            c1, c2, c3 = st.columns([1, 1, 1.4])
            exam = c1.date_input("Exam date", value=date.fromisoformat(p["exam_date"]) if p and days_left(p) > 0
                                 else date.today() + timedelta(14), min_value=date.today() + timedelta(1))
            hours = c2.slider("Study hours per day", 0.5, 8.0, float(p["hours_per_day"]) if p else 2.0, 0.5)
            c3.markdown(f'<div class="sub" style="margin-top:28px">{len(get_index().topics())} topics found in your notes. '
                        "The Planner decides which ones your goal covers.</div>", unsafe_allow_html=True)
            go_btn = st.form_submit_button("Make my plan", type="primary", icon=":material/auto_awesome:")
        if go_btn:
            v = safety.check(goal, where="goal")
            if not v.allowed:
                ui.alert(v.message)
            else:
                with st.spinner("Planner agent is building your plan..."):
                    new = planner.make_plan(goal, exam.isoformat(), hours)
                    mem.save_plan(new, "new goal")
                st.session_state["plan_note"] = v.note
                st.rerun()

    if not p:
        return
    ui.section("Plan at a glance", f"{len(p['topics'])} topics · {len(p['days'])} days · exam on {nice_date(p['exam_date'])}")
    if p.get("changes"):
        ui.alert("Plan updated after your last quiz: " + "; ".join(p["changes"]), ok=True, ic="published_with_changes")
    if p.get("dropped"):
        ui.alert(f"Not enough time for everything, so these were left out: {', '.join(p['dropped'])}. "
                 "Add more hours per day or move the exam date to include them.", ic="warning")
    if p.get("rationale"):
        ui.note("Why this plan · Planner agent", p["rationale"])
    st.write("")
    _week(p)
    with st.expander(f"Plan versions ({len(mem.plan_history())}) - how the plan adapted over time"):
        for h in mem.plan_history()[:15]:
            st.markdown(f'<div class="row"><span class="m mono">{h["ts"].replace("T", " ")}</span>'
                        f'<span class="t">{ui.e(h["reason"])}</span></div>', unsafe_allow_html=True)
    ui.footer(llm.model_name())
