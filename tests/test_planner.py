from agents import planner as P
from tools.retriever import get_index

TOPICS = get_index().topics()


def test_plan_covers_all_topics_within_daily_limit():
    p = P.make_plan("Prepare AI-603", "2026-12-26", 2, topics=TOPICS, mastery={}, today="2026-12-12")
    assert len(p["days"]) == 14
    planned = {i["topic"] for d in p["days"] for i in d["items"] if i["kind"] == "learn"}
    assert planned == set(P.select_topics("x", TOPICS)) == set(TOPICS[:4])   # fake LLM picks topics 1-4
    assert all(sum(i["minutes"] for i in d["items"]) <= 120 for d in p["days"])
    assert p["days"][-1]["items"][-1]["kind"] == "mock"


def test_weak_topic_first_and_hours_capped():
    p = P.make_plan("Exam", "2026-12-20", 20, topics=TOPICS[:4], mastery={TOPICS[3]: 0.2}, today="2026-12-12")
    assert p["hours_per_day"] == 8
    assert P.next_item(p)[1]["topic"] == TOPICS[3]


def test_too_little_time_drops_topics():
    p = P.make_plan("Exam", "2026-12-13", 1, topics=TOPICS, mastery={}, today="2026-12-12")
    assert p["tight"] and p["dropped"]


def test_replan_teaches_weak_topic_again():
    p = P.make_plan("Exam", "2026-12-20", 2, topics=TOPICS[:4], mastery={}, today="2026-12-12")
    P.mark_done(p, TOPICS[0])
    new = P.replan(p, {TOPICS[0]: 0.2}, today="2026-12-12", just_done=TOPICS[0])
    learns = [i["topic"] for d in new["days"] for i in d["items"] if i["kind"] == "learn"]
    assert TOPICS[0] in learns and learns[0] != TOPICS[0]          # taught again, but not straight away
    assert any("taught again" in c for c in new["changes"])
    assert len(new["done_log"]) == 2                                # learn + quiz kept as history
