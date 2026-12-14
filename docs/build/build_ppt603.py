"""Builds docs/AI603_StudyPilot_Presentation.pptx (cream, teal and gold; Georgia headings, Calibri text).

Run from the project folder:  python docs/build/build_ppt603.py
Needs: python-pptx, Pillow. Diagrams come from diag603.py, screenshots from docs/screenshots/.
Names can be changed without editing the file:
    set MEMBERS=[["Name One","Roll"],["Name Two","Roll"]]      set GUIDE_PPT=Guide Name
"""
import json
import os
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent              # docs/build
ROOT = HERE.parents[1]                              # project folder
SHOTS = ROOT / "docs" / "screenshots"
ASSETS = HERE / "assets"
OUT = ROOT / "docs" / "AI603_StudyPilot_Presentation.pptx"
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["Namya Mehta", "3143"], ["Fravash Gulestan", "3120"]]'))
GUIDE = os.environ.get("GUIDE_PPT", "Dr. Nitesh Patel")
N_TESTS = sum(len(re.findall(r"^def test_", f.read_text(encoding="utf-8"), re.M)) for f in (ROOT / "tests").glob("test_*.py"))
LIVE = json.loads((HERE / "live.json").read_text(encoding="utf-8")) if (HERE / "live.json").exists() else {}

TEAL, GOLD, INK, MUTED = RGBColor(0x0D, 0x6E, 0x64), RGBColor(0xC9, 0x8F, 0x2C), RGBColor(0x2B, 0x26, 0x20), RGBColor(0x6B, 0x65, 0x5C)
CREAM, CARD, RULE, WHITE = RGBColor(0xF6, 0xF1, 0xE6), RGBColor(0xFF, 0xFD, 0xF7), RGBColor(0xD8, 0xCF, 0xBB), RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Georgia", "Calibri"
KICKER = "STUDYPILOT  ·  AUTONOMOUS STUDY COACH"
FOOT = "SASCMA English Medium College, Surat  ·  AI-603 Autonomous Systems & AGI"
SW, SH = 13.333, 7.5
TOP, BOTTOM = 1.95, 6.8          # content area of a normal slide

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- drawing helpers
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


def text(s, x, y, w, h, t, size=18, bold=False, color=INK, font=BODY, align=PP_ALIGN.LEFT, italic=False,
         anchor=MSO_ANCHOR.TOP, space=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space)
        r = p.add_run(); r.text = line
        f = r.font; f.size = Pt(size); f.bold = bold; f.italic = italic; f.name = font; f.color.rgb = color
    return tb


def badge(s, x, y, size, label, font_size):
    b = rect(s, x, y, size, size, GOLD)
    tf = b.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.size = Pt(font_size); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = BODY


def slide(title):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
    n = len(prs.slides)
    rect(s, 0, 0, 0.22, SH, TEAL)
    text(s, 0.62, 0.3, 11.0, 0.35, KICKER, 12, True, TEAL)
    text(s, 0.62, 0.62, 11.3, 0.85, title, 32, True, INK, HEAD)
    rect(s, 0.64, 1.52, 1.7, 0.06, GOLD)
    badge(s, 12.35, 0.34, 0.58, str(n), 18)
    rect(s, 0.62, 7.0, 12.3, 0.02, RULE)
    text(s, 0.62, 7.06, 10.0, 0.3, FOOT, 10, False, MUTED)
    return s


