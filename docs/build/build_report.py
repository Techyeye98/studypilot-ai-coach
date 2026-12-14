"""Builds the AI-603 report .docx from the Sem 5 report template (same fonts, header/footer, cover layout).
Two passes: build -> PDF (LibreOffice) -> read heading page numbers -> rebuild with the right page numbers in INDEX."""
import copy
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

sys.path.insert(0, "/tmp/rep603")
import content as C

TEMPLATE = "/mnt/project-files/College Projects/AIMDD Project/Career_Compass_Project_Report.docx"
HERE = Path("/tmp/rep603")
SHOTS = HERE / "shots"
OUT_DOCX = HERE / "AI603_StudyPilot_Report.docx"
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["NAMYA MEHTA", "3143"], ["FRAVASH GULESTAN", "3120"]]'))
GUIDE = os.environ.get("GUIDE", "(DR. NITESH PATEL)")
MANUAL = HERE / "manual_tests.json"


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def run_fmt(r, size=None, bold=None, italic=None):
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.bold = bold
    if italic is not None:
        r.italic = italic


def fix_widths(t, widths):
    """Word/LibreOffice ignore cell widths unless the grid and a fixed layout are set too."""
    t.autofit = False
    for row in t.rows:   # never split a table row across two pages
        trPr = row._tr.get_or_add_trPr()
        trPr.append(trPr.makeelement(qn("w:cantSplit"), {}))
    tblPr = t._tbl.tblPr
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = tblPr.makeelement(qn("w:tblLayout"), {})
        tblPr.append(lay)
    lay.set(qn("w:type"), "fixed")
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


