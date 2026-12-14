"""StudyPilot design system: warm paper background, deep forest + saffron, serif headlines, top navigation.
All pages use these helpers so the app looks like one product."""
import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

PAPER, SURFACE, INK, MUTED, LINE = "#F6F3EC", "#FFFFFF", "#17231F", "#5E6A64", "#E4DED2"
FOREST, FOREST_2, SAFFRON, SAFFRON_BG = "#1E4D3B", "#2D6A4F", "#E9A23B", "#FBF0DA"
GOOD, WEAK = "#1F7A55", "#B3402A"                    # status (always with a label)
SERIES = ["#1F7A55", "#B87A0E", "#3F68C4"]          # validated categorical order (CVD-safe, 3:1 on white)

FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700"
         "&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=JetBrains+Mono:wght@400;500&display=swap")
ICONS = "https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,400,0,0"

CSS = f"""
<style>
@import url('{FONTS}');
@import url('{ICONS}');
html, body, .stApp, button, input, textarea, select, .stMarkdown {{ font-family: 'DM Sans', system-ui, sans-serif; }}
.stApp {{ background: {PAPER}; color: {INK}; }}
h1, h2, h3, .serif {{ font-family: 'Fraunces', Georgia, serif !important; letter-spacing: -0.015em; }}
.block-container {{ padding-top: 5.2rem; padding-bottom: 4rem; max-width: 1240px; }}
code, pre, .mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace !important; }}
.stAppDeployButton, #MainMenu, [data-testid="stToolbarActions"], [data-testid="stMainMenu"] {{ display: none !important; }}
.ms {{ font-family: 'Material Symbols Outlined'; font-weight: normal; font-style: normal; line-height: 1; display: inline-block;
       letter-spacing: normal; text-transform: none; white-space: nowrap; font-feature-settings: 'liga'; vertical-align: -0.18em; }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}

/* ---------- top navigation bar ---------- */
header[data-testid="stHeader"] {{ background: rgba(255,255,255,.92); backdrop-filter: blur(8px); height: 64px;
    border-bottom: 1px solid {LINE}; box-shadow: 0 1px 0 rgba(23,35,31,.02); }}
[data-testid="stHeaderLogo"] {{ height: 34px !important; max-width: 220px; }}
[data-testid="stTopNav"] {{ gap: 2px; }}
[data-testid="stTopNavLink"] {{ border-radius: 999px; padding: 6px 14px !important; transition: background .15s; }}
[data-testid="stTopNavLink"]:hover {{ background: #F1EDE4; }}
[data-testid="stTopNavLink"] span, [data-testid="stTopNavLink"] p {{ color: {MUTED} !important; font-weight: 600; font-size: .9rem; }}
[data-testid="stTopNavLink"][aria-current="page"] {{ background: {FOREST}; }}
[data-testid="stTopNavLink"][aria-current="page"] span, [data-testid="stTopNavLink"][aria-current="page"] p {{ color: #fff !important; }}
section[data-testid="stSidebar"] {{ display: none; }}

/* ---------- page head ---------- */
.head {{ display: grid; grid-template-columns: 1fr auto; gap: 28px; align-items: end; margin: 6px 0 22px;
    padding-bottom: 22px; border-bottom: 1px solid {LINE}; animation: up .4s ease-out; }}
.kicker {{ font-size: .74rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: #8A6A2B;
    display: flex; gap: 8px; align-items: center; }}
.kicker::before {{ content: ""; width: 22px; height: 2px; background: {SAFFRON}; display: inline-block; }}
.head h1 {{ font-size: 2.6rem; line-height: 1.08; font-weight: 600; margin: 10px 0 8px; padding: 0; color: {INK}; }}
.head h1 em {{ font-style: italic; color: {FOREST_2}; font-weight: 500; }}
.head p {{ color: {MUTED}; margin: 0; font-size: 1.02rem; max-width: 680px; line-height: 1.55; }}
.chips {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; }}
.chip {{ display: inline-flex; gap: 6px; align-items: center; font-size: .78rem; font-weight: 600; color: {INK};
    background: {SURFACE}; border: 1px solid {LINE}; border-radius: 999px; padding: 5px 11px; }}
.chip .ms {{ font-size: 16px; color: {FOREST_2}; }}
.chip.on::before {{ content: ""; width: 7px; height: 7px; border-radius: 50%; background: {GOOD}; }}
.chip.off::before {{ content: ""; width: 7px; height: 7px; border-radius: 50%; background: {WEAK}; }}

/* exam ticket */
.ticket {{ position: relative; background: {FOREST}; color: #fff; border-radius: 18px; padding: 18px 24px 16px; min-width: 250px;
    box-shadow: 0 18px 40px -18px rgba(30,77,59,.55); }}
.ticket::before, .ticket::after {{ content: ""; position: absolute; left: -9px; top: 50%; width: 18px; height: 18px;
    border-radius: 50%; background: {PAPER}; transform: translateY(-50%); }}
.ticket::after {{ left: auto; right: -9px; }}
.ticket .l {{ font-size: .7rem; letter-spacing: .14em; text-transform: uppercase; color: #B9D3C6; font-weight: 600; }}
.ticket .n {{ font-family: 'Fraunces', serif; font-size: 3rem; font-weight: 600; line-height: 1; margin: 6px 0 2px; }}
.ticket .n small {{ font-size: 1rem; font-weight: 500; color: #CFE0D7; margin-left: 4px; }}
.ticket .d {{ font-size: .82rem; color: #CFE0D7; border-top: 1px dashed rgba(255,255,255,.28); margin-top: 10px; padding-top: 9px; }}
.ticket .d b {{ color: {SAFFRON}; font-weight: 600; }}

/* ---------- stat strip ---------- */
.stats {{ display: grid; grid-template-columns: repeat(var(--n,4), minmax(0,1fr)); background: {SURFACE}; border: 1px solid {LINE};
    border-radius: 16px; margin-bottom: 22px; overflow: hidden; animation: up .5s ease-out; }}
.stat {{ padding: 16px 20px; border-right: 1px solid {LINE}; }}
.stat:last-child {{ border-right: none; }}
.stat .l {{ font-size: .78rem; color: {MUTED}; font-weight: 600; display: flex; gap: 6px; align-items: center; }}
.stat .l .ms {{ font-size: 17px; color: {FOREST_2}; }}
.stat .v {{ font-family: 'Fraunces', serif; font-size: 2rem; font-weight: 600; margin-top: 6px; line-height: 1.1;
    font-variant-numeric: tabular-nums; color: {INK}; }}
.stat .v small {{ font-family: 'DM Sans', sans-serif; font-size: .85rem; color: {MUTED}; font-weight: 500; margin-left: 3px; }}
.stat .s {{ font-size: .76rem; color: {MUTED}; margin-top: 4px; }}
.bar {{ height: 5px; background: #EEE9DF; border-radius: 99px; margin-top: 10px; overflow: hidden; }}
.bar i {{ display: block; height: 100%; background: {FOREST_2}; border-radius: 99px; }}

/* ---------- cards ---------- */
[class*="st-key-card"] {{ background: {SURFACE}; border: 1px solid {LINE} !important; border-radius: 16px !important;
    padding: 6px 6px 8px; box-shadow: 0 1px 2px rgba(23,35,31,.03); }}
.ttl {{ font-family: 'Fraunces', serif; font-size: 1.18rem; font-weight: 600; color: {INK}; display: flex; gap: 9px;
    align-items: center; margin: 2px 0 2px; }}
.ttl .ms {{ font-size: 21px; color: {FOREST_2}; }}
.sub {{ font-size: .85rem; color: {MUTED}; margin-bottom: 10px; }}
.sec {{ font-family: 'Fraunces', serif; font-size: 1.6rem; font-weight: 600; margin: 30px 0 2px; color: {INK}; }}
.sec-sub {{ color: {MUTED}; font-size: .92rem; margin-bottom: 14px; }}

/* session rows (today / plan) */
.row {{ display: flex; gap: 12px; align-items: center; padding: 11px 2px; border-bottom: 1px solid #F0EBE1; }}
.row:last-child {{ border-bottom: none; }}
.kind {{ flex: 0 0 auto; font-size: .68rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; padding: 4px 9px;
    border-radius: 6px; background: #E7F0EB; color: {FOREST}; min-width: 62px; text-align: center; }}
.kind.quiz {{ background: #E9EEF9; color: #2D4F99; }} .kind.revise {{ background: {SAFFRON_BG}; color: #8A5A0B; }}
.kind.mock {{ background: {INK}; color: #fff; }}
.row .t {{ flex: 1; font-weight: 500; font-size: .93rem; }}
.row .m {{ font-size: .8rem; color: {MUTED}; font-variant-numeric: tabular-nums; }}
.row.done .t {{ text-decoration: line-through; color: #9AA29E; }}
.row .ok {{ color: {GOOD}; font-size: 19px; }}

/* timetable */
.week {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(205px, 1fr)); gap: 12px; }}
.day {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 14px; padding: 12px 14px; animation: up .45s ease-out both; }}
.day.today {{ border: 1.5px solid {FOREST}; box-shadow: 0 10px 26px -16px rgba(30,77,59,.6); }}
.day .dh {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }}
.day .dn {{ font-family: 'Fraunces', serif; font-weight: 600; font-size: 1.05rem; }}
.day .dw {{ font-size: .72rem; color: {MUTED}; text-transform: uppercase; letter-spacing: .1em; font-weight: 600; }}
.day .it {{ display: flex; gap: 7px; align-items: flex-start; font-size: .8rem; padding: 4px 0; line-height: 1.3; }}
.day .it .kind {{ min-width: 0; font-size: .6rem; padding: 2px 6px; }}
.day .it.done {{ color: #9AA29E; text-decoration: line-through; }}
.day .tot {{ font-size: .72rem; color: {MUTED}; border-top: 1px dashed {LINE}; margin-top: 8px; padding-top: 6px; }}
.day.empty {{ background: transparent; border-style: dashed; color: {MUTED}; }}

/* agent team */
.team {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 14px; }}
.agent {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 16px; padding: 18px; transition: transform .18s, border-color .18s;
    animation: up .5s ease-out both; }}
.agent:hover {{ transform: translateY(-3px); border-color: {FOREST_2}; }}
.agent .top {{ display: flex; justify-content: space-between; align-items: center; }}
.agent .ic {{ width: 42px; height: 42px; border-radius: 12px; background: #E7F0EB; display: grid; place-items: center; }}
.agent .ic .ms {{ color: {FOREST}; font-size: 23px; }}
.agent .no {{ font-family: 'Fraunces', serif; font-style: italic; color: #B9AE98; font-size: 1.3rem; }}
.agent .nm {{ font-family: 'Fraunces', serif; font-size: 1.15rem; font-weight: 600; margin-top: 14px; }}
.agent .ds {{ font-size: .85rem; color: {MUTED}; margin-top: 4px; line-height: 1.5; min-height: 3em; }}
.agent .tools {{ margin-top: 12px; display: flex; flex-wrap: wrap; gap: 5px; }}
.agent .tools span {{ font-family: 'JetBrains Mono', monospace; font-size: .68rem; color: {FOREST}; background: #F1F6F3;
    border: 1px solid #DCE9E1; border-radius: 6px; padding: 2px 6px; }}

/* loop (Goal -> Plan -> Execute -> Reflect) */
.loop {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0; background: {SURFACE}; border: 1px solid {LINE};
    border-radius: 16px; overflow: hidden; margin-bottom: 18px; }}
.ph {{ padding: 14px 18px; position: relative; border-right: 1px solid {LINE}; transition: background .3s; }}
.ph:last-child {{ border-right: none; }}
.ph .k {{ font-size: .68rem; letter-spacing: .14em; text-transform: uppercase; color: #9AA29E; font-weight: 700; }}
.ph .n {{ font-family: 'Fraunces', serif; font-size: 1.25rem; font-weight: 600; color: #9AA29E; margin-top: 2px;
    display: flex; gap: 8px; align-items: center; }}
.ph .n .ms {{ font-size: 21px; }}
.ph .d {{ font-size: .78rem; color: #9AA29E; margin-top: 2px; }}
.ph.done .n, .ph.done .d {{ color: {INK}; }} .ph.done .n .ms {{ color: {GOOD}; }}
.ph.now {{ background: {FOREST}; }} .ph.now .k {{ color: {SAFFRON}; }} .ph.now .n, .ph.now .d {{ color: #fff; }}
.ph.now .n .ms {{ color: {SAFFRON}; }}
.ph::after {{ content: ""; position: absolute; left: 0; bottom: 0; height: 3px; width: 0; background: {SAFFRON}; }}
.ph.done::after {{ width: 100%; background: {GOOD}; }}

/* trace timeline */
.trace {{ border-left: 2px solid {LINE}; margin-left: 8px; padding-left: 18px; }}
.ev {{ position: relative; padding: 6px 0 10px; animation: up .35s ease-out both; }}
.ev::before {{ content: ""; position: absolute; left: -25px; top: 11px; width: 10px; height: 10px; border-radius: 50%;
    background: {SURFACE}; border: 2px solid {FOREST_2}; }}
.ev.bad::before {{ border-color: {WEAK}; background: {WEAK}; }}
.ev .a {{ font-size: .7rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: {FOREST_2}; }}
.ev .a i {{ font-style: normal; color: #9AA29E; font-weight: 600; margin-left: 6px; }}
.ev .x {{ font-size: .9rem; margin-top: 1px; }}
.ev .tm {{ font-family: 'JetBrains Mono', monospace; font-size: .7rem; color: #9AA29E; }}

/* critic badge, notes, sources */
.score {{ display: inline-flex; align-items: center; gap: 10px; border: 1px solid {LINE}; background: {SURFACE};
    border-radius: 12px; padding: 8px 14px; }}
.score .big {{ font-family: 'Fraunces', serif; font-size: 1.6rem; font-weight: 600; line-height: 1; }}
.score .lbl {{ font-size: .78rem; color: {MUTED}; line-height: 1.3; }}
.score.pass .big {{ color: {GOOD}; }} .score.fail .big {{ color: {WEAK}; }}
.note {{ background: {SAFFRON_BG}; border: 1px solid #F1DDB2; border-radius: 14px; padding: 14px 16px; font-size: .92rem;
    line-height: 1.5; position: relative; white-space: pre-line; }}
.note .h {{ font-size: .7rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: #8A5A0B; margin-bottom: 4px; }}
.note .t {{ font-family: 'JetBrains Mono', monospace; font-size: .7rem; color: #A88B57; margin-top: 6px; }}
.src {{ display: inline-flex; gap: 6px; align-items: center; font-size: .76rem; background: #F1F6F3; border: 1px solid #DCE9E1;
    color: {FOREST}; border-radius: 8px; padding: 4px 9px; margin: 3px 5px 3px 0; font-weight: 500; }}
.src b {{ font-family: 'JetBrains Mono', monospace; font-weight: 500; }}
.lesson {{ background: {SURFACE}; border: 1px solid {LINE}; border-left: 4px solid {FOREST}; border-radius: 12px;
    padding: 18px 22px; line-height: 1.65; }}
.alert {{ border-radius: 14px; padding: 14px 16px; display: flex; gap: 12px; align-items: flex-start; font-size: .92rem;
    background: #FBEAE6; border: 1px solid #F0C9BF; color: #6E2416; line-height: 1.5; }}
.alert .ms {{ color: {WEAK}; font-size: 22px; }}
.alert.ok {{ background: #E9F3EE; border-color: #C9E1D3; color: #1B4433; }} .alert.ok .ms {{ color: {GOOD}; }}

/* safety rules */
.rules {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; }}
.rule {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 14px; padding: 14px 16px; display: flex; gap: 12px; }}
.rule .ms {{ font-size: 22px; color: {FOREST}; background: #E7F0EB; border-radius: 10px; padding: 8px; height: fit-content; }}
.rule .nm {{ font-weight: 700; font-size: .92rem; }}
.rule .ds {{ font-size: .8rem; color: {MUTED}; margin-top: 2px; line-height: 1.45; }}

/* widgets */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{ border-radius: 999px; font-weight: 600;
    border: 1px solid {LINE}; padding: .45rem 1.1rem; }}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{ background: {FOREST}; border-color: {FOREST}; color: #fff; }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {{ background: {FOREST_2}; border-color: {FOREST_2}; }}
[data-testid="stTextAreaRootElement"], [data-testid="stTextInputRootElement"], [data-baseweb="select"] > div,
[data-testid="stDateInputField"] {{ background: #FBFAF6 !important; border-radius: 10px !important; }}
[data-testid="stExpander"] details {{ border-radius: 12px; border-color: {LINE}; background: {SURFACE}; }}
[data-testid="stChatMessage"] {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 14px; }}
.stRadio [role="radiogroup"] label {{ background: #FBFAF6; border: 1px solid {LINE}; border-radius: 10px; padding: 6px 10px;
    margin: 3px 0; width: 100%; }}
[data-testid="stDataFrame"] {{ border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; }}
.foot {{ margin-top: 48px; padding-top: 16px; border-top: 1px solid {LINE}; font-size: .78rem; color: {MUTED};
    display: flex; justify-content: space-between; }}
@media (max-width: 1000px) {{ .team, .rules {{ grid-template-columns: 1fr 1fr; }} .head {{ grid-template-columns: 1fr; }}
    .stats {{ grid-template-columns: 1fr 1fr; }} }}
</style>
"""

