"""Quiz Master agent: makes multiple-choice questions from the notes of one topic and grades the answers.
Questions are validated by code; if the LLM fails, simple fill-in-the-blank MCQs are built from the notes."""
import random
import re

from core import audit, llm
from core.tools import use
from tools.retriever import STOP, get_index

PROMPT = ("Make {n} multiple-choice questions to test understanding of the topic '{topic}' using ONLY these notes."
          "\nNotes:\n{text}\n{extra}\nRules: 4 options each, exactly one correct, options short, no 'all of the "
          "above'. The correct answer must be stated directly in the notes; do not ask 'highest/best/most' "
          "questions unless the notes say it in those words. JSON: "
          '{{"questions": [{{"q": "...", "options": ["...", "...", "...", "..."], "answer": 0, '
          '"why": "one line explanation"}}]}}  (answer = index 0-3 of the correct option)')


def _valid(q) -> bool:
    try:
        opts = [str(o).strip() for o in q["options"]]
        return (len(opts) == 4 and len({o.lower() for o in opts}) == 4 and all(opts)
                and not any(re.search(r"\b(all|none|both) of the above\b", o, re.I) for o in opts)
                and 0 <= int(q["answer"]) <= 3 and len(str(q["q"])) > 8)
    except (KeyError, TypeError, ValueError):
        return False


def _shuffle(q, rng):
    """LLMs like to put the right answer first; shuffle so the position tells nothing."""
    opts = [str(o).strip() for o in q["options"]]
    right = opts[int(q["answer"])]
    rng.shuffle(opts)
    return {"q": str(q["q"]).strip(), "options": opts, "answer": opts.index(right), "why": str(q.get("why", "")).strip()}


def _terms(text):
    return [w for w in re.findall(r"\b[A-Za-z][A-Za-z\-]{5,}\b", text) if w.lower() not in STOP]


def fallback_questions(topic: str, n: int, rng) -> list:
    """Fill-in-the-blank MCQs straight from the notes (works offline)."""
    idx = get_index()
    text = idx.topic_text(topic)
    others = list({t.lower() for t in _terms(" ".join(c["text"] for c in idx.chunks if c["topic"] != topic))})
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text):
        terms = sorted(set(_terms(s)), key=len, reverse=True)
        if len(s) < 50 or not terms or len(others) < 3:
            continue
        key = terms[0]
        wrong = rng.sample([o for o in others if o != key.lower()], 3)
        q = {"q": "Fill the blank: " + re.sub(rf"\b{re.escape(key)}\b", "_____", s, count=1),
             "options": [key.lower()] + wrong, "answer": 0, "why": s}
        out.append(_shuffle(q, rng))
        if len(out) == n:
            break
    return out


def make_quiz(topic: str, n: int = 5, seed: int = None) -> dict:
    rng = random.Random(seed)
    text = use("topic_notes", "quiz", topic=topic)
    lessons = use("past_lessons", "quiz", topic=topic)[:2]
    extra = ("Focus more on these weak points from memory: " + " | ".join(lessons)) if lessons else ""
    questions, source = [], "llm"
    try:
        out = llm.ask_json(PROMPT.format(n=n, topic=topic, text=text, extra=extra),
                           "You are the Quiz Master agent. You write fair exam-style MCQs.")
        questions = [_shuffle(q, rng) for q in out.get("questions", []) if _valid(q)][:n]
    except Exception as e:
        audit.log("llm_fallback", "quiz", error=str(e)[:150])
    if len(questions) < n:
        source = "llm" if questions else "notes"
        questions += fallback_questions(topic, n - len(questions), rng)
    audit.log("quiz_made", "quiz", topic=topic, questions=len(questions), source=source)
    return {"topic": topic, "questions": questions, "source": source}


def grade(quiz: dict, answers: list, save: bool = True) -> dict:
    qs = quiz["questions"]
    mistakes = []
    for q, a in zip(qs, answers):
        if a != q["answer"]:
            mistakes.append({"q": q["q"], "chosen": q["options"][a] if a is not None else "(no answer)",
                             "correct": q["options"][q["answer"]], "why": q["why"]})
    score = len(qs) - len(mistakes)
    if save:
        use("save_attempt", "quiz", topic=quiz["topic"], score=score, total=len(qs), mistakes=mistakes)
    audit.log("graded", "quiz", topic=quiz["topic"], score=score, total=len(qs))
    return {"topic": quiz["topic"], "score": score, "total": len(qs), "mistakes": mistakes}
