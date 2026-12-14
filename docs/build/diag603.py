import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse

TEAL, GOLD, INK, GREY = "#1f6f78", "#b8860b", "#1a1a1a", "#6b6b6b"
OUT = "/tmp/rep603/"

def box(ax, x, y, w, h, title, sub="", color=TEAL, shape="box"):
    if shape == "ellipse":
        ax.add_patch(Ellipse((x + w/2, y + h/2), w, h, fc="white", ec=color, lw=1.6))
    elif shape == "store":
        ax.plot([x, x + w], [y + h, y + h], color=color, lw=1.6); ax.plot([x, x + w], [y, y], color=color, lw=1.6)
        ax.plot([x, x], [y, y + h], color=color, lw=1.6)
    else:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=color, lw=1.6))
    ax.text(x + w/2, y + h/2 + (0.12 if sub else 0), title, ha="center", va="center", fontsize=9.5, weight="bold", color=INK, family="serif")
    if sub:
        ax.text(x + w/2, y + h/2 - 0.17, sub, ha="center", va="center", fontsize=7.5, color=GREY, family="serif")

def arrow(ax, p1, p2, label="", rad=0.0, lx=0, ly=0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=11, lw=1.1, color=INK,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))
    if label:
        ax.text((p1[0] + p2[0])/2 + lx, (p1[1] + p2[1])/2 + ly, label, fontsize=7, color=GREY, ha="center",
                va="center", family="serif", bbox=dict(fc="white", ec="none", pad=0.5))

def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w * 1.0); ax.set_ylim(0, h * 1.0); ax.axis("off")
    ax.text(w/2, h - 0.25, title, ha="center", va="center", fontsize=11, weight="bold", family="serif", color=INK)
    return fig, ax

def save(fig, name):
    fig.savefig(OUT + name, bbox_inches="tight", facecolor="white"); plt.close(fig)


# 1. architecture
fig, ax = canvas(10, 6.4, "StudyPilot - System Architecture")
box(ax, 0.3, 4.8, 2.3, 0.8, "Student", "goal, exam date, answers", GOLD, "ellipse")
box(ax, 3.1, 4.8, 3.6, 0.8, "Streamlit web app (7 pages)", "Today, Plan, Autopilot, Tutor, Progress, Notes, Safety")
box(ax, 7.3, 4.8, 2.4, 0.8, "Safety Guard", "harm, cheating, injection")
arrow(ax, (2.6, 5.2), (3.1, 5.2)); arrow(ax, (6.7, 5.2), (7.3, 5.2))
box(ax, 0.3, 3.0, 9.4, 1.1, "Autonomous loop (LangGraph StateGraph)", "guard -> plan -> teach -> critique (retry) -> make_quiz -> [student] -> grade -> reflect -> replan")
arrow(ax, (4.9, 4.8), (4.9, 4.1))
box(ax, 0.3, 1.5, 1.7, 0.9, "Planner", "plan + re-plan")
box(ax, 2.2, 1.5, 1.7, 0.9, "Tutor", "RAG + citations")
box(ax, 4.1, 1.5, 1.7, 0.9, "Critic", "score + lessons")
box(ax, 6.0, 1.5, 1.7, 0.9, "Quiz Master", "MCQs + grading")
box(ax, 7.9, 1.5, 1.8, 0.9, "LLM switch", "Ollama / Groq / Gemini", GOLD)
for x in (1.15, 3.05, 4.95, 6.85):
    arrow(ax, (x, 3.0), (x, 2.4))
box(ax, 0.3, 0.05, 2.9, 0.9, "Notes index (semantic)", "PDF chunks, TF-IDF / Chroma", GOLD, "store")
box(ax, 3.5, 0.05, 2.9, 0.9, "coach.db (episodic)", "attempts, reflections, plans", GOLD, "store")
box(ax, 6.7, 0.05, 3.0, 0.9, "Tools + audit log", "search_notes, days_left, mastery", GOLD, "store")
arrow(ax, (3.05, 1.5), (1.75, 0.95)); arrow(ax, (4.95, 1.5), (4.95, 0.95)); arrow(ax, (6.85, 1.5), (8.0, 0.95))
save(fig, "fig_architecture.png")

# 2. LangGraph loop
fig, ax = canvas(11.5, 5.2, "Autonomous Loop: Goal -> Plan -> Execute -> Reflect (LangGraph)")
xs = [0.1, 1.6, 3.1, 4.6, 6.3, 8.0, 9.6]
names = [("guard", "Safety Guard"), ("plan", "Planner"), ("teach", "Tutor"), ("critique", "Critic"),
         ("make_quiz", "Quiz Master"), ("STUDENT", "answers quiz"), ("grade", "Quiz Master")]
for x, (n, s) in zip(xs, names):
    box(ax, x, 3.0, 1.35, 0.8, n, s, GOLD if n == "STUDENT" else TEAL, "ellipse" if n == "STUDENT" else "box")
for a, b in zip(xs, xs[1:]):
    arrow(ax, (a + 1.35, 3.4), (b, 3.4))