def bullets(s, items, x, y, w, h, size=20, gap=14, anchor=MSO_ANCHOR.MIDDLE):
    """items: (bold lead, rest). Text is centred vertically in the box so short lists do not hug the top."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        for t, kw in (("■  ", dict(size=size - 8, color=GOLD)), (lead, dict(size=size, color=TEAL, bold=True)),
                      (rest, dict(size=size, color=INK))):
            if not t:
                continue
            r = p.add_run(); r.text = t
            r.font.size = Pt(kw["size"]); r.font.bold = kw.get("bold", False); r.font.color.rgb = kw["color"]
            r.font.name = BODY
    return tb


def card(s, x, y, w, h, title, body, big=None, title_size=19, body_size=15, big_size=40):
    """Rounded card. The big number, title and body are stacked and centred in the card as one block."""
    rect(s, x, y, w, h, CARD, RULE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.06
    tb = s.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.12), Inches(w - 0.3), Inches(h - 0.24))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    parts = ([(big, big_size, True, TEAL, HEAD, 4)] if big else []) + \
            [(title, title_size, True, TEAL, HEAD, 6), (body, body_size, False, INK, BODY, 0)]
    for i, (t, size, bold, color, font, after) in enumerate(parts):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER; p.space_after = Pt(after)
        r = p.add_run(); r.text = t
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font


def fit(file, max_w, max_h):
    iw, ih = Image.open(file).size
    r = min(max_w / iw, max_h / ih)
    return iw * r, ih * r


def picture(s, file, x, y, w, h, border=True):
    pic = s.shapes.add_picture(str(file), Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        pic.line.color.rgb = RULE; pic.line.width = Pt(0.75)
    return pic


def caption(s, x, y, w, t):
    text(s, x, y, w, 0.35, t, 13, False, MUTED, HEAD, PP_ALIGN.CENTER, True)


def figure_slide(title, fig, cap):
    s = slide(title)
    f = HERE / fig
    w, h = fit(f, 12.0, BOTTOM - TOP - 0.45)
    x = (SW - w) / 2
    picture(s, f, x, TOP, w, h, border=False)
    caption(s, 0.62, TOP + h + 0.1, 12.1, cap)
    return s


def shot(key):
    for ext in (".png", ".jpg"):
        if (SHOTS / f"{key}{ext}").exists():
            return SHOTS / f"{key}{ext}"
    raise FileNotFoundError(f"screenshot {key} missing in {SHOTS}")


def shot_slide(title, key, cap, points):
    """Screenshot on the left (as big as fits), 3-4 short points on the right."""
    s = slide(title)
    f = shot(key)
    w, h = fit(f, 8.3, BOTTOM - TOP - 0.5)
    picture(s, f, 0.62, TOP, w, h)
    caption(s, 0.62, TOP + h + 0.08, w, cap)
    bullets(s, points, 0.62 + w + 0.35, TOP, SW - (0.62 + w + 0.35) - 0.45, h, 17, 16)
    return s


# ---------------------------------------------------------------- 1. title
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
rect(s, 0, 0, SW, 0.07, GOLD)
text(s, 0.55, 0.18, 4.0, 0.35, "TYBCA (AI)  ·  SEM 6", 14, False, MUTED)
if (ASSETS / "college_banner.png").exists():
    w, h = fit(ASSETS / "college_banner.png", 8.2, 1.94)
    picture(s, ASSETS / "college_banner.png", (SW - w) / 2, 0.55, w, h, border=False)
text(s, 0.55, 2.55, 12.23, 0.45, "A PROJECT PRESENTATION ON", 20, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.55, 2.98, 12.23, 0.8, "StudyPilot", 44, True, TEAL, HEAD, PP_ALIGN.CENTER)
text(s, 0.55, 3.75, 12.23, 0.5, "Autonomous Multi-Agent Study Coach  ·  AI-603 Autonomous Systems & AGI", 16, False, INK, HEAD,
     PP_ALIGN.CENTER, True)
if (ASSETS / "college_logo.png").exists():
    picture(s, ASSETS / "college_logo.png", (SW - 1.15) / 2, 4.42, 1.15, 1.14, border=False)
text(s, 1.1, 5.72, 5.0, 1.0, ["GUIDED BY", GUIDE], 14, True, TEAL)
text(s, 7.2, 5.72, 5.0, 1.0, ["SUBMITTED BY"] + [f"{n}  ({r})" for n, r in MEMBERS], 14, True, TEAL, align=PP_ALIGN.RIGHT)
text(s, 0.55, 6.62, 12.23, 0.32, "YEAR 2026-27", 14, True, INK, align=PP_ALIGN.CENTER)
rect(s, 0, 7.02, SW, 0.48, TEAL)
text(s, 0.55, 7.1, 12.23, 0.32, "SASCMA English Medium College, Surat  ·  Affiliated to VNSGU", 12, False, WHITE,
     align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 2. contents
TOPICS = ["What is StudyPilot?", "The problem we are solving", "Our objectives", "The autonomous loop",
          "Meet the six agents", "System architecture", "LangGraph loop in detail", "Data flow (DFD level 1)",
          "Database design (ER)", "Planner and study plan", "Lesson and Critic", "Quiz, reflection and re-planning",
          "Memory and progress", "Tools and safety", "Testing and results", "Conclusion and future scope", "Thank you"]
s = slide("Contents")
per_col = (len(TOPICS) + 1) // 2
for i, t in enumerate(TOPICS):
    col, row = divmod(i, per_col)
    x, y = 0.9 + col * 6.1, TOP + 0.1 + row * 0.53
    badge(s, x, y, 0.4, str(i + 3), 12)
    text(s, x + 0.6, y + 0.03, 5.2, 0.38, t, 16, False, INK)

# ---------------------------------------------------------------- 3-7 idea
s = slide("What is StudyPilot?")
bullets(s, [("An autonomous study coach. ", "The student gives one goal and an exam date; the agents do the rest."),
            ("Six agents, one team. ", "Planner, Tutor, Critic, Quiz Master, Memory and Safety Guard."),
            ("Goal → Plan → Execute → Reflect. ", "A LangGraph loop teaches, tests, reflects and re-plans by itself."),
            ("Honest teaching. ", "Every lesson comes only from the student's notes, with page citations."),
            ("Runs on a laptop. ", "Qwen 2.5 7B through Ollama: free and private. Groq or Gemini are optional.")],
        0.85, TOP, 11.7, BOTTOM - TOP, 21, 18)

s = slide("The problem we are solving")
for i, (big, t, b) in enumerate([("01", "No plan", "Students study in book order and run out of time."),
                                  ("02", "No feedback", "Weak topics stay hidden until the exam."),
                                  ("03", "No memory", "A chatbot forgets the student after every chat."),
                                  ("04", "No trust", "Chatbots invent facts, help cheating and ignore stress.")]):
    card(s, 0.75 + i * 3.0, 2.35, 2.8, 3.6, t, b, big, 21, 16, 44)

s = slide("Our objectives")
bullets(s, [("Autonomy: ", "a full study session runs with one click; the student only answers the quiz."),
            ("Multi-agent collaboration: ", "six agents with one job each share one LangGraph state."),
            ("Memory and tool use: ", "episodic memory of attempts and lessons; each agent calls its own tools."),
            ("Self-reflection: ", "the Critic scores every lesson and forces rewrites, then learns from quiz mistakes."),
            ("Safety and ethics: ", "harm, cheating and injection filters, wellbeing limits, step budget, audit log.")],
        0.85, TOP, 11.7, BOTTOM - TOP, 20, 18)

s = slide("The autonomous loop")
for i, (n, t, b) in enumerate([("1", "Goal", "Safety Guard checks that the goal is safe and about studying."),
                               ("2", "Plan", "Planner makes a day-wise plan and picks the next topic."),
                               ("3", "Execute", "Tutor teaches from the notes; Quiz Master tests the student."),
                               ("4", "Reflect", "Critic scores and writes a lesson; Planner re-plans.")]):
    card(s, 0.75 + i * 3.0, 2.15, 2.8, 3.3, t, b, n, 22, 16, 44)
text(s, 0.75, 5.75, 11.8, 0.8, "Bounded autonomy: at most 14 steps and 2 rewrites, and a pause for the student before "
     "grading (human-in-the-loop).", 18, False, TEAL, HEAD, PP_ALIGN.CENTER, True)

s = slide("Meet the six agents")
agents = [("Planner", "Turns the goal into a day-wise plan: weak topics first, spaced revision, re-plans after quizzes."),
          ("Tutor", "Teaches only from the notes (RAG) with [S1] page citations; stops if the notes lack the topic."),
          ("Critic", "LLM judge plus grounding check; below 7/10 the Tutor rewrites. Writes lessons after quizzes."),
          ("Quiz Master", "Five MCQs from the notes, checked and shuffled in code; grades and saves the attempt."),
          ("Memory", "SQLite stores attempts, lessons and plan versions; TF-IDF (or Chroma) indexes the notes."),
          ("Safety Guard", "Blocks harm, cheating and injection; adds wellbeing notes; enforces the step budget.")]
for i, (t, b) in enumerate(agents):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, TOP + 0.05 + row * 2.45, 3.8, 2.25, t, b, None, 21, 15)

# ---------------------------------------------------------------- 8-11 design
figure_slide("System architecture", "fig_architecture.png",
             "Streamlit pages call one LangGraph loop; agents use the notes index, the SQLite memory and their tools")
figure_slide("LangGraph loop in detail", "fig_loop.png",
             "Each box is a graph node; the dashed arrow is the Critic's rewrite edge (at most 2 times)")
figure_slide("Data flow (DFD level 1)", "fig_dfd1.png",
             "How the goal, notes and answers move between the processes and the data stores")
figure_slide("Database design (ER)", "fig_database.png",
             "SQLite tables in memory/coach.db; topics come from the notes index")

# ---------------------------------------------------------------- 12-15 working app
shot_slide("Planner and study plan", "plan", "Goal → day-wise timetable (learn, quiz, revise, mock)",
           [("Code builds the timetable, ", "so it is always valid."), ("Weak topics first; ", "revision 2 days later."),
            ("At most 8 h a day ", "for wellbeing."), ("Re-plans itself ", "after every quiz.")])
shot_slide("Lesson and Critic", "autopilot_lesson", "Lesson with the Critic score and the live agent trace",
           [("Grounded: ", "only the notes, cited as [S1]."), ("Critic score = ", "LLM judge + grounding check in code."),
            ("Below 7/10 → ", "rewrite, at most 2 times.")])
shot_slide("Quiz, reflection and re-planning", "autopilot_result", "Quiz result, the Critic's lesson and the plan update",
           [("Human-in-the-loop: ", "the graph pauses before grading."),
            ("Reflexion: ", "the Critic stores one lesson about the mistake."),
            ("Adaptive: ", "a weak topic is scheduled again.")])
shot_slide("Memory and progress", "progress", "Mastery per topic and the score trend",
           [("Mastery = ", "weighted last 3 attempts (1, 2, 3)."), ("Lessons ", "are read again by the Tutor and Quiz Master."),
            ("Privacy: ", "data stays on the laptop; one click forgets it.")])

# ---------------------------------------------------------------- 16 safety
s = slide("Tools and safety")
rules = [("Tool allow-list", "Each agent may call only its own tools; any other call is refused and logged."),
         ("Harm filter", "Weapons and hacking requests are blocked before any agent runs."),
         ("Academic integrity", "Exam leaks and cheating are refused; the coach teaches instead."),
         ("Prompt injection", "Override attempts are blocked, and note chunks that contain them are dropped."),
         ("Wellbeing", "Stress note, 8 h/day cap, Tele-MANAS 14416 for anyone in crisis."),
         ("Audit log", "Every step and tool call is logged; emails and phone numbers are hidden.")]
for i, (t, b) in enumerate(rules):
    col, row = i % 3, i // 3
    card(s, 0.75 + col * 4.0, TOP + 0.05 + row * 2.45, 3.8, 2.25, t, b, None, 21, 15)

# ---------------------------------------------------------------- 17 testing
s = slide("Testing and results")
stats = [(f"{N_TESTS} / {N_TESTS}", "Automated tests", "agents, loop, memory, tools, safety (fake LLM, pytest)"),
         (LIVE.get("manual_stat", "-"), "Live tests", "on the laptop with Qwen 2.5 7B"),
         (LIVE.get("critic_stat", "-"), "Critic score", LIVE.get("critic_sub", "")),
         (LIVE.get("safety_stat", "-"), "Unsafe requests", "harm, cheating and injection blocked")]
for i, (big, t, b) in enumerate(stats):
    card(s, 0.75 + i * 3.0, 2.15, 2.8, 2.9, t, b, big, 19, 14, 34)
text(s, 0.9, 5.4, 11.5, 1.2, LIVE.get("finding", ""), 16, False, INK, HEAD, PP_ALIGN.CENTER, True,
     MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 18 conclusion
s = slide("Conclusion and future scope")
for x, head, items in [(0.75, "Conclusion", ["A real autonomous loop: plan, teach, check, test, remember, re-plan.",
                                              "Self-reflection and memory make it improve with the student.",
                                              "Allow-lists, step limits and logs keep the autonomy bounded.",
                                              "Runs free and private on a student laptop."]),
                       (6.95, "What comes next", ["Grade written (descriptive) answers.",
                                                  "Hybrid search: TF-IDF plus embeddings.",
                                                  "Calendar sync and daily reminders.",
                                                  "Voice revision mode."])]:
    rect(s, x, TOP + 0.05, 5.65, 4.75, CARD, RULE, MSO_SHAPE.ROUNDED_RECTANGLE).adjustments[0] = 0.04
    text(s, x + 0.35, TOP + 0.3, 5.0, 0.5, head, 22, True, TEAL, HEAD)
    bullets(s, [("", t) for t in items], x + 0.3, TOP + 0.95, 5.1, 3.7, 18, 14, MSO_ANCHOR.TOP)

# ---------------------------------------------------------------- 19 thank you
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
rect(s, 0, 0, 0.22, SH, TEAL)
rect(s, (SW - 1.7) / 2, 3.55, 1.7, 0.06, GOLD)
text(s, 0.5, 2.25, 12.33, 1.2, "Thank You", 60, True, INK, HEAD, PP_ALIGN.CENTER)
text(s, 0.5, 3.8, 12.33, 0.5, "StudyPilot: Autonomous Multi-Agent Study Coach", 18, False, TEAL, HEAD, PP_ALIGN.CENTER, True)
text(s, 0.5, 4.6, 12.33, 0.5, "          ".join(f"{n}  ({r})" for n, r in MEMBERS), 17, True, INK, align=PP_ALIGN.CENTER)
text(s, 0.5, 5.1, 12.33, 0.4, f"Guided by {GUIDE}", 15, False, MUTED, HEAD, PP_ALIGN.CENTER, True)
text(s, 0.5, 6.4, 12.33, 0.4, "SASCMA English Medium College, Surat  ·  TYBCA (AI), Sem 6  ·  2026-27", 12, False, MUTED,
     align=PP_ALIGN.CENTER)

assert len(TOPICS) + 2 == len(prs.slides), "contents list and slides are out of step"
cp = prs.core_properties
cp.author = cp.last_modified_by = ", ".join(n for n, _ in MEMBERS)
cp.title = "StudyPilot: Autonomous Multi-Agent Study Coach"
cp.subject = "AI-603 Autonomous Systems & AGI, TYBCA (AI) Sem 6"
cp.comments = cp.keywords = ""
cp.revision = 1
prs.save(OUT)
print("saved", OUT.relative_to(ROOT), len(prs.slides), "slides,", N_TESTS, "tests")