class Builder:
    def __init__(self, pages=None):
        self.d = docx.Document(TEMPLATE)
        self.pages = pages or {}
        body = self.d.element.body
        els = list(body)
        for el in els[17:]:
            if el.tag.endswith("sectPr"):
                continue
            body.remove(el)
        self.cover()
        hdr = self.d.sections[0].header
        for p in hdr.paragraphs:
            if p.text.strip():
                set_text(p, C.HEADER)
        self.heads = []   # (level, text)

    # ---------- cover ----------
    def cover(self):
        P = self.d.paragraphs
        set_text(P[0], "TYBCA [AI] - SEM 6")
        set_text(P[5], C.TITLE)
        set_text(P[6], C.SUBTITLE)
        set_text(P[9], "(AUTONOMOUS & AGI, AI-603)")
        set_text(P[10], "(SEMESTER VI)")
        t = self.d.tables[0]
        set_text(t.rows[1].cells[0].paragraphs[0], GUIDE)
        cell = t.rows[1].cells[1]
        paras = cell.paragraphs
        lines = [f"{n} :- {r}" for n, r in MEMBERS]
        if len(paras) == 1 and "\n" in paras[0].text:
            p = paras[0]
            proto = copy.deepcopy(p.runs[0]._element)
            for r in list(p.runs):
                r._element.getparent().remove(r._element)
            for i, line in enumerate(lines):
                rel = copy.deepcopy(proto)
                p._p.append(rel)
                run = p.runs[-1]
                run.text = line
                if i < len(lines) - 1:
                    run.add_break()
        else:
            for p, line in zip(paras, lines):
                set_text(p, line)

    # ---------- primitives ----------
    def page_break(self):
        p = self.d.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, center=False):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_fmt(p.add_run(text), 18, True)
        return p

    def h2(self, text):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        run_fmt(p.add_run(text), 16, True)
        self.heads.append((2, text))

    def para(self, text, italic=False):
        p = self.d.add_paragraph(text)
        if italic:
            for r in p.runs:
                r.italic = True
        return p

    def bullets(self, items):
        for it in items:
            self.d.add_paragraph(it, style="List Bullet")

    def table(self, header, rows, widths, size=12):
        t = self.d.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            run_fmt(c.paragraphs[0].add_run(h), size, True)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].paragraphs[0].paragraph_format.first_line_indent = Cm(0)
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                run_fmt(cells[i].paragraphs[0].add_run(str(v)), size)
        fix_widths(t, widths)
        self.d.add_paragraph()
        return t

    def image(self, path, caption, width_cm):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        c = self.d.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.first_line_indent = Cm(0)
        run_fmt(c.add_run(caption), 14, None, True)

    # ---------- document ----------
    def build(self):
        d = self.d
        self.h1("Abstract").paragraph_format.page_break_before = True
        d.add_paragraph()
        for t in C.ABSTRACT:
            self.para(t)
        kp = self.para(C.KEYWORDS)
        for r in kp.runs:
            r.italic = True
        kp.add_run().add_break(WD_BREAK.PAGE)   # break inside the paragraph: no blank page when the abstract is full
        self.index()
        self.page_break()
        for n, (title, items) in enumerate(C.CH, 1):
            self.h1(f"{n}. {title}")
            self.heads.append((1, f"{n}. {title}"))
            for it in items:
                kind = it[0]
                if kind == "h":
                    self.h2(it[1])
                elif kind == "p":
                    self.para(it[1])
                elif kind == "b":
                    self.bullets(it[1])
                elif kind == "t":
                    self.table(it[1], it[2], it[3])
                elif kind == "img":
                    self.image(HERE / it[1], it[2], it[3])
                elif kind == "shot":
                    f = SHOTS / f"{it[1]}.png"
                    if not f.exists():
                        f = SHOTS / f"{it[1]}.jpg"
                    if f.exists():
                        self.image(f, it[2], 15.5)
                    else:
                        self.para(f"[Screenshot pending: {it[2]}]", italic=True)
                elif kind == "manual":
                    rows = json.loads(MANUAL.read_text()) if MANUAL.exists() else []
                    if rows:
                        self.para("Each test was done in the web application on the laptop with Qwen 2.5 7B, and the output was "
                                  "checked against the notes, the database or the expected safety behaviour.")
                        self.table(["ID", "Question / action", "Checked against", "Result"], rows, [1.4, 7.0, 5.0, 1.8])
                    else:
                        self.para("[Manual test results pending]", italic=True)
            self.page_break()
        n = len(C.CH) + 1
        self.h1(f"{n}. References")
        self.heads.append((1, f"{n}. References"))
        d.add_paragraph()
        for i, r in enumerate(C.REFS, 1):
            p = self.para(f"[{i}] {r}")
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        self.page_break()
        self.h1(f"{n + 1}. Appendix")
        self.heads.append((1, f"{n + 1}. Appendix"))
        self.h2("A.1 Project Files")
        self.table(["File", "Role"], C.FILES, [7.0, 8.0])
        self.h2("A.2 Running the Application")
        self.bullets(C.RUN)
        d.save(OUT_DOCX)

    def index(self):
        self.h1("INDEX", center=True)
        rows = []
        for n, (title, items) in enumerate(C.CH, 1):
            rows.append((str(n), title, True))
            rows += [("", it[1], False) for it in items if it[0] == "h"]
        n = len(C.CH) + 1
        rows += [(str(n), "References", True), (str(n + 1), "Appendix", True), ("", "A.1 Project Files", False),
                 ("", "A.2 Running the Application", False)]
        t = self.d.add_table(rows=1, cols=3)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(["SR. NO.", "CONTENT", "PAGE NO."]):
            c = t.rows[0].cells[i]
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
            run_fmt(c.paragraphs[0].add_run(h), 13, True)
        for sr, text, bold in rows:
            cells = t.add_row().cells
            key = text if not sr else f"{sr}. {text}"
            pg = self.pages.get(key, "")
            for i, v in enumerate([sr, text, str(pg)]):
                cp = cells[i].paragraphs[0]
                cp.paragraph_format.first_line_indent = Cm(0)
                cp.paragraph_format.space_after = Pt(1)
                cp.paragraph_format.space_before = Pt(1)
                cp.paragraph_format.line_spacing = 1.0
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 1 else WD_ALIGN_PARAGRAPH.CENTER
                run_fmt(cp.add_run(v), 12, bold)
        fix_widths(t, [2.0, 10.4, 2.6])


def to_pdf():
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(OUT_DOCX)],
                   check=True, capture_output=True, timeout=240)
    return HERE / (OUT_DOCX.stem + ".pdf")


def find_pages(pdf, heads):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    texts = []
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"], capture_output=True,
                           text=True).stdout
        texts.append(re.sub(r"\s+", " ", t))
    pages, start = {}, 4   # skip cover, abstract, index pages
    for level, h in heads:
        key = re.sub(r"\s+", " ", h)
        for i in range(start, n):
            if key in texts[i]:
                pages[h] = i + 1
                start = i
                break
    return pages, n


if __name__ == "__main__":
    b = Builder()
    b.build()
    pdf = to_pdf()
    pages, n = find_pages(pdf, b.heads)
    b2 = Builder(pages)
    b2.build()
    pdf = to_pdf()
    pages2, n2 = find_pages(pdf, b2.heads)
    print("pages", n2, "index stable:", pages == pages2)
    missing = [h for _, h in b2.heads if h not in pages2]
    print("missing headings:", missing)
