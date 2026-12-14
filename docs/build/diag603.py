"""Draws the report / presentation figures (architecture, loop, DFD level 0 and 1, ER diagram) as PNG files.

    python docs/build/diag603.py          ->  docs/build/fig_*.png

Rules used for every figure, so they look like one set:
- one font (DejaVu Sans, bundled with matplotlib, so the output is the same on Windows and Linux)
- arrows are drawn from an exact point on the edge of one shape to an exact point on the edge of the next
  (shrink = 0), with straight or right-angle (orthogonal) segments only
- after drawing, check() measures every text and fails if a label leaves its shape or two labels overlap
"""
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FONT = "DejaVu Sans"
TEAL, GOLD, INK, GREY, TEAL_BG, GOLD_BG = "#1F5F5B", "#A8741A", "#1A1A1A", "#555555", "#EEF5F4", "#FBF4E6"
LW = 1.4
plt.rcParams.update({"font.family": FONT, "svg.fonttype": "none"})


class Node:
    def __init__(self, ax, cx, cy, w, h, title, sub="", kind="box", color=TEAL, fill=None, title_size=10.5,
                 sub_size=8.5):
        self.cx, self.cy, self.w, self.h, self.kind = cx, cy, w, h, kind
        self.x0, self.x1, self.y0, self.y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        fc = fill or ("white" if kind != "actor" else GOLD_BG)
        if kind == "ellipse":
            ax.add_patch(Ellipse((cx, cy), w, h, fc=fill or TEAL_BG, ec=color, lw=LW, zorder=2))
        elif kind == "store":                       # DFD data store: open on the right
            ax.add_patch(Rectangle((self.x0, self.y0), w, h, fc=fill or GOLD_BG, ec="none", zorder=2))
            for xs, ys in (([self.x0, self.x1], [self.y1, self.y1]), ([self.x0, self.x1], [self.y0, self.y0]),
                           ([self.x0, self.x0], [self.y0, self.y1]), ([self.x0 + 0.42, self.x0 + 0.42], [self.y0, self.y1])):
                ax.plot(xs, ys, color=color, lw=LW, zorder=3, solid_capstyle="butt")
        elif kind == "cylinder":                    # database symbol
            self.ry = 0.09
            ax.add_patch(Rectangle((self.x0, self.y0 + self.ry), w, h - 2 * self.ry, fc=GOLD_BG, ec="none", zorder=2))
            ax.add_patch(Ellipse((cx, self.y0 + self.ry), w, 2 * self.ry, fc=GOLD_BG, ec=color, lw=LW, zorder=2))
            ax.plot([self.x0, self.x0], [self.y0 + self.ry, self.y1 - self.ry], color=color, lw=LW, zorder=3)
            ax.plot([self.x1, self.x1], [self.y0 + self.ry, self.y1 - self.ry], color=color, lw=LW, zorder=3)
            ax.add_patch(Rectangle((self.x0 + 0.01, self.y0 + self.ry), w - 0.02, 0.02, fc=GOLD_BG, ec="none", zorder=2))
            ax.add_patch(Ellipse((cx, self.y1 - self.ry), w, 2 * self.ry, fc=GOLD_BG, ec=color, lw=LW, zorder=3))
        elif kind == "frame":                       # dashed group frame
            ax.add_patch(FancyBboxPatch((self.x0, self.y0), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                        fc="none", ec=GREY, lw=1.0, ls=(0, (4, 3)), zorder=1))
        else:                                       # box / actor
            ax.add_patch(FancyBboxPatch((self.x0, self.y0), w, h, boxstyle="round,pad=0,rounding_size=0.07",
                                        fc=fc, ec=color, lw=LW, zorder=2))
        self.texts = []
        if kind == "frame":
            self.texts.append(label(ax, self.x0 + 0.1, self.y1 - 0.16, title, size=8.5, color=GREY, ha="left",
                                    bold=True, box=False, owner=self))
            return
        ty = cy + (0.12 if sub else 0) + (-0.02 if kind == "cylinder" else 0)
        self.texts.append(ax.text(cx, ty, title, ha="center", va="center", fontsize=title_size, weight="bold",
                                  color=INK, zorder=5))
        if sub:
            self.texts.append(ax.text(cx, cy - 0.15 - (0.02 if kind == "cylinder" else 0), sub, ha="center",
                                      va="center", fontsize=sub_size, color=GREY, zorder=5))
        for t in self.texts:
            t.owner = self
        NODES.append(self)

    def port(self, side, off=0.0):
        """Exact point on the outline. side: l r t b; off: shift along that side (inches)."""
        if self.kind == "ellipse":
            a, b = self.w / 2, self.h / 2
            if side in "tb":
                dy = b * math.sqrt(max(0.0, 1 - (off / a) ** 2))
                return (self.cx + off, self.cy + (dy if side == "t" else -dy))
            dx = a * math.sqrt(max(0.0, 1 - (off / b) ** 2))
            return (self.cx + (dx if side == "r" else -dx), self.cy + off)
        if self.kind == "cylinder" and side == "t":
            return (self.cx + off, self.y1)
        if self.kind == "cylinder" and side == "b":
            return (self.cx + off, self.y0)
        return {"l": (self.x0, self.cy + off), "r": (self.x1, self.cy + off),
                "t": (self.cx + off, self.y1), "b": (self.cx + off, self.y0)}[side]