_t = go.layout.Template()
_t.layout = go.Layout(font=dict(family="DM Sans, sans-serif", size=13, color=INK), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", colorway=SERIES, margin=dict(l=10, r=20, t=30, b=10),
                      xaxis=dict(gridcolor="#EFEAE0", linecolor=LINE, zeroline=False, automargin=True, tickfont=dict(color=MUTED)),
                      yaxis=dict(gridcolor="#EFEAE0", linecolor=LINE, zeroline=False, automargin=True, tickfont=dict(color=MUTED)),
                      hoverlabel=dict(bgcolor=INK, font=dict(color="#fff", family="DM Sans")),
                      legend=dict(orientation="h", y=1.08, x=0))
PLOT = _t
pio.templates["studypilot"] = _t
pio.templates.default = "studypilot"

e = html.escape


def setup():
    st.markdown(CSS, unsafe_allow_html=True)


def icon(name):
    return f'<span class="ms">{name}</span>'


def head(kicker, title, text="", chips=(), side=""):
    """Page header. `title` may contain <em>..</em> for the italic accent word (trusted, written in code)."""
    chip_html = "".join(f'<span class="chip {c[2] if len(c) > 2 else ""}">{icon(c[0]) if c[0] else ""}{e(c[1])}</span>'
                        for c in chips)
    st.markdown(f'<div class="head"><div><div class="kicker">{e(kicker)}</div><h1>{title}</h1><p>{e(text)}</p>'
                f'<div class="chips">{chip_html}</div></div><div>{side}</div></div>', unsafe_allow_html=True)


