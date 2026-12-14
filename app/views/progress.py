import json
from datetime import datetime, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui
from common import status_chips
from core import llm
from memory import memory_manager as mem
from tools.retriever import get_index

DEMO = [("Agentic AI and Levels of Autonomy", [4, 5]), ("The ReAct Pattern", [2, 3, 4]), ("Agent Memory", [2, 2]),
        ("Retrieval-Augmented Generation and Vector Databases", [3, 5]), ("Tool Use and Function Calling", [5]),
        ("Multi-Agent Systems and Frameworks", [1, 3])]
DEMO_LESSONS = [("Agent Memory", "You mix up episodic memory (past events) with semantic memory (facts). Link each type to one example."),
                ("The ReAct Pattern", "You forgot that the Observation comes from the tool, not the model. Recite the Thought, Action, Observation cycle."),
                ("Multi-Agent Systems and Frameworks", "You confused CrewAI with AutoGen. CrewAI = crew with roles and tasks; AutoGen = agents in conversation.")]


def _seed_demo():
    start = datetime.now() - timedelta(days=6)
    k = 0
    for topic, scores in DEMO:
        for s in scores:
            mem.save_attempt(topic, s, 5, ts=(start + timedelta(hours=11 * k)).isoformat(timespec="seconds"), demo=True)
            k += 1
    for t, l in DEMO_LESSONS:
        mem.add_reflection(t, l)


def _mastery_chart(m):
    topics = [t for t in get_index().topics() if t in m] or list(m)
    vals = [m[t] * 100 for t in topics]
    labels = [f"{v:.0f}%  {'Weak' if v < 60 else 'Strong' if v >= 80 else 'Okay'}" for v in vals]
    fig = go.Figure(go.Bar(x=vals, y=topics, orientation="h", marker=dict(color=ui.SERIES[0], cornerradius=4),
                           text=labels, textposition="outside", textfont=dict(color=ui.INK),
                           hovertemplate="%{y}<br>Mastery %{x:.0f}%<extra></extra>"))
    fig.add_vline(x=60, line=dict(color=ui.WEAK, dash="dot", width=1.5))
    fig.add_annotation(x=60, y=1.04, yref="paper", text="weak below 60%", showarrow=False, font=dict(size=11, color=ui.WEAK))
    fig.update_layout(template=ui.PLOT, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", height=max(240, 70 + 42 * len(topics)), xaxis=dict(range=[0, 128], ticksuffix="%", tickvals=[0, 20, 40, 60, 80, 100]),
                      yaxis=dict(autorange="reversed", automargin=True), bargap=0.45, margin=dict(l=10, r=10, t=30, b=10))
    return fig


def _trend_chart(atts):
    df = pd.DataFrame(atts)
    df["pct"] = df["score"] / df["total"] * 100
    df["n"] = range(1, len(df) + 1)
    df["avg"] = df["pct"].rolling(3, min_periods=1).mean()
    fig = go.Figure()
    fig.add_bar(x=df["n"], y=df["pct"], name="Quiz score", marker=dict(color="#D9E7DF", cornerradius=4),
                customdata=df["topic"], hovertemplate="Quiz %{x}: %{y:.0f}%<br>%{customdata}<extra></extra>")
    fig.add_scatter(x=df["n"], y=df["avg"], name="3-quiz average", mode="lines+markers",
                    line=dict(color=ui.SERIES[0], width=2), marker=dict(size=8),
                    hovertemplate="Average %{y:.0f}%<extra></extra>")
    fig.update_layout(template=ui.PLOT, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", height=300, yaxis=dict(range=[0, 105], ticksuffix="%", automargin=True), xaxis=dict(title="Quiz number", dtick=1))
    return fig


def page():
    m, atts = mem.mastery(), mem.attempts()
    ui.head("Memory agent · episodic + reflective memory", "Proof that the coach <em>remembers</em> and improves.",
            "Every quiz is stored, recent attempts count more, and the Critic's lessons are fed back into the next "
            "lesson and quiz. Everything stays in memory/coach.db on your laptop.", status_chips())
    if not atts:
        ui.alert("No quiz history yet. Run an Autopilot session, or load a demo history to see this page filled.", ic="info")
        if st.button("Load demo history", icon=":material/dataset:"):
            _seed_demo()
            st.rerun()
        return
    avg = sum(m.values()) / len(m) * 100
    weak = sorted([t for t, v in m.items() if v < 0.6], key=m.get)
    first = atts[0]["score"] / atts[0]["total"] * 100
    last = sum(a["score"] / a["total"] for a in atts[-3:]) / len(atts[-3:]) * 100
    ui.stats([("donut_large", "Average mastery", f"{avg:.0f}<small>%</small>", f"{len(m)} topics tried", avg),
              ("trending_up", "Recent vs first quiz", f"{last - first:+.0f}<small>pts</small>",
               f"first {first:.0f}% → last three {last:.0f}%", None),
              ("history_edu", "Lessons stored", f"{len(mem.reflections())}", "written by the Critic", None),
              ("priority_high", "Weak topics", f"{len(weak)}", (weak[0][:30] + (f" +{len(weak) - 1} more" if len(weak) > 1 else "")) if weak else "none", None)])
    c1, c2 = st.columns([1.15, 1], gap="large")
    with c1, ui.card("mastery"):
        ui.title("bar_chart", "Mastery by topic", "Weighted average of the last three quiz attempts.")
        st.plotly_chart(_mastery_chart(m), use_container_width=True, theme=None,
                        config={"displayModeBar": False})
    with c2, ui.card("trend"):
        ui.title("show_chart", "Score over time", "Bars = each quiz, line = rolling average.")
        st.plotly_chart(_trend_chart(atts), use_container_width=True, theme=None,
                        config={"displayModeBar": False})
    ui.section("Lessons the coach learned about you", "Reflexion-style notes. The Tutor and Quiz Master read these next time.")
    refl = mem.reflections(limit=9)
    cols = st.columns(3)
    for i, r in enumerate(refl):
        with cols[i % 3]:
            ui.note(r["topic"], r["lesson"], r["ts"].replace("T", " "))
            st.write("")
    with st.expander("All quiz attempts (episodic memory table)"):
        df = pd.DataFrame(atts)[["ts", "topic", "score", "total", "mistakes", "demo"]]
        df["mistakes"] = df["mistakes"].map(lambda x: len(json.loads(x)) if x and x.startswith("[") else 0)
        st.dataframe(df.rename(columns={"mistakes": "wrong", "ts": "time"}), hide_index=True, use_container_width=True)
    with st.expander("Privacy: forget everything"):
        st.caption("Deletes all quiz attempts, lessons and plan versions. Your notes are not touched.")
        if st.checkbox("Yes, I understand this cannot be undone") and st.button("Forget all my data", type="primary"):
            mem.forget_all()
            st.rerun()
    ui.footer(llm.model_name())