arrow(ax, (5.25, 3.8), (3.75, 3.8), "score < 7: rewrite (max 2)", rad=0.45, ly=0.55)
box(ax, 8.0, 1.2, 1.35, 0.8, "reflect", "Critic lesson")
box(ax, 6.3, 1.2, 1.35, 0.8, "replan", "Planner")
box(ax, 4.6, 1.2, 1.35, 0.8, "END", "", GOLD, "ellipse")
arrow(ax, (10.27, 3.0), (8.68, 2.0)); arrow(ax, (8.0, 1.6), (7.65, 1.6)); arrow(ax, (6.3, 1.6), (5.95, 1.6))
ax.text(5.75, 0.45, "After every node: stop if the goal was blocked or the step budget (14) is used up.  "
        "The graph pauses before 'grade' (human-in-the-loop).", ha="center", fontsize=8, color=GREY, family="serif")
save(fig, "fig_loop.png")

# 3. DFD level 0
fig, ax = canvas(10, 3.6, "Data Flow Diagram - Level 0 (Context)")
box(ax, 0.3, 1.3, 2.0, 0.9, "Student", "", GOLD)
box(ax, 4.0, 1.0, 2.2, 1.5, "0.0", "StudyPilot\nAutonomous Study Coach", TEAL, "ellipse")
box(ax, 7.9, 1.3, 1.8, 0.9, "LLM (Ollama)", "", GOLD)
arrow(ax, (2.3, 2.0), (4.05, 2.0), "goal, notes, quiz answers", ly=0.18)
arrow(ax, (4.05, 1.45), (2.3, 1.45), "plan, lessons, quiz, progress", ly=-0.18)
arrow(ax, (6.2, 2.0), (7.9, 2.0), "prompts + context", ly=0.18)
arrow(ax, (7.9, 1.45), (6.2, 1.45), "generated text / JSON", ly=-0.18)
save(fig, "fig_dfd0.png")

# 4. DFD level 1
fig, ax = canvas(11, 6.2, "Data Flow Diagram - Level 1")
box(ax, 0.2, 2.6, 1.6, 0.9, "Student", "", GOLD)
P = [(2.5, 4.6, "1.0", "Safety check"), (5.0, 4.6, "2.0", "Make / update plan"), (7.7, 4.6, "3.0", "Teach (RAG)"),
     (7.7, 2.4, "4.0", "Critic review"), (5.0, 2.4, "5.0", "Quiz + grade"), (2.5, 0.6, "6.0", "Reflect + re-plan")]
for x, y, n, t in P:
    box(ax, x, y, 2.0, 1.0, n, t, TEAL, "ellipse")
box(ax, 9.5, 0.5, 1.4, 0.7, "D1 Notes", "", GOLD, "store")
box(ax, 5.2, 0.5, 1.7, 0.7, "D2 coach.db", "", GOLD, "store")
box(ax, 0.2, 4.7, 1.6, 0.7, "D3 Audit log", "", GOLD, "store")
arrow(ax, (1.8, 3.3), (2.6, 4.7), "goal", lx=-0.2)
arrow(ax, (4.5, 5.1), (5.0, 5.1)); arrow(ax, (7.0, 5.1), (7.7, 5.1), "topic", ly=0.15)
arrow(ax, (8.7, 4.6), (8.7, 3.4), "draft", lx=0.3); arrow(ax, (8.2, 3.4), (8.2, 4.6), "rewrite", lx=-0.35)
arrow(ax, (7.7, 2.9), (7.0, 2.9), "approved", ly=0.3); arrow(ax, (5.0, 2.75), (1.8, 2.9), "quiz / result", ly=0.15)
arrow(ax, (1.8, 2.75), (5.0, 2.6), "answers", ly=-0.2)
arrow(ax, (10.2, 1.2), (9.2, 4.6), "chunks", lx=0.4)
arrow(ax, (5.9, 2.4), (6.0, 1.2), "attempt", lx=0.4)
arrow(ax, (5.2, 0.85), (4.5, 1.0), "mastery", ly=-0.2)
arrow(ax, (3.5, 1.6), (5.4, 4.6), "new plan", lx=-0.5)
arrow(ax, (2.5, 5.1), (1.8, 5.05), "log")
save(fig, "fig_dfd1.png")

# 5. database
fig, ax = canvas(10, 4.0, "Database Design (memory/coach.db, SQLite)")
def table(x, name, cols):
    h = 0.32 * (len(cols) + 1)
    y = 3.3 - h
    ax.add_patch(FancyBboxPatch((x, y), 2.9, h, boxstyle="round,pad=0.02,rounding_size=0.05", fc="white", ec=TEAL, lw=1.5))
    ax.add_patch(FancyBboxPatch((x, 3.3 - 0.32), 2.9, 0.32, boxstyle="round,pad=0.02,rounding_size=0.05", fc=TEAL, ec=TEAL))
    ax.text(x + 1.45, 3.3 - 0.16, name, ha="center", va="center", color="white", weight="bold", family="serif", fontsize=9.5)
    for i, c in enumerate(cols):
        ax.text(x + 0.12, 3.3 - 0.32 * (i + 1.5), c, va="center", family="monospace", fontsize=7.5, color=INK)
table(0.2, "attempts", ["id INTEGER PK", "ts TEXT", "topic TEXT", "score INTEGER", "total INTEGER", "mistakes TEXT (JSON)", "demo INTEGER"])
table(3.55, "reflections", ["id INTEGER PK", "ts TEXT", "topic TEXT", "lesson TEXT"])
table(6.9, "plans", ["id INTEGER PK", "ts TEXT", "reason TEXT", "plan TEXT (JSON)"])
ax.text(5.0, 0.35, "topic links attempts and reflections to the topic names found in the notes; plans keeps every version of the plan.",
        ha="center", fontsize=8, color=GREY, family="serif")
save(fig, "fig_database.png")