def ticket(days, exam, sub):
    label = "day left" if days == 1 else "days left"
    return (f'<div class="ticket"><div class="l">Exam countdown</div><div class="n">{max(days, 0)}<small>{label}</small></div>'
            f'<div>{e(exam)}</div><div class="d">{sub}</div></div>')


def stats(items):
    """items: (icon, label, value, sub, bar_pct or None)."""
    cells = ""
    for ic, label, value, sub, pct in items:
        bar = f'<div class="bar"><i style="width:{max(0, min(100, pct))}%"></i></div>' if pct is not None else ""
        cells += f'<div class="stat"><div class="l">{icon(ic)}{e(label)}</div><div class="v">{value}</div>' \
                 f'<div class="s">{e(sub)}</div>{bar}</div>'
    st.markdown(f'<div class="stats" style="--n:{len(items)}">{cells}</div>', unsafe_allow_html=True)


def title(ic, text, sub=""):
    st.markdown(f'<div class="ttl">{icon(ic)}{e(text)}</div>' + (f'<div class="sub">{e(sub)}</div>' if sub else ""),
                unsafe_allow_html=True)


def section(text, sub=""):
    st.markdown(f'<div class="sec">{e(text)}</div>' + (f'<div class="sec-sub">{e(sub)}</div>' if sub else ""),
                unsafe_allow_html=True)


