"""Planner agent: turns the student's goal into a day-wise study plan (task decomposition) and re-plans after
every quiz using memory (weak topics first, spaced revision). The schedule itself is computed by code so it is
always valid; the LLM only picks the relevant topics and writes the short explanation."""
from datetime import date, timedelta

from core import audit, llm
from core.config import MAX_HOURS_PER_DAY
from core.tools import use

LEARN, QUIZ, REVISE = 40, 10, 20          # minutes per session type
MAX_DAYS = 45
SPACING = 2                               # revise a topic again 2 days after learning it (spaced repetition)


def select_topics(goal: str, topics: list) -> list:
    """LLM picks which note topics the goal is about. Anything it invents is dropped; empty -> all topics."""
    if not topics:
        return []
    numbered = "\n".join(f"{i}. {t}" for i, t in enumerate(topics, 1))
    try:
        out = llm.ask_json(f"Student goal: {goal}\n\nTopics in the notes:\n{numbered}\n\n"
                           'Which topic numbers does the goal cover? If the goal is general (whole subject/exam), '
                           'return all. JSON: {"topics": [1, 2, ...]}',
                           "You are the Planner agent of a study coach.")
        picked = [topics[int(i) - 1] for i in out.get("topics", []) if str(i).isdigit() and 0 < int(i) <= len(topics)]
    except Exception as e:
        audit.log("llm_fallback", "planner", error=str(e)[:150])
        picked = []
    return list(dict.fromkeys(picked)) or list(topics)


def _order(topics, mastery, defer=None):
    """Weakest known topics first, then new topics in notes order, then strong ones.
    `defer` (the topic just quizzed) goes second, so the student does not repeat it straight away (interleaving)."""
    weak = sorted([t for t in topics if mastery.get(t) is not None and mastery[t] < 0.6], key=lambda t: mastery[t])
    new = [t for t in topics if t not in mastery]
    ok = [t for t in topics if mastery.get(t) is not None and mastery[t] >= 0.6]
    order = weak + new + ok
    if defer in order and len(order) > 1:
        order.remove(defer)
        order.insert(1, defer)
    return order