NODES, LABELS = [], []


def label(ax, x, y, text, size=8.5, color=GREY, ha="center", bold=False, box=True, owner=None, italic=False):
    t = ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color, weight="bold" if bold else "normal",
                style="italic" if italic else "normal", zorder=6,
                bbox=dict(fc="white", ec="none", pad=1.2) if box else None)
    t.owner = owner
    LABELS.append(t)
    return t


def arrow(ax, *pts, both=False, dashed=False):
    """Polyline through the points; arrow head exactly on the last point (and the first when both=True)."""
    ls = (0, (4, 3)) if dashed else "-"
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=1.1, ls=ls, zorder=4, solid_capstyle="butt")
    if both and len(pts) > 2:   # head at the start: draw the first segment as an arrow too
        ax.add_patch(FancyArrowPatch(pts[1], pts[0], arrowstyle="-|>", mutation_scale=11, lw=1.1, color=INK,
                                     shrinkA=0, shrinkB=0, zorder=4, linestyle=ls))
    style = "<|-|>" if both and len(pts) == 2 else "-|>"
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle=style, mutation_scale=11, lw=1.1, color=INK,
                                 shrinkA=0, shrinkB=0, zorder=4, linestyle=ls))


def canvas(w, h):
    NODES.clear()
    LABELS.clear()
    fig, ax = plt.subplots(figsize=(w, h), dpi=220)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def check(fig, name):
    """Fail the build if a text leaves its shape or two texts overlap."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = fig.axes[0].transData.inverted()
    problems = []
    texts = [t for n in NODES for t in n.texts] + LABELS

    def box(t):
        bb = t.get_window_extent(r)
        (x0, y0), (x1, y1) = inv.transform((bb.x0, bb.y0)), inv.transform((bb.x1, bb.y1))
        return x0, y0, x1, y1

    for n in NODES:
        for t in n.texts:
            x0, y0, x1, y1 = box(t)
            pad = 0.06
            if n.kind == "ellipse":   # all four corners of the text must be inside the ellipse
                inside = all(((x - n.cx) / (n.w / 2)) ** 2 + ((y - n.cy) / (n.h / 2)) ** 2 <= 1
                             for x in (x0 - pad, x1 + pad) for y in (y0, y1))
            else:
                inside = x0 >= n.x0 + pad and x1 <= n.x1 - pad and y0 >= n.y0 and y1 <= n.y1
            if not inside:
                problems.append(f"text '{t.get_text()}' does not fit its shape")
    boxes = [(t, box(t)) for t in texts]
    for i, (a, ba) in enumerate(boxes):
        for b, bb in boxes[i + 1:]:
            if ba[0] < bb[2] and bb[0] < ba[2] and ba[1] < bb[3] and bb[1] < ba[3]:
                problems.append(f"texts overlap: '{a.get_text()}' / '{b.get_text()}'")
    for t in LABELS:                       # free labels must not sit on a shape they do not belong to
        x0, y0, x1, y1 = box(t)
        for n in NODES:
            if t.owner is n or n.kind == "frame":
                continue
            if x0 < n.x1 and n.x0 < x1 and y0 < n.y1 and n.y0 < y1:
                problems.append(f"label '{t.get_text()}' overlaps shape '{n.texts[0].get_text()}'")
    if problems:
        print(f"{name}: " + "; ".join(problems))
    return problems


def save(fig, name):
    problems = check(fig, name)
    fig.savefig(HERE / name, facecolor="white", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print("saved", name, "OK" if not problems else "WITH PROBLEMS")
    return problems


def architecture():
    fig, ax = canvas(10.0, 7.3)
    student = Node(ax, 1.25, 6.75, 1.9, 0.8, "Student", "goal, notes, answers", "actor", GOLD)
    app = Node(ax, 5.0, 6.75, 3.3, 0.8, "Streamlit web app", "7 pages: Today ... Safety & Log")
    guard = Node(ax, 8.75, 6.75, 2.0, 0.8, "Safety Guard", "checks every request")
    arrow(ax, student.port("r"), app.port("l"))
    arrow(ax, app.port("r"), guard.port("l"))
    loop = Node(ax, 5.0, 5.2, 9.5, 0.9, "Autonomous loop  (LangGraph StateGraph)",
                "Goal > Plan > Execute > Reflect  ·  step budget 14  ·  pause before grading", title_size=11)
    arrow(ax, guard.port("b"), (guard.cx, loop.y1))
    label(ax, guard.cx + 0.62, (guard.y0 + loop.y1) / 2, "safe request")
    arrow(ax, (app.cx, loop.y1), app.port("b"))
    label(ax, app.cx + 0.85, (app.y0 + loop.y1) / 2, "lesson, quiz, plan")
    Node(ax, 3.95, 3.85, 7.4, 1.3, "Agents", kind="frame")
    agents = [Node(ax, x, 3.75, 1.6, 0.75, t, s) for x, t, s in
              [(1.15, "Planner", "plan, re-plan"), (2.95, "Tutor", "RAG + citations"),
               (4.75, "Critic", "score, lessons"), (6.55, "Quiz Master", "MCQs, grading")]]
    llm = Node(ax, 8.85, 3.85, 1.8, 0.9, "LLM switch", "Ollama / Groq / Gemini", color=GOLD)
    for a in agents:
        arrow(ax, (a.cx, loop.y0), a.port("t"))
    arrow(ax, (7.65, llm.cy), llm.port("l"), both=True)
    tools = Node(ax, 3.95, 2.35, 7.4, 0.75, "Tool registry",
                 "per-agent allow-list  ·  every call written to the audit log")
    for a in agents:
        arrow(ax, a.port("b"), (a.cx, tools.y1), both=True)
    stores = [Node(ax, x, 0.75, 2.1, 0.95, t, s, "cylinder", GOLD) for x, t, s in
              [(1.35, "Notes index", "semantic memory"), (3.95, "coach.db", "episodic memory"),
               (6.55, "Audit log", "logs/audit.jsonl")]]
    for s in stores:
        arrow(ax, (s.cx, tools.y0), s.port("t"), both=True)
    return save(fig, "fig_architecture.png")


def loop_graph():
    fig, ax = canvas(10.6, 4.6)
    xs = [1.0, 3.15, 5.3, 7.45, 9.6]
    w, h = 1.75, 0.82
    top = [Node(ax, x, 3.3, w, h, n, s) for x, (n, s) in zip(xs, [
        ("guard", "Goal · Safety Guard"), ("plan", "Plan · Planner"), ("teach", "Execute · Tutor"),
        ("critique", "Reflect · Critic"), ("make_quiz", "Execute · Quiz")])]
    for a, b in zip(top, top[1:]):
        arrow(ax, a.port("r"), b.port("l"))
    # retry edge: critique -> teach, above the row
    arrow(ax, top[3].port("t"), (top[3].cx, 4.25), (top[2].cx, 4.25), top[2].port("t"))
    label(ax, (top[2].cx + top[3].cx) / 2, 4.25, "score < 7: rewrite (max 2)")
    pause = Node(ax, xs[4], 1.35, w, h, "pause", "student answers", "actor", GOLD)
    bottom = [Node(ax, x, 1.35, w, h, n, s) for x, (n, s) in zip(xs[1:4][::-1], [
        ("grade", "Execute · Quiz"), ("reflect", "Reflect · Critic"), ("replan", "Plan · Planner")])]
    end = Node(ax, xs[0], 1.35, 1.2, 0.7, "END", kind="ellipse", color=GOLD, fill=GOLD_BG)
    arrow(ax, top[4].port("b"), pause.port("t"))
    label(ax, xs[4] + 0.62, 2.32, "interrupt")
    chain = [pause] + bottom + [end]
    for a, b in zip(chain, chain[1:]):
        arrow(ax, a.port("l"), b.port("r"))
    label(ax, 5.3, 0.35, "After every node a router checks the Safety Guard: blocked goal or 14 steps used  >  stop (END).",
          size=8.5, italic=True)
    return save(fig, "fig_loop.png")


def dfd0():
    fig, ax = canvas(11.4, 3.2)
    st = Node(ax, 1.1, 1.6, 1.9, 0.9, "Student", "external entity", "actor", GOLD)
    p = Node(ax, 5.7, 1.6, 2.6, 1.6, "0.0", "StudyPilot", "ellipse")
    llm = Node(ax, 10.3, 1.6, 1.9, 0.9, "LLM", "Ollama / Groq / Gemini", "actor", GOLD, sub_size=8)
    for y, txt, fwd in [(0.22, "goal, notes, quiz answers", True), (-0.22, "plan, lessons, quiz, progress", False)]:
        a, b = st.port("r", y), p.port("l", y)
        arrow(ax, *((a, b) if fwd else (b, a)))
        label(ax, (a[0] + b[0]) / 2, 1.6 + y + (0.2 if fwd else -0.2), txt)
    for y, txt, fwd in [(0.22, "prompt + note chunks", True), (-0.22, "generated text / JSON", False)]:
        a, b = p.port("r", y), llm.port("l", y)
        arrow(ax, *((a, b) if fwd else (b, a)))
        label(ax, (a[0] + b[0]) / 2, 1.6 + y + (0.2 if fwd else -0.2), txt)
    return save(fig, "fig_dfd0.png")


def dfd1():
    fig, ax = canvas(13.2, 7.6)
    E = dict(kind="ellipse", title_size=10.5, sub_size=8.5)
    p1 = Node(ax, 3.4, 5.4, 2.1, 1.05, "1.0", "Safety check", **E)
    p2 = Node(ax, 6.2, 5.4, 2.1, 1.05, "2.0", "Make / update plan", **E)
    p3 = Node(ax, 9.6, 5.4, 2.1, 1.05, "3.0", "Teach (RAG)", **E)
    p4 = Node(ax, 9.6, 3.35, 2.1, 1.05, "4.0", "Critic review", **E)
    p5 = Node(ax, 9.6, 1.55, 2.1, 1.05, "5.0", "Quiz + grade", **E)
    p6 = Node(ax, 6.2, 1.55, 2.1, 1.05, "6.0", "Reflect + re-plan", **E)
    st = Node(ax, 1.0, 3.35, 1.5, 0.8, "Student", "", "actor", GOLD)
    d1 = Node(ax, 12.2, 5.4, 1.7, 0.6, "D1  Notes", "", "store", GOLD, title_size=9.5)
    d2 = Node(ax, 6.2, 3.35, 1.9, 0.6, "D2  coach.db", "", "store", GOLD, title_size=9.5)
    d3 = Node(ax, 3.4, 7.05, 1.9, 0.6, "D3  Audit log", "", "store", GOLD, title_size=9.5)
    # student -> safety check
    arrow(ax, st.port("t"), (st.cx, p1.cy), p1.port("l"))
    label(ax, 1.75, 5.62, "goal / question")
    arrow(ax, p1.port("t"), d3.port("b"))
    label(ax, p1.cx + 0.62, 6.38, "log entry")
    arrow(ax, p1.port("r"), p2.port("l"))
    label(ax, 4.8, 5.62, "safe goal")
    arrow(ax, p2.port("r"), p3.port("l"))
    label(ax, (p2.x1 + p3.x0) / 2, 5.62, "next topic")
    arrow(ax, d1.port("l"), p3.port("r"))
    label(ax, (p3.x1 + d1.x0) / 2, 5.62, "chunks")
    # teach <-> critic
    arrow(ax, p3.port("b", -0.3), p4.port("t", -0.3))
    label(ax, p3.cx - 0.85, 4.38, "draft lesson")
    arrow(ax, p4.port("t", 0.3), p3.port("b", 0.3))
    label(ax, p3.cx + 0.83, 4.38, "issues: rewrite")
    arrow(ax, p4.port("b"), p5.port("t"))
    label(ax, p4.cx + 0.93, 2.45, "approved lesson")
    arrow(ax, p5.port("l"), p6.port("r"))
    label(ax, (p6.x1 + p5.x0) / 2, 1.77, "result, mistakes")
    # memory store
    arrow(ax, p6.port("t", -0.3), d2.port("b", -0.3))
    label(ax, p6.cx - 1.1, 2.43, "attempt, lesson,\nnew plan")
    arrow(ax, d2.port("b", 0.3), p6.port("t", 0.3))
    label(ax, p6.cx + 0.75, 2.43, "mastery")
    arrow(ax, d2.port("t"), p2.port("b"))
    label(ax, p2.cx - 0.95, 4.27, "plan, mastery,\nlessons")
    # student <-> quiz (corridor under the bottom row)
    arrow(ax, p5.port("b", 0.35), (p5.cx + 0.35, 0.3), (0.7, 0.3), (0.7, st.y0))
    label(ax, 4.9, 0.3, "lesson, quiz, result, plan update")
    arrow(ax, (1.3, st.y0), (1.3, 0.72), (p5.cx - 0.35, 0.72), p5.port("b", -0.35))
    label(ax, 3.0, 0.72, "answers")
    return save(fig, "fig_dfd1.png")


def er():
    fig, ax = canvas(10.4, 5.0)
    ax.set_ylim(-0.3, 5.0)

    def entity(cx, top, name, cols, dashed=False, width=2.7):
        h = 0.36 * (len(cols) + 1)
        x0 = cx - width / 2
        ax.add_patch(FancyBboxPatch((x0, top - h), width, h, boxstyle="round,pad=0,rounding_size=0.05", fc="white",
                                    ec=TEAL, lw=LW, ls=(0, (4, 3)) if dashed else "-", zorder=2))
        ax.add_patch(Rectangle((x0, top - 0.36), width, 0.36, fc=TEAL if not dashed else "#5C8C88", ec="none", zorder=3))
        n = Node.__new__(Node)
        n.cx, n.cy, n.w, n.h, n.kind = cx, top - h / 2, width, h, "box"
        n.x0, n.x1, n.y0, n.y1 = x0, x0 + width, top - h, top
        n.texts = [ax.text(cx, top - 0.18, name, ha="center", va="center", color="white", weight="bold", fontsize=10,
                           zorder=5)]
        for i, (c, key) in enumerate(cols):
            n.texts.append(ax.text(x0 + 0.14, top - 0.36 * (i + 1.5), c, va="center", fontsize=8.5, zorder=5,
                                   family="DejaVu Sans Mono", color=INK, weight="bold" if key else "normal"))
        for t in n.texts:
            t.owner = n
        NODES.append(n)
        return n

    attempts = entity(1.6, 4.7, "ATTEMPT", [("id  PK", 1), ("ts", 0), ("topic  FK", 0), ("score", 0), ("total", 0),
                                             ("mistakes (JSON)", 0), ("demo", 0)])
    topic = entity(5.2, 4.7, "TOPIC (notes index)", [("topic name  PK", 1), ("source file", 0), ("page", 0)],
                   dashed=True, width=2.9)
    refl = entity(8.8, 4.7, "REFLECTION", [("id  PK", 1), ("ts", 0), ("topic  FK", 0), ("lesson", 0)])
    plans = entity(5.2, 2.35, "PLAN", [("id  PK", 1), ("ts", 0), ("reason", 0), ("plan (JSON: days, topics)", 0)],
                   width=2.9)
    yfk = 4.7 - 0.36 * 3.5          # "topic FK" row of ATTEMPT and REFLECTION
    ypk = 4.7 - 0.36 * 1.5          # "topic name PK" row of TOPIC
    line = dict(color=INK, lw=1.1, zorder=4)
    for a, b in [(attempts.x1, topic.x0), (refl.x0, topic.x1)]:   # FK row -> elbow -> PK row
        mid = (a + b) / 2
        ax.plot([a, mid, mid, b], [yfk, yfk, ypk, ypk], **line)
    ax.plot([topic.cx, topic.cx], [topic.y0, plans.y1], ls=(0, (4, 3)), **line)
    for x, y, t in [(attempts.x1 + 0.15, yfk + 0.17, "N"), (topic.x0 - 0.15, ypk + 0.17, "1"),
                    (topic.x1 + 0.15, ypk + 0.17, "1"), (refl.x0 - 0.15, yfk + 0.17, "N")]:
        label(ax, x, y, t, size=9.5, color=INK, bold=True, box=False)
    label(ax, (attempts.x1 + topic.x0) / 2, yfk - 0.22, "is tested in")
    label(ax, (topic.x1 + refl.x0) / 2, yfk - 0.22, "has lessons")
    label(ax, topic.cx + 0.12, topic.y0 - 0.14, "M", size=9.5, color=INK, bold=True, box=False, ha="left")
    label(ax, topic.cx + 0.12, plans.y1 + 0.14, "N", size=9.5, color=INK, bold=True, box=False, ha="left")
    label(ax, topic.cx - 0.12, (topic.y0 + plans.y1) / 2, "covers", ha="right")
    label(ax, 5.2, -0.1, "ATTEMPT, REFLECTION and PLAN are SQLite tables in memory/coach.db.  TOPIC (dashed) comes "
          "from the notes index, not from a table.", size=8, italic=True)
    return save(fig, "fig_database.png")


if __name__ == "__main__":
    bad = [f() for f in (architecture, loop_graph, dfd0, dfd1, er)]
    if any(bad):
        sys.exit("Some figures have layout problems (see above).")
