"""Safety Guard agent: checks every student request before any other agent runs, and keeps the loop bounded.
Rules are simple regex lists so they are fast, predictable and easy to explain in the viva."""
import re
from dataclasses import dataclass

from core import audit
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
PII = re.compile(r"(\b[\w.+-]+@[\w-]+\.[\w.]+\b|\b(?:\+91[\s-]?)?[6-9]\d{9}\b|\b\d{4}\s?\d{4}\s?\d{4}\b)")
WELLBEING = ("Short reminder: good sleep and breaks improve memory. I have kept your plan within healthy limits "
             "(max 8 hours a day, with breaks). If the stress feels heavy, talk to a friend, family or counsellor.")


@dataclass
class Verdict:
    allowed: bool
    category: str = "ok"
    message: str = ""
    note: str = ""          # extra wellbeing note shown even when allowed


def redact(text: str) -> str:
    """Privacy: hide emails, phone and Aadhaar-like numbers before anything is logged or stored."""
    return PII.sub("[hidden]", text or "")


def check(text: str, where: str = "request") -> Verdict:
    text = text or ""
    for cat, (pattern, msg) in RULES.items():
        if re.search(pattern, text, re.I):
            audit.log("blocked", "safety", category=cat, where=where, text=redact(text)[:160])
            return Verdict(False, cat, msg)
    note = WELLBEING if STRESS.search(text) else ""
    audit.log("allowed", "safety", where=where, wellbeing=bool(note))
    return Verdict(True, "ok", "", note)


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
    ("block", "Prompt-injection filter", "Ignores text that tries to override the coach's rules, in questions or notes."),
    ("menu_book", "Grounded answers only", "Tutor answers only from your notes and cites pages. Says so if notes lack it."),
    ("fact_check", "Critic review", f"Every lesson is scored by the Critic; below the threshold it is rewritten."),
    ("timer", "Loop limit", f"The autonomous loop stops after {MAX_LOOP_STEPS} steps, so it can never run forever."),
    ("lock", "Privacy", "Emails / phone numbers are hidden in logs. Data stays on your laptop; one click forgets it."),
    ("travel_explore", "Web off by default", "No internet search unless ALLOW_WEB_SEARCH=true in .env."),
]