def build_schedule(topics, mastery, days, minutes_per_day, start, defer=None, revise_only=()):
    """Greedy fill of each day. Strong topics (>=0.8) only get a short revision, others learn + quiz,
    plus a spaced revision two days later. Last day is kept for full revision + mock quiz."""
    days = max(1, min(days, MAX_DAYS))
    study_days = days - 1 if days >= 3 else days
    blocks = []                                  # one block = topic + its sessions, kept on the same day
    for t in _order(topics, mastery, defer):
        short = mastery.get(t, 0) >= 0.8 or (t in revise_only and mastery.get(t, 0) >= 0.6)
        blocks.append((t, [("revise", REVISE)] if short else [("learn", LEARN), ("quiz", QUIZ)]))
    total = sum(m for _, ss in blocks for _, m in ss)
    capacity = study_days * minutes_per_day
    dropped = []
    if total and capacity / total < 0.5:         # far too little time: keep the most important topics only
        keep = max(1, capacity // 25)            # at least 25 min per kept topic
        blocks, dropped = blocks[:keep], [t for t, _ in blocks[keep:]]
        total = sum(m for _, ss in blocks for _, m in ss)
    scale = min(1.0, capacity / total) if total else 1.0
    # spread topics evenly instead of cramming the first days (never above the daily limit)
    cap = min(minutes_per_day, max(int((LEARN + QUIZ) * scale), -(-int(total * scale) // study_days)))
    plan = [{"date": (start + timedelta(d)).isoformat(), "items": []} for d in range(days)]
    load, block_load = [0] * days, [0] * days
    d = 0
    for t, sessions in blocks:
        ss = [(k, max(5, round(m * scale / 5) * 5)) for k, m in sessions]
        need = sum(m for _, m in ss)
        while d < study_days - 1 and block_load[d] and (block_load[d] + need > cap or load[d] + need > minutes_per_day):
            d += 1
        for k, m in ss:
            plan[d]["items"].append({"topic": t, "kind": k, "minutes": m, "done": False})
        load[d] += need
        block_load[d] += need
        r = d + SPACING                          # spaced revision only in spare time, so it never overloads a day
        if ss[0][0] == "learn" and r < study_days and load[r] + REVISE <= minutes_per_day:
            plan[r]["items"].append({"topic": t, "kind": "revise", "minutes": REVISE, "done": False})
            load[r] += REVISE
    if days >= 3:
        plan[-1]["items"].append({"topic": "All topics", "kind": "mock", "minutes": min(minutes_per_day, 90),
                                  "done": False})
    return plan, scale < 1.0 or bool(dropped), dropped


def _rationale(goal, ordered, mastery, days, tight):
    weak = [t for t in ordered if mastery.get(t) is not None and mastery[t] < 0.6]
    fallback = (f"{len(ordered)} topics over {days} day(s). "
                + (f"Weak topics first: {', '.join(weak[:3])}. " if weak else "New topics in the order of your notes. ")
                + "Each topic is learned, quizzed, then revised two days later (spaced repetition)."
                + (" Time is tight, so sessions were shortened or low-priority topics left out." if tight else ""))
    try:
        txt = llm.ask(f"Goal: {goal}\nDays left: {days}\nTopic order: {ordered}\nWeak topics (from memory): {weak}\n"
                      f"Tight schedule: {tight}\nIn 2-3 short sentences explain this plan to the student. "
                      "Mention weak topics first and spaced revision. No lists.",
                      "You are the Planner agent of a friendly study coach.")
        return txt.strip() or fallback
    except Exception as e:
        audit.log("llm_fallback", "planner", error=str(e)[:150])
        return fallback


def make_plan(goal, exam_date, hours_per_day, topics=None, mastery=None, today=None, explain=True, defer=None,
              revise_only=()) -> dict:
    today = date.fromisoformat(today) if isinstance(today, str) else (today or date.today())
    all_topics = topics if topics is not None else use("list_topics", "planner")
    mastery = mastery if mastery is not None else use("topic_mastery", "planner")
    chosen = select_topics(goal, all_topics)
    days = max(1, use("days_left", "planner", exam_date=str(exam_date), today=today.isoformat()))
    hours = max(0.5, min(float(hours_per_day), MAX_HOURS_PER_DAY))
    sched, tight, dropped = build_schedule(chosen, mastery, days, int(hours * 60), today, defer, revise_only)
    ordered = _order(chosen, mastery, defer)
    plan = {"goal": goal, "exam_date": str(exam_date), "hours_per_day": hours, "created": today.isoformat(),
            "topics": chosen, "days": sched, "tight": tight, "dropped": dropped,
            "rationale": _rationale(goal, ordered, mastery, days, tight) if explain else ""}
    audit.log("plan_created", "planner", topics=len(chosen), days=len(sched), tight=tight)
    return plan


def next_item(plan):
    """First unfinished learn/revise session, in date order: this is what the autonomous loop teaches next."""
    for d in plan.get("days", []):
        for it in d["items"]:
            if not it["done"] and it["kind"] in ("learn", "revise"):
                return d["date"], it
    return None, None


def mark_done(plan, topic):
    """Tick the next open learn/revise session of this topic, and its quiz."""
    study = quiz = False
    for d in plan["days"]:
        for it in d["items"]:
            if it["topic"] != topic or it["done"]:
                continue
            if not study and it["kind"] in ("learn", "revise"):
                it["done"] = study = True
            elif study and not quiz and it["kind"] == "quiz":
                it["done"] = quiz = True
    return plan


def first_day(plan, topic):
    for d in plan["days"]:
        if any(i["topic"] == topic and not i["done"] for i in d["items"]):
            return d["date"]
    return None


def replan(plan, mastery, today=None, reason="quiz result", just_done=None) -> dict:
    """Self-improving step: rebuild the rest of the plan from today with the new mastery, keep finished work,
    and report what moved (e.g. a weak topic pulled earlier)."""
    today = date.fromisoformat(today) if isinstance(today, str) else (today or date.today())
    done = [dict(it, date=d["date"]) for d in plan["days"] for it in d["items"] if it["done"]]
    learned = {it["topic"] for it in done if it["kind"] == "learn"}
    revised = {it["topic"] for it in done if it["kind"] == "revise"}
    weak = {t for t in learned | revised if mastery.get(t, 1) < 0.6}
    todo = [t for t in plan["topics"] if t not in revised or t in weak]   # finished = learned + revised + not weak
    new = make_plan(plan["goal"], plan["exam_date"], plan["hours_per_day"], topics=todo, mastery=mastery,
                    today=today, explain=False, defer=just_done,
                    revise_only=learned - weak)
    new["topics"] = plan["topics"]                       # keep the full syllabus of the goal
    new["done_log"] = plan.get("done_log", []) + done
    changes, moved = [], 0
    for t in todo:
        a, b = first_day(plan, t), first_day(new, t)
        if t in weak and b:
            changes.append(f"{t}: mastery {int(mastery.get(t, 0) * 100)}%, so it will be taught again on {b}")
        elif a and b and b < a:
            moved += 1
    if moved:
        changes.append(f"You are ahead of the plan, so {moved} upcoming topic(s) moved earlier")
    new["changes"] = changes
    new["rationale"] = plan.get("rationale", "")
    audit.log("replanned", "planner", reason=reason, changes=changes)
    return new
