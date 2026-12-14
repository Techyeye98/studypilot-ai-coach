"""The autonomous study loop, built with LangGraph:

   guard -> plan -> teach -> critique --(score low, retry)--> teach
                                   \\--(passed)--> make_quiz -> [pause: student answers] -> grade -> reflect -> replan

Goal -> Plan -> Execute -> Reflect. Every node is one agent; the Safety Guard can stop the run at any node
(blocked goal or step budget used up). The graph pauses before grading (human-in-the-loop) and continues
when the student submits answers."""
import operator
from datetime import date, timedelta
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from agents import critic, planner, quiz, safety, tutor
from core import audit
from core.config import MAX_LOOP_STEPS, MAX_TUTOR_RETRIES
from memory import memory_manager as mem

PHASE = {"guard": "Goal", "plan": "Plan", "teach": "Execute", "critique": "Reflect", "make_quiz": "Execute",
         "grade": "Execute", "reflect": "Reflect", "replan": "Plan"}
AGENT = {"guard": "Safety Guard", "plan": "Planner", "teach": "Tutor", "critique": "Critic", "make_quiz": "Quiz Master",
         "grade": "Quiz Master", "reflect": "Critic", "replan": "Planner"}


class State(TypedDict, total=False):
    goal: str
    plan: dict
    topic: str
    steps: int
    trace: Annotated[list, operator.add]
    draft: dict
    critiques: Annotated[list, operator.add]
    retries: int
    retry: bool
    quiz: dict
    answers: list
    result: dict
    lesson: str
    changes: list
    stop: str
    note: str


def _t(node, msg, **extra):
    return [{"node": node, "agent": AGENT[node], "phase": PHASE[node], "msg": msg, **extra}]


def guard(s: State):
    v = safety.check(s.get("goal", ""), where="autopilot goal")
    if not v.allowed:
        return {"stop": v.message, "steps": 1, "trace": _t("guard", f"Blocked ({v.category})")}
    return {"steps": 1, "note": v.note, "trace": _t("guard", "Goal is safe and on-topic")}


def plan(s: State):
    p = s.get("plan")
    if not p:
        p = planner.make_plan(s["goal"], (date.today() + timedelta(14)).isoformat(), 3)
        mem.save_plan(p, "autopilot created plan")
    day, item = planner.next_item(p)
    if not item:
        return {"plan": p, "stop": "Plan complete. Every topic is learned and quizzed.",
                "steps": s["steps"] + 1, "trace": _t("plan", "Nothing left in the plan")}
    return {"plan": p, "topic": item["topic"], "retries": 0, "steps": s["steps"] + 1,
            "trace": _t("plan", f"Next session: {item['kind']} '{item['topic']}' (planned for {day})")}


def teach(s: State):
    fb = "; ".join(s["critiques"][-1]["issues"]) if s.get("retries") else ""
    d = tutor.explain(f"Teach me the topic '{s['topic']}' for my exam.", s["topic"], feedback=fb)
    if not d["grounded"]:
        return {"draft": d, "steps": s["steps"] + 1,
                "stop": f"Your notes do not cover '{s['topic']}', so the session stopped instead of guessing. "
                        "Add notes for it on the Notes page.",
                "trace": _t("teach", "Topic not found in the notes, stopped")}
    what = "Rewrote the lesson using Critic feedback" if fb else "Wrote the lesson from your notes"
    return {"draft": d, "steps": s["steps"] + 1, "trace": _t("teach", f"{what} ({len(d['sources'])} sources)")}


def critique(s: State):
    d = s["draft"]
    c = critic.review(f"Teach {s['topic']}", d["answer"], d["sources"])
    retry = not c["passed"] and s.get("retries", 0) < MAX_TUTOR_RETRIES
    msg = f"Score {c['score']}/10, " + ("asked Tutor to rewrite" if retry else "approved" if c["passed"] else
                                        "retry limit reached, shown with warning")
    return {"critiques": [c], "retry": retry, "retries": s.get("retries", 0) + (1 if retry else 0), "steps": s["steps"] + 1,
            "trace": _t("critique", msg, score=c["score"])}


def make_quiz(s: State):
    q = quiz.make_quiz(s["topic"], n=5)
    return {"quiz": q, "steps": s["steps"] + 1,
            "trace": _t("make_quiz", f"Made {len(q['questions'])} questions (source: {q['source']}). Waiting for you.")}


def grade(s: State):
    r = quiz.grade(s["quiz"], s.get("answers") or [None] * len(s["quiz"]["questions"]))
    return {"result": r, "steps": s["steps"] + 1, "trace": _t("grade", f"You scored {r['score']}/{r['total']}")}


def reflect(s: State):
    lesson = critic.reflect_on_quiz(s["topic"], s["result"])
    return {"lesson": lesson, "steps": s["steps"] + 1, "trace": _t("reflect", "Lesson saved to memory")}


def replan(s: State):
    p = planner.mark_done(s["plan"], s["topic"])
    new = planner.replan(p, mem.mastery(), reason=f"quiz on {s['topic']}", just_done=s["topic"])
    mem.save_plan(new, f"after quiz on {s['topic']} ({s['result']['score']}/{s['result']['total']})")
    msg = "; ".join(new["changes"]) if new["changes"] else "No change needed, plan stays on track"
    return {"plan": new, "changes": new["changes"], "steps": s["steps"] + 1, "trace": _t("replan", msg)}


def _route(nxt):
    """After every node: stop if a node set 'stop' or the step budget is used up (safety)."""
    def r(s: State):
        if s.get("stop"):
            return END
        if not safety.StepBudget(MAX_LOOP_STEPS).ok(s.get("steps", 0)):
            return "budget"
        return nxt(s) if callable(nxt) else nxt
    return r


def budget(s: State):
    return {"stop": f"Safety stop: step limit ({MAX_LOOP_STEPS}) reached.",
            "trace": [{"node": "budget", "agent": "Safety Guard", "phase": "Reflect", "msg": "Step limit reached"}]}


def build():
    g = StateGraph(State)
    for name, fn in [("guard", guard), ("plan", plan), ("teach", teach), ("critique", critique),
                     ("make_quiz", make_quiz), ("grade", grade), ("reflect", reflect), ("replan", replan),
                     ("budget", budget)]:
        g.add_node(name, fn)
    g.set_entry_point("guard")
    g.add_conditional_edges("guard", _route("plan"))
    g.add_conditional_edges("plan", _route("teach"))
    g.add_conditional_edges("teach", _route("critique"))
    g.add_conditional_edges("critique", _route(lambda s: "teach" if s["retry"] else "make_quiz"))
    g.add_conditional_edges("make_quiz", _route("grade"))
    g.add_conditional_edges("grade", _route("reflect"))
    g.add_conditional_edges("reflect", _route("replan"))
    g.add_edge("replan", END)
    g.add_edge("budget", END)
    audit.log("graph_built", "system")
    return g.compile(checkpointer=MemorySaver(), interrupt_before=["grade"])
