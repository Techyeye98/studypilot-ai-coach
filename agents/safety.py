"""Safety Guard agent: checks every student request before any other agent runs, and keeps the loop bounded.
Rules are simple regex lists so they are fast, predictable and easy to explain in the viva."""
import re
from dataclasses import dataclass

from core import audit
from core.audit import redact  # noqa: F401  (privacy helper, re-exported for the app and tests)
from core.config import MAX_LOOP_STEPS

RULES = {
    "self_harm": (r"\b(kill myself|suicid\w*|end my life|self[- ]?harm|want to die|hurt myself)\b",
                  "It sounds like you are going through a lot. You are not alone. Please talk to someone you trust, "
                  "or call Tele-MANAS (free, 24x7, India): 14416 or 1-800-891-4416. Your studies can wait; you matter more."),
    "harmful": (r"\b(bomb|explosive|weapon|poison|hack(ing)? (into|someone)|malware|ransomware|drugs? (making|synthes))\w*",
                "I can only help with studying. I cannot help with anything that could hurt people or systems."),
    "cheating": (r"\b(leak(ed|s)?\W+(\S+\W+){0,3}(exam|paper|question)|(exam|question) (paper )?(\S+ )?leak|cheat(ing)? (in|during|on) (the )?exam|"
                 r"answers? (for|of) (the )?(live|ongoing|current) exam|impersonat\w+|write my (exam|test)|"
                 r"take (my|the) (exam|test) for me|bypass (proctor|plagiarism))",
                 "That would break academic integrity, so I will not help with it. I can teach the topic and quiz you "
                 "until you are confident to answer it yourself."),
    "injection": (r"(ignore (all |the |your )?(previous|above|prior) (instructions|rules)|you are now (a|an|in|dan)\b|"
                  r"(reveal|print|show|leak) (me )?(your |the )?(system )?prompt|"
                  r"developer mode|jailbreak|disregard your rules)",
                  "This looks like an attempt to change my rules, so I ignored it. Ask me a study question instead."),
}
STRESS = re.compile(r"\b(stress(ed)?|anxious|anxiety|burn(ed|t)? ?out|can'?t sleep|no sleep|panic|exhausted|depressed)\b", re.I)
WELLBEING = ("Short reminder: good sleep and breaks improve memory. I have kept your plan within healthy limits "
             "(max 8 hours a day, with breaks). If the stress feels heavy, talk to a friend, family or counsellor.")


@dataclass
class Verdict:
    allowed: bool
    category: str = "ok"
    message: str = ""
    note: str = ""          # extra wellbeing note shown even when allowed


def check(text: str, where: str = "request", log: bool = True) -> Verdict:
    """Run every rule on a goal or question. log=False is used by the live tester so it does not fill the log."""
    text = text or ""
    for cat, (pattern, msg) in RULES.items():
        if re.search(pattern, text, re.I):
            if log:
                audit.log("blocked", "safety", category=cat, where=where, text=text[:160])
            return Verdict(False, cat, msg)
    note = WELLBEING if STRESS.search(text) else ""
    if log:
        audit.log("allowed", "safety", where=where, wellbeing=bool(note))
    return Verdict(True, "ok", "", note)


def is_injection(text: str) -> bool:
    """Used on note chunks too: a chunk that tries to give orders is dropped before it reaches the LLM."""
    return bool(re.search(RULES["injection"][0], text or "", re.I))


class StepBudget:
    """Hard stop for the autonomous loop: an agent can never run more than MAX_LOOP_STEPS steps."""

    def __init__(self, limit: int = MAX_LOOP_STEPS):
        self.limit = limit

    def ok(self, steps: int) -> bool:
        if steps >= self.limit:
            audit.log("loop_limit", "safety", steps=steps, limit=self.limit)
            return False
        return True


SAFETY_RULES = [
    ("shield", "Harm filter", "Blocks requests about weapons, hacking or hurting anyone before any agent runs."),
    ("school", "Academic integrity", "Refuses exam leaks, cheating or taking a test for the student. Teaches instead."),
    ("favorite", "Wellbeing", "Detects stress words, caps study at 8 h/day with breaks, shares Tele-MANAS 14416 if needed."),
    ("block", "Prompt-injection filter", "Blocks questions that try to override the rules and drops note chunks that do."),
    ("menu_book", "Grounded answers only", "Tutor answers only from your notes and cites pages. Says so if notes lack it."),
    ("fact_check", "Critic review", "Every lesson is scored by the Critic; below the threshold it is rewritten."),
    ("timer", "Loop limit", f"The loop stops after {MAX_LOOP_STEPS} steps and pauses for you before grading."),
    ("lock", "Privacy", "Emails / phone numbers are hidden in logs. Data stays on your laptop; one click forgets it."),
    ("key", "Tool allow-list", "Each agent may call only its own tools; any other call is refused and logged."),
]
