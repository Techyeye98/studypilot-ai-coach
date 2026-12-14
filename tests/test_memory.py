from memory.memory_manager import (add_reflection, forget_all, latest_plan, mastery, reflections, save_attempt,
                                   save_plan, weak_topics)


def test_weak_topics(tmp_path):
    db = tmp_path / "t.db"
    save_attempt("ReAct", 2, 5, path=db)
    save_attempt("RAG", 5, 5, path=db)
    assert weak_topics(path=db) == [("ReAct", 0.4)]


def test_mastery_weights_recent_attempts(tmp_path):
    db = tmp_path / "t.db"
    for s in (1, 3, 5):
        save_attempt("Memory", s, 5, path=db)
    assert mastery(path=db)["Memory"] == round((0.2 * 1 + 0.6 * 2 + 1.0 * 3) / 6, 2)


def test_reflections_plans_and_forget(tmp_path):
    db = tmp_path / "t.db"
    add_reflection("RAG", "Mixes up chunk size and top k", path=db)
    save_plan({"goal": "g"}, path=db)
    assert reflections("RAG", path=db)[0]["lesson"].startswith("Mixes")
    assert latest_plan(path=db) == {"goal": "g"}
    forget_all(path=db)
    assert reflections(path=db) == [] and latest_plan(path=db) is None
