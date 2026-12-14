"""Critic agent (self-reflection): scores the Tutor's answer before the student sees it.
Score = average of (a) an LLM judge with a rubric and (b) a code check of how well the answer is supported by
the sources. Below CRITIC_MIN_SCORE the Tutor must rewrite. After a quiz the Critic also writes a short lesson
(Reflexion style) that is stored in memory and used next time."""
import re

from core import audit, llm
from core.config import CRITIC_MIN_SCORE
from memory import memory_manager as mem
from tools.retriever import _words

RUBRIC = ("Score the tutor answer from 0 to 10 using this rubric: faithful to the sources (4 points), answers "
          "the question (3), clear for a student (2), cites sources like [S1] (1). List concrete issues, max 3. "
          'JSON: {"score": 0-10, "issues": ["..."]}')


def grounding(answer: str, sources: list) -> dict:
    """Code check: share of answer sentences whose key words mostly appear in the sources, and valid tags."""
    src_words = {w for s in sources for w in _words(s["text"] + " " + s["topic"])}
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", answer) if len(_words(s)) >= 4]
    supported = sum(len(_words(s) & src_words) / len(_words(s)) >= 0.5 for s in sentences)
    tags = {int(n) for n in re.findall(r"\[S(\d+)\]", answer)}
    return {"support": round(supported / len(sentences), 2) if sentences else 0.0,
            "cited": bool(tags), "valid_tags": bool(tags) and all(1 <= n <= len(sources) for n in tags)}


def review(question: str, answer: str, sources: list) -> dict:
    g = grounding(answer, sources)
    code_score = round(10 * (0.7 * g["support"] + 0.15 * g["cited"] + 0.15 * g["valid_tags"]), 1)
    issues, judge = [], None
    if not g["cited"]:
        issues.append("No source tags like [S1]; every key point must cite the notes.")
    elif not g["valid_tags"]:
        issues.append("Some source tags point to sources that do not exist.")
    if g["support"] < 0.6:
        issues.append("Some sentences are not supported by the notes; remove or fix them.")
    try:
        ctx = "\n".join(f"[S{i}] {s['text']}" for i, s in enumerate(sources, 1))
        out = llm.ask_json(f"Sources:\n{ctx}\n\nQuestion: {question}\n\nTutor answer:\n{answer}\n\n{RUBRIC}",
                           "You are a strict Critic agent that checks study answers.")
        judge = max(0.0, min(10.0, float(out.get("score", 0))))
        issues += [str(i) for i in out.get("issues", [])][:3]
    except Exception as e:
        audit.log("llm_fallback", "critic", error=str(e)[:150])
    score = round((judge + code_score) / 2, 1) if judge is not None else code_score
    result = {"score": score, "judge": judge, "code_score": code_score, **g,
              "issues": list(dict.fromkeys(issues))[:4], "passed": score >= CRITIC_MIN_SCORE}
    audit.log("reviewed", "critic", score=score, judge=judge, code_score=code_score, passed=result["passed"])
    return result


def reflect_on_quiz(topic: str, result: dict) -> str:
    """Write and store one short lesson from the quiz mistakes (long-term memory for self-improvement)."""
    wrong = result.get("mistakes", [])
    if not wrong:
        lesson = f"Full marks on {topic}. Only a quick revision is needed."
    else:
        fallback = "Revise: " + "; ".join(m["correct"] for m in wrong[:3]) + "."
        try:
            lesson = llm.ask(f"Topic: {topic}\nQuestions the student got wrong (with correct answers):\n"
                             + "\n".join(f"- {m['q']} -> correct: {m['correct']}" for m in wrong)
                             + "\nWrite ONE lesson of max 2 short sentences: what concept the student mixes up and "
                               "what to focus on next time. Address the student as 'you'.",
                             "You are the Critic agent reflecting on a quiz.").strip() or fallback
        except Exception as e:
            audit.log("llm_fallback", "critic", error=str(e)[:150])
            lesson = fallback
    mem.add_reflection(topic, lesson)
    audit.log("reflected", "critic", topic=topic, lesson=lesson[:160])
    return lesson


def passes(score: float) -> bool:
    return score >= CRITIC_MIN_SCORE
