"""AI-603 presentation in the same style as the Sem 5 Career Compass deck (cream, teal, gold, Georgia + Calibri)."""
import json
import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path("/tmp/rep603")
SHOTS = HERE / "shots"
MEDIA = Path("/tmp/ppt5/x/ppt/media")
OUT = HERE / "AI603_StudyPilot_Presentation.pptx"
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["Namya Mehta", "3143"], ["Fravash Gulestan", "3120"]]'))
GUIDE = os.environ.get("GUIDE_PPT", "Dr. Nitesh Patel")

TEAL, GOLD, INK, MUTED = RGBColor(0x0D, 0x6E, 0x64), RGBColor(0xC9, 0x8F, 0x2C), RGBColor(0x2B, 0x26, 0x20), RGBColor(0x6B, 0x65, 0x5C)
CREAM, CARD, RULE, WHITE = RGBColor(0xF6, 0xF1, 0xE6), RGBColor(0xFF, 0xFD, 0xF7), RGBColor(0xD8, 0xCF, 0xBB), RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xA8, 0x3A, 0x2E)
KICKER = "STUDYPILOT · AUTONOMOUS STUDY COACH"
FOOT = "SASCMA English Medium College, Surat  ·  AI-603 Autonomous & AGI"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    r = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        r.fill.background()
    else:
        r.fill.solid(); r.fill.fore_color.rgb = fill
    if line is None:
        r.line.fill.background()
    else:
        r.line.color.rgb = line; r.line.width = Pt(1)
    r.shadow.inherit = False
    return r


