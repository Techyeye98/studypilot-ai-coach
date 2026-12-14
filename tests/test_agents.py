from agents import critic, quiz, tutor
from core import llm
from memory import memory_manager as mem


def test_tutor_refuses_outside_notes():
    r = tutor.explain("Who won the cricket world cup?")
    assert not r["grounded"] and r["answer"] == tutor.NOT_IN_NOTES


def test_tutor_answer_is_grounded_and_passes_critic():
    r = tutor.explain("Explain the ReAct pattern", "The ReAct Pattern")
    assert r["grounded"] and r["sources"]
    c = critic.review("Explain ReAct", r["answer"], r["sources"])
    assert c["passed"] and c["cited"] and c["support"] >= 0.6


def test_critic_rejects_invented_answer():
    llm.set_fake(lambda p, s: '{"score": 3, "issues": ["Not in sources"]}')
    sources = tutor.explain("Explain the ReAct pattern")["sources"]
    c = critic.review("Explain ReAct", "Bananas grow quickly in tropical farms during monsoon season.", sources)
    assert not c["passed"] and c["issues"]


def test_offline_fallbacks():
    def down(p, s):
        raise ConnectionError("ollama down")
    llm.set_fake(down)
    assert tutor.explain("What is episodic memory?")["mode"] == "offline"
    q = quiz.make_quiz("The ReAct Pattern", 4, seed=1)
    assert q["source"] == "notes" and len(q["questions"]) == 4
    assert all(len(set(x["options"])) == 4 for x in q["questions"])


def test_quiz_validates_grades_and_remembers():
    q = quiz.make_quiz("Agent Memory", 5, seed=2)
    assert q["source"] == "llm" and len(q["questions"]) == 5
    answers = [x["answer"] for x in q["questions"]]
    answers[0] = (answers[0] + 1) % 4
    r = quiz.grade(q, answers)
    assert (r["score"], r["total"], len(r["mistakes"])) == (4, 5, 1)
    assert mem.mastery()["Agent Memory"] == 0.8
    assert not quiz._valid({"q": "Too few options?", "options": ["a", "b"], "answer": 0})


def test_reflection_is_saved():
    critic.reflect_on_quiz("RAG", {"mistakes": [{"q": "What is top k?", "correct": "chunks retrieved"}]})
    assert mem.reflections("RAG")