def card(key):
    return st.container(border=True, key=f"card_{key}")


def session_rows(items):
    rows = ""
    for it in items:
        done = it.get("done")
        rows += (f'<div class="row {"done" if done else ""}"><span class="kind {it["kind"]}">{it["kind"]}</span>'
                 f'<span class="t">{e(it["topic"])}</span><span class="m">{it["minutes"]} min</span>'
                 + ('<span class="ms ok">check_circle</span>' if done else "") + "</div>")
    st.markdown(rows or '<div class="sub">Nothing planned for today.</div>', unsafe_allow_html=True)


def loop(active=None, done=()):
    phases = [("Goal", "flag", "Safety Guard checks it"), ("Plan", "event_note", "Planner splits it"),
              ("Execute", "school", "Tutor teaches, Quiz tests"), ("Reflect", "psychology", "Critic scores, lessons saved")]
    cells = ""
    for i, (n, ic, d) in enumerate(phases, 1):
        cls = "now" if n == active else "done" if n in done else ""
        cells += f'<div class="ph {cls}"><div class="k">Step {i}</div><div class="n">{icon(ic)}{n}</div><div class="d">{d}</div></div>'
    st.markdown(f'<div class="loop">{cells}</div>', unsafe_allow_html=True)


def trace(events):
    out = ""
    for ev in events:
        bad = any(w in ev["msg"].lower() for w in ("blocked", "limit", "rewrite", "stopped"))
        out += (f'<div class="ev {"bad" if bad else ""}"><div class="a">{e(ev["agent"])}<i>{e(ev["phase"])}</i></div>'
                f'<div class="x">{e(ev["msg"])}</div></div>')
    st.markdown(f'<div class="trace">{out}</div>', unsafe_allow_html=True)