def text(s, x, y, w, h, t, size=18, bold=False, color=INK, font="Calibri", align=PP_ALIGN.LEFT, italic=False,
         anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    lines = t if isinstance(t, list) else [t]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = font; r.font.color.rgb = color
    return tb


def bg(s):
    f = s.background.fill; f.solid(); f.fore_color.rgb = CREAM


n_slide = [0]


def slide(title):
    s = prs.slides.add_slide(BLANK); bg(s)
    n_slide[0] += 1; n = n_slide[0]
    rect(s, 0, 0, 0.22, 7.5, TEAL)
    text(s, 0.62, 0.28, 11.3, 0.35, KICKER, 12, True, TEAL)
    text(s, 0.62, 0.58, 11.3, 0.95, title, 32, True, INK, "Georgia")
    rect(s, 0.64, 1.56, 1.7, 0.06, GOLD)
    b = rect(s, 12.35, 0.32, 0.58, 0.58, GOLD)
    tf = b.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = str(n); r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = "Calibri"
    rect(s, 0.62, 7.02, 11.5, 0.03, RULE)
    text(s, 0.62, 7.08, 9.0, 0.35, FOOT, 10, False, MUTED)
    text(s, 11.9, 7.08, 0.8, 0.35, str(n), 10, False, MUTED, align=PP_ALIGN.RIGHT)
    return s


def bullets(s, items, x=0.85, y=2.0, w=11.6, h=4.8, size=19):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r = p.add_run(); r.text = "◆  "; r.font.size = Pt(size - 6); r.font.color.rgb = GOLD
        r = p.add_run(); r.text = lead; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = TEAL; r.font.name = "Calibri"
        r = p.add_run(); r.text = rest; r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = "Calibri"


def card(s, x, y, w, h, big, title, body, big_size=40, title_size=17, body_size=13):
    rect(s, x, y, w, h, CARD, RULE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    if big:
        text(s, x, y + 0.15, w, 0.8, big, big_size, True, TEAL, "Georgia", PP_ALIGN.CENTER)
    ty = y + (1.0 if big else 0.2)
    text(s, x + 0.1, ty, w - 0.2, 0.45, title, title_size, True, TEAL, "Georgia", PP_ALIGN.CENTER)
    text(s, x + 0.12, ty + 0.5, w - 0.24, h - (ty - y) - 0.55, body, body_size, False, INK, align=PP_ALIGN.CENTER)


def shot(key):
    p = SHOTS / f"{key}.png"
    return p if p.exists() else SHOTS / f"{key}.jpg"


def picture(s, file, x, y, w=None, h=None, caption=None):
    f = Path(file)
    if not f.exists():
        rect(s, x, y, w or 8, h or 4, CARD, RULE)
        text(s, x, y + (h or 4) / 2 - 0.3, w or 8, 0.6, f"[screenshot: {f.stem}]", 16, False, MUTED, align=PP_ALIGN.CENTER)
        pic_h = h or 4
    else:
        kw = {}
        if w: kw["width"] = Inches(w)
        if h: kw["height"] = Inches(h)
        pic = s.shapes.add_picture(str(f), Inches(x), Inches(y), **kw)
        pic.line.color.rgb = RULE; pic.line.width = Pt(0.75)
        pic_h = pic.height / 914400
        if w is None:
            x = x  # keep
    if caption:
        text(s, 0.62, y + pic_h + 0.08, 12.1, 0.4, caption, 13, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)


def fit(file, max_w, max_h):
    """Return (w, h) inches that keep the image ratio inside the box."""
    from PIL import Image
    f = Path(file)
    if not f.exists():
        return max_w, max_h
    iw, ih = Image.open(f).size
    r = min(max_w / iw, max_h / ih)
    return iw * r, ih * r


def shot_slide(title, key, caption, extra=None):
    s = slide(title)
    f = shot(key)
    w, h = fit(f, 11.6 if not extra else 7.6, 4.85)
    x = (13.333 - w) / 2 if not extra else 0.75
    picture(s, f, x, 1.85, w, h, caption if not extra else None)
    if extra:
        bullets(s, extra, 8.65, 1.95, 4.2, 4.9, 15)
        text(s, 0.75, 1.85 + h + 0.08, w, 0.4, caption, 12, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)
    return s

LIVE = json.loads((HERE / "live.json").read_text()) if (HERE / "live.json").exists() else {}

# 1 title
s = prs.slides.add_slide(BLANK); bg(s); n_slide[0] += 1
rect(s, 0, 0, 13.333, 0.07, GOLD)
text(s, 0.55, 0.18, 4.0, 0.35, "TYBCA [AI] - SEM 6", 14, False, MUTED)
if (MEDIA / "image1.png").exists():
    s.shapes.add_picture(str(MEDIA / "image1.png"), Inches(2.57), Inches(0.55), Inches(8.2), Inches(1.94))
text(s, 0.55, 2.5, 12.23, 0.45, "A PROJECT REPORT ON", 20, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.55, 2.95, 12.23, 0.8, "StudyPilot", 44, True, TEAL, "Georgia", PP_ALIGN.CENTER)
text(s, 0.55, 3.72, 12.23, 0.5, "(Autonomous Multi-Agent Study Coach  ·  AI-603 Autonomous & AGI)", 16, False, INK, "Georgia",
     PP_ALIGN.CENTER, True)
if (MEDIA / "image2.png").exists():
    s.shapes.add_picture(str(MEDIA / "image2.png"), Inches(6.09), Inches(4.4), Inches(1.15), Inches(1.14))
text(s, 1.1, 5.7, 5.0, 1.05, ["GUIDED BY", GUIDE], 13, True, TEAL)
text(s, 7.2, 5.7, 5.0, 1.05, ["SUBMITTED BY"] + [f"{n} – {r}" for n, r in MEMBERS], 13, True, TEAL, align=PP_ALIGN.RIGHT)
text(s, 0.55, 6.66, 12.23, 0.32, "YEAR 2026-27", 14, True, INK, align=PP_ALIGN.CENTER)
rect(s, 0, 7.02, 13.333, 0.48, TEAL)
text(s, 0.55, 7.06, 12.23, 0.4, "SASCMA English Medium College, Surat", 11, False, WHITE, align=PP_ALIGN.CENTER)

TOPICS = ["What is StudyPilot?", "The problem we are solving", "Our objectives", "The autonomous loop",
          "Meet the six agents", "System architecture", "LangGraph loop in detail", "Planner and Study Plan",
          "Lesson + Critic (self-reflection)", "Quiz, reflection and re-planning", "Memory and progress",
          "Safety and ethics", "Testing and results", "Conclusion and future scope", "Thank you"]
s = slide("Contents")
for i, t in enumerate(TOPICS):
    col, row = divmod(i, 8)
    x, y = 0.75 + col * 6.1, 2.0 + row * 0.6
    b = rect(s, x, y, 0.42, 0.42, GOLD)
    tf = b.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = str(i + 3); r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = WHITE
    text(s, x + 0.6, y + 0.02, 5.2, 0.4, t, 15, False, INK)

s = slide("What is StudyPilot?")
bullets(s, [("An autonomous study coach. ", "You give one goal and an exam date; the agents do the rest."),
            ("Six agents, one team. ", "Planner, Tutor, Critic, Quiz Master, Memory and Safety Guard."),
            ("Goal → Plan → Execute → Reflect. ", "A LangGraph loop that teaches, tests, reflects and re-plans by itself."),
            ("Honest teaching. ", "Every lesson comes only from your notes, with page citations."),
            ("Runs on a laptop. ", "Qwen 2.5 7B through Ollama; free and private. Groq / Gemini optional.")])

s = slide("The problem we are solving")
for i, (big, t, b) in enumerate([("01", "No plan", "Students study in book order and run out of time."),
                                  ("02", "No feedback", "Weak topics stay hidden until the exam."),
                                  ("03", "No memory", "Chatbots forget you after every chat."),
                                  ("04", "No trust", "Chatbots invent facts, help cheating, ignore stress.")]):
    card(s, 0.75 + i * 3.0, 2.1, 2.8, 3.6, big, t, b, 44, 19, 15)

s = slide("Our objectives")
bullets(s, [("Autonomy: ", "a full study session runs with one click; the student only answers the quiz."),
            ("Multi-agent collaboration: ", "six agents with one job each, sharing one LangGraph state."),
            ("Memory + tool use: ", "episodic memory of attempts and lessons; tools for notes, dates and mastery."),
            ("Self-reflection: ", "Critic scores every lesson and forces rewrites; Reflexion lessons after quizzes."),
            ("Safety & ethics: ", "harm, cheating and injection filters, wellbeing limits, step budget, audit log.")], size=18)

s = slide("The autonomous loop")
for i, (n, t, b) in enumerate([("1", "Goal", "Safety Guard checks the goal is safe and about studying."),
                               ("2", "Plan", "Planner makes a day-wise plan and picks the next topic."),
                               ("3", "Execute", "Tutor teaches from notes; Quiz Master tests the student."),
                               ("4", "Reflect", "Critic scores, writes a lesson; Planner re-plans.")]):
    card(s, 0.75 + i * 3.0, 2.0, 2.8, 3.2, n, t, b, 44, 20, 15)
text(s, 0.75, 5.5, 11.8, 1.0, "Bounded autonomy: max 14 steps, max 2 rewrites, and a pause for the student before grading "
     "(human-in-the-loop).", 17, False, TEAL, "Georgia", PP_ALIGN.CENTER, True)

s = slide("Meet the six agents")
agents = [("Planner", "Goal → day-wise plan, weak topics first, spaced revision, re-plans after quizzes."),
          ("Tutor", "Teaches only from your notes (RAG) with [S1] page citations; refuses if notes lack it."),
          ("Critic", "LLM judge + grounding check; below 7/10 the Tutor rewrites. Writes lessons after quizzes."),
          ("Quiz Master", "Five MCQs from the notes, validated and shuffled; grades and saves to memory."),
          ("Memory", "SQLite: attempts, lessons, plan versions. Notes index: TF-IDF or Chroma."),
          ("Safety Guard", "Blocks harm, cheating, injection; wellbeing note; step budget; hides PII.")]
for i, (t, b) in enumerate(agents):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, 1.95 + row * 2.5, 3.8, 2.3, None, t, b, title_size=20, body_size=14)

s = slide("System architecture")
w, h = fit(HERE / "fig_architecture.png", 11.6, 5.0)
picture(s, HERE / "fig_architecture.png", (13.333 - w) / 2, 1.8, w, h)

s = slide("LangGraph loop in detail")
w, h = fit(HERE / "fig_loop.png", 11.8, 4.6)
picture(s, HERE / "fig_loop.png", (13.333 - w) / 2, 1.85, w, h)

shot_slide("Planner and Study Plan", "plan", "Goal → day-wise timetable with learn, quiz, revise and mock sessions",
           [("Code builds the timetable, ", "so it is always valid."), ("Weak topics first; ", "revision 2 days later."),
            ("Max 8 h/day ", "for wellbeing."), ("Re-plans itself ", "after every quiz.")])
shot_slide("Lesson + Critic (self-reflection)", "autopilot_lesson", "Live trace: the Critic sent the lesson back, the Tutor rewrote it",
           [("Grounded: ", "only your notes, cited [S1]."), ("Critic score = ", "LLM judge + code grounding check."),
            ("Below 7/10 → ", "rewrite, max 2 times.")])
shot_slide("Quiz, reflection and re-planning", "autopilot_result", "The loop pauses for answers, then reflects and re-plans",
           [("Human-in-the-loop: ", "graph pauses before grading."), ("Reflexion: ", "Critic stores one lesson about your mistake."),
            ("Adaptive: ", "weak topic scheduled again.")])
shot_slide("Memory and progress", "progress", "Mastery per topic, score trend and lessons the coach learned",
           [("Mastery = ", "weighted last 3 attempts (1, 2, 3)."), ("Lessons ", "fed back into Tutor and Quiz."),
            ("Privacy: ", "data stays local, forget-all button.")])

s = slide("Safety and ethics")
rules = [("Harm filter", "Weapons, hacking blocked before any agent runs."),
         ("Academic integrity", "Exam leaks and cheating refused; coach teaches instead."),
         ("Prompt injection", "Override attempts ignored; notes treated as data."),
         ("Wellbeing", "Stress note, 8 h/day cap, Tele-MANAS 14416 for self-harm."),
         ("Bounded autonomy", "14-step budget, 2 rewrites, pause for the student."),
         ("Transparency", "Every step and tool call in the audit log; PII hidden.")]
for i, (t, b) in enumerate(rules):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, 1.95 + row * 2.5, 3.8, 2.3, None, t, b, title_size=19, body_size=14)

