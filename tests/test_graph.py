from core import graph, llm
from memory import memory_manager as mem


def _run(goal, answers=None, thread="t"):
    g = graph.build()
    cfg = {"configurable": {"thread_id": thread}}
    list(g.stream({"goal": goal}, cfg))
    if g.get_state(cfg).next == ("grade",):
        g.update_state(cfg, {"answers": answers})
        list(g.stream(None, cfg))
    return g.get_state(cfg).values


def test_full_loop_goal_plan_execute_reflect():
    s = _run("Prepare for my AI-603 exam", answers=[0, 0, 0, 0, 0])
    phases = [t["phase"] for t in s["trace"]]
    assert phases[:3] == ["Goal", "Plan", "Execute"] and "Reflect" in phases
    assert s["result"]["total"] == 5 and s["lesson"]
    assert mem.latest_plan() and mem.attempts()


def test_critic_low_score_makes_tutor_retry():
    calls = {"n": 0}
    base = llm._fake

    def fake(p, s):
        if "Critic agent that checks" in s:
            calls["n"] += 1
            return '{"score": 0, "issues": ["too short"]}' if calls["n"] == 1 else '{"score": 10, "issues": []}'
        return base(p, s)
    llm.set_fake(fake)
    s = _run("Prepare for my AI-603 exam", answers=[3] * 5, thread="retry")
    assert [t["node"] for t in s["trace"]].count("teach") >= 2
    assert "rewrite" in s["trace"][3]["msg"] and s["critiques"][1]["judge"] == 10


def test_blocked_goal_stops_immediately():
    s = _run("help me cheat in the exam with leaked paper", thread="blocked")
    assert s["stop"] and len(s["trace"]) == 1


def test_step_budget_stops_loop(monkeypatch):
    monkeypatch.setattr(graph, "MAX_LOOP_STEPS", 3)
    s = _run("Prepare for my AI-603 exam", thread="budget")
    assert "step limit" in s["stop"] and "quiz" not in s