def score_badge(c, retries=0):
    cls = "pass" if c["passed"] else "fail"
    extra = f" after {retries} rewrite{'s' if retries > 1 else ''}" if retries else ""
    verdict = ("Approved" if c["passed"] else "Below threshold") + extra
    judge = f"LLM judge {c['judge']:.0f}" if c.get("judge") is not None else "LLM judge n/a"
    return (f'<span class="score {cls}"><span class="big">{c["score"]:.1f}</span><span class="lbl"><b>Critic · {verdict}</b>'
            f'<br>{judge} · grounding {int(c.get("support", 0) * 100)}%</span></span>')


def sources(hits):
    return "".join(f'<span class="src">{icon("description")}<b>S{i}</b> {e(h["source"])} · p.{h["page"]} · {e(h["topic"])}</span>'
                   for i, h in enumerate(hits, 1))


def note(header, text, ts=""):
    st.markdown(f'<div class="note"><div class="h">{e(header)}</div>{e(text)}'
                + (f'<div class="t">{e(ts)}</div>' if ts else "") + "</div>", unsafe_allow_html=True)


def alert(text, ok=False, ic=None):
    st.markdown(f'<div class="alert {"ok" if ok else ""}">{icon(ic or ("check_circle" if ok else "gpp_bad"))}'
                f'<div>{e(text)}</div></div>', unsafe_allow_html=True)


def footer(model):
    st.markdown(f'<div class="foot"><span>StudyPilot · AI-603 Autonomous &amp; AGI capstone · VNSGU TYBCA (AI)</span>'
                f'<span class="mono">{e(model)}</span></div>', unsafe_allow_html=True)
