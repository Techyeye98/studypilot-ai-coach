from datetime import date

import streamlit as st

import ui
from common import days_left, go, greeting, nice_date, plan, progress_counts, status_chips, today_items
from core import llm
from core.tools import ALLOWED
from memory import memory_manager as mem

AGENTS = [
    ("event_note", "Planner", "Breaks your goal into a day-wise plan and re-plans after every quiz.",
     sorted(ALLOWED["planner"])),
    ("school", "Tutor", "Teaches each topic only from your notes and cites the page of every fact.",
     sorted(ALLOWED["tutor"])),
    ("fact_check", "Critic", "Scores every lesson before you see it and makes the Tutor rewrite weak ones.",
     sorted(ALLOWED["critic"]) + ["grounding check"]),
    ("quiz", "Quiz Master", "Writes MCQs from the notes, checks your answers and finds weak spots.",
     sorted(ALLOWED["quiz"])),
    ("neurology", "Memory", "Remembers scores, mistakes and lessons across days (SQLite + notes index).",
     ["coach.db", "notes index"]),
    ("shield", "Safety Guard", "Blocks harmful or cheating requests, watches wellbeing and stops runaway loops.",
     ["rule check", "step budget"]),
]


def page():
    p = plan()
    m = mem.mastery()
    atts = mem.attempts()
    side = ""
    if p:
        dl = days_left(p)
        done, total = progress_counts(p)
        side = ui.ticket(dl, f"Exam on {nice_date(p['exam_date'])}", f"<b>{done}/{total}</b> topics learned · "
                         f"{p['hours_per_day']:g} h/day")
    ui.head(f"{greeting()} · {nice_date(date.today().isoformat())}",
            "Study smarter with a coach that <em>plans, teaches</em> and learns from you.",
            "Six AI agents work as a team: they plan your syllabus, teach from your own notes, test you, "
            "reflect on mistakes and adapt the plan on their own.", status_chips(), side)

    avg = round(sum(m.values()) / len(m) * 100) if m else 0
    weak = [t for t, _ in mem.weak_topics()]
    done, total = progress_counts(p)
    ui.stats([("donut_large", "Overall mastery", f"{avg}<small>%</small>", f"across {len(m)} topics tried", avg),
              ("task_alt", "Topics learned", f"{done}<small>/ {total or '-'}</small>", "in the current plan",
               (done / total * 100) if total else 0),
              ("quiz", "Quizzes taken", f"{len(atts)}", f"{sum(a['score'] for a in atts)} correct answers", None),
              ("priority_high", "Weak topics", f"{len(weak)}", "below 60% mastery", None)])

    left, right = st.columns([1.35, 1], gap="large")
    with left, ui.card("today"):
        ui.title("today", "Today's mission", "What the Planner scheduled for you today.")
        if p:
            ui.session_rows(today_items(p))
            c1, c2 = st.columns(2)
            if c1.button("Start autopilot session", type="primary", icon=":material/play_arrow:", width="stretch"):
                st.session_state["ap_autostart"] = True      # the Autopilot page starts the run on arrival
                go("autopilot")
            if c2.button("Open full plan", icon=":material/calendar_month:", width="stretch"):
                go("plan")
        else:
            st.markdown('<div class="sub">No plan yet. Tell the coach your goal and exam date to begin.</div>',
                        unsafe_allow_html=True)
            if st.button("Create my study plan", type="primary", icon=":material/add:"):
                go("plan")
    with right, ui.card("weak"):
        ui.title("psychology", "What the coach remembers", "Weak topics and the latest lesson from memory.")
        if weak:
            for t in weak[:4]:
                st.markdown(f'<div class="row"><span class="kind revise">{int(m[t] * 100)}%</span>'
                            f'<span class="t">{ui.e(t)}</span></div>', unsafe_allow_html=True)
        else:
            msg = "No weak topics right now, every topic tried is at 60% or more." if m else \
                "No weak topics yet. Take a quiz and the coach will start learning about you."
            st.markdown(f'<div class="sub">{msg}</div>',
                        unsafe_allow_html=True)
        r = mem.reflections(limit=1)
        if r:
            ui.note(f"Lesson · {r[0]['topic']}", r[0]["lesson"], r[0]["ts"].replace("T", " "))

    ui.section("The autonomous loop", "Every session runs this cycle by itself. You only answer the quiz.")
    ui.loop(done=("Goal", "Plan", "Execute", "Reflect") if atts else ())
    ui.section("Meet your agent team", "Each agent has one job. The tags show the tools it is allowed to call.")
    cards = "".join(f'<div class="agent"><div class="top"><div class="ic">{ui.icon(ic)}</div><div class="no">0{i}</div></div>'
                    f'<div class="nm">{nm}</div><div class="ds">{ds}</div><div class="tools">'
                    + "".join(f"<span>{t}</span>" for t in tools) + "</div></div>"
                    for i, (ic, nm, ds, tools) in enumerate(AGENTS, 1))
    st.markdown(f'<div class="team">{cards}</div>', unsafe_allow_html=True)
    ui.footer(llm.model_name())