s = slide("Testing and results")
stats = [("22 / 22", "automated tests passed", "agents, loop, memory, safety, fallbacks (fake LLM)"),
         (LIVE.get("manual_stat", "-"), "live tests passed", "on the laptop with Qwen 2.5 7B"),
         (LIVE.get("critic_stat", "-"), "Critic", LIVE.get("critic_sub", "")),
         (LIVE.get("safety_stat", "-"), "unsafe requests blocked", "harm, cheating, injection")]
for i, (big, t, b) in enumerate(stats):
    card(s, 0.75 + i * 3.0, 2.0, 2.8, 2.9, big, t, b, 34, 16, 13)
text(s, 0.75, 5.2, 11.8, 1.5, LIVE.get("finding", ""), 15, False, INK, "Georgia", PP_ALIGN.CENTER, True)

s = slide("Conclusion and future scope")
text(s, 0.75, 1.95, 5.8, 0.5, "Conclusion", 20, True, TEAL, "Georgia")
bullets(s, [("", "A real autonomous loop: plan, teach, check, test, remember, re-plan."),
            ("", "Self-reflection and memory make it improve with the student."),
            ("", "Safety, step limits and logs keep autonomy bounded."),
            ("", "Runs free and private on a student laptop.")], 0.75, 2.55, 5.8, 4.2, 16)
text(s, 6.95, 1.95, 5.6, 0.5, "What comes next", 20, True, TEAL, "Georgia")
bullets(s, [("", "Grade written (descriptive) answers."), ("", "Hybrid search: TF-IDF + embeddings."),
            ("", "Calendar sync and daily reminders."), ("", "Voice revision mode.")], 6.95, 2.55, 5.8, 4.2, 16)

s = prs.slides.add_slide(BLANK); bg(s); n_slide[0] += 1
text(s, 0.5, 2.4, 12.33, 1.2, "Thank You", 60, True, INK, "Georgia", PP_ALIGN.CENTER)
text(s, 0.5, 3.6, 12.33, 0.5, "StudyPilot — Autonomous Multi-Agent Study Coach", 16, False, TEAL, "Georgia", PP_ALIGN.CENTER, True)
text(s, 0.5, 4.5, 12.33, 0.5, "        ".join(f"{n} - {r}" for n, r in MEMBERS), 16, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.5, 5.0, 12.33, 0.4, f"Guided by: {GUIDE}", 14, False, MUTED, "Georgia", PP_ALIGN.CENTER, True)
text(s, 0.5, 5.45, 12.33, 0.4, "SASCMA English Medium College, Surat  ·  TYBCA [AI] - SEM 6  ·  2026-27", 11, False, MUTED,
     align=PP_ALIGN.CENTER)
prs.save(OUT)
print("saved", OUT, n_slide[0], "slides")
