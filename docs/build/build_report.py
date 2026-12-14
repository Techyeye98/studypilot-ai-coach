"""Builds docs/AI603_StudyPilot_Report.docx and .pdf from content.py and the college report template.

Run from the project folder:  python docs/build/build_report.py
Needs: python-docx, Pillow, LibreOffice (soffice) and poppler (pdfinfo, pdftotext) on the PATH.

It builds twice: the first PDF tells on which page every heading, figure and table landed, and the second build
writes those page numbers into the INDEX and the lists of figures and tables.
Names can be changed without editing the file:  set MEMBERS=[["NAME ONE","Roll"],["NAME TWO","Roll"]]   set GUIDE=(NAME)
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent              # docs/build
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402

TEMPLATE = HERE / "assets" / "report_template.docx"
SHOTS = ROOT / "docs" / "screenshots"
OUT_DOCX = ROOT / "docs" / "AI603_StudyPilot_Report.docx"
OUT_PDF = OUT_DOCX.with_suffix(".pdf")
MEMBERS = json.loads(os.environ.get("MEMBERS", '[["NAMYA MEHTA", "3143"], ["FRAVASH GULESTAN", "3120"]]'))
GUIDE = os.environ.get("GUIDE", "(DR. NITESH PATEL)")
MANUAL = HERE / "manual_tests.json"
REF = re.compile(r"\{(fig|tab):(\w+)\}")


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
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.bold = bold
    if italic is not None:
        r.italic = italic


def mark_size(p, size):
    """Font size of the paragraph mark, which sets the height of an empty paragraph."""
    pPr = p._p.get_or_add_pPr()
    rPr = pPr.find(qn("w:rPr"))
    if rPr is None:
        rPr = pPr.makeelement(qn("w:rPr"), {})
        pPr.append(rPr)
    sz = rPr.makeelement(qn("w:sz"), {qn("w:val"): str(size * 2)})
    rPr.append(sz)


def fix_widths(t, widths, header_repeat=True):
    """Word/LibreOffice ignore cell widths unless the grid and a fixed layout are set too."""
    t.autofit = False
    for i, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(trPr.makeelement(qn("w:cantSplit"), {}))          # never split a row across two pages
        if i == 0 and header_repeat:
            trPr.append(trPr.makeelement(qn("w:tblHeader"), {}))      # repeat the header row on the next page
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


def number_items():
    """Figure and table numbers in order of appearance, and a check that each one is referenced in the text."""
    figs, tabs, text = {}, {}, []
    for _, items in C.CH:
        for it in items:
            if it[0] in ("img", "shot"):
                figs[it[1]] = (len(figs) + 1, it[3] if it[0] == "img" else it[2])
            elif it[0] in ("t", "manual"):
                tabs[it[1]] = (len(tabs) + 1, it[2])
            elif it[0] == "p":
                text.append(it[1])
    used = set(REF.findall(" ".join(text)))
    missing = [f"fig:{k}" for k in figs if ("fig", k) not in used] + [f"tab:{k}" for k in tabs if ("tab", k) not in used]
    unknown = [f"{a}:{b}" for a, b in used if b not in (figs if a == "fig" else tabs)]
    assert not missing and not unknown, f"not referenced: {missing}  unknown references: {unknown}"
    tabs["files"] = (len(tabs) + 1, "Main project files")      # appendix table, listed but not referenced
    return figs, tabs


def shot_file(key):
    for ext in (".png", ".jpg"):
        if (SHOTS / f"{key}{ext}").exists():
            return SHOTS / f"{key}{ext}"
    raise FileNotFoundError(f"screenshot {key} missing in {SHOTS} (see docs/build/take_screenshots.py)")


class Builder:
    def __init__(self, pages=None):
        self.d = docx.Document(str(TEMPLATE))
        self.pages = pages or {}
        self.figs, self.tabs = number_items()
        self.marks = []    # texts whose page number is looked up in the PDF, in document order
        self.cover()
        sec = self.d.sections[0]
        sec.different_first_page_header_footer = True     # no header or page number on the cover
        for p in sec.header.paragraphs:
            if p.text.strip():
                set_text(p, C.HEADER)

    def ref(self, text):
        return REF.sub(lambda m: (f"Figure {self.figs[m.group(2)][0]}" if m.group(1) == "fig"
                                  else f"Table {self.tabs[m.group(2)][0]}"), text)

    # ---------- cover ----------
    def cover(self):
        P = self.d.paragraphs
        set_text(P[0], "TYBCA [AI] - SEM 6")
        set_text(P[5], C.TITLE)
        set_text(P[6], C.SUBTITLE)
        set_text(P[9], "(AUTONOMOUS SYSTEMS & AGI, AI-603)")
        set_text(P[10], "(SEMESTER VI)")
        t = self.d.tables[0]
        set_text(t.rows[1].cells[0].paragraphs[0], GUIDE)
        cell = t.rows[1].cells[1]
        paras = cell.paragraphs
        lines = [f"{n} :- {r}" for n, r in MEMBERS]
        if len(paras) == 1:
            p = paras[0]
            proto = copy.deepcopy(p.runs[0]._element)
            for r in list(p.runs):
                r._element.getparent().remove(r._element)
            for i, line in enumerate(lines):
                p._p.append(copy.deepcopy(proto))
                run = p.runs[-1]
                run.text = line
                if i < len(lines) - 1:
                    run.add_break()
        else:
            for p, line in zip(paras, lines):
                set_text(p, line)

    # ---------- primitives ----------
    def h1(self, text, center=False, mark=True, new_page=False):
        """new_page starts the heading on a new page (page_break_before, so no empty page after a full one)."""
        p = self.d.add_paragraph()
        p.paragraph_format.page_break_before = new_page
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_fmt(p.add_run(text), 18, True)
        if mark:
            self.marks.append(text)
        return p

    def h2(self, text):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        run_fmt(p.add_run(text), 16, True)
        self.marks.append(text)

    def para(self, text, italic=False):
        p = self.d.add_paragraph(self.ref(text))
        if italic:
            for r in p.runs:
                r.italic = True
        return p

    def bullets(self, items):
        for it in items:
            self.d.add_paragraph(self.ref(it), style="List Bullet")

    def caption(self, text, above=False):
        c = self.d.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.first_line_indent = Cm(0)
        c.paragraph_format.keep_with_next = above
        c.paragraph_format.space_before = Pt(6) if above else Pt(2)
        c.paragraph_format.space_after = Pt(4) if above else Pt(10)
        run_fmt(c.add_run(text), 12, True if above else None, not above)
        self.marks.append(text)

    def table(self, key, cap, header, rows, widths, size=12):
        n = self.tabs[key][0]
        self.caption(f"Table {n}: {cap}", above=True)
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

    def image(self, key, path, width_cm, max_h_cm=17.0):
        from PIL import Image
        iw, ih = Image.open(path).size
        width_cm = min(width_cm, max_h_cm * iw / ih)     # tall pictures are limited by height, not width
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        n, cap = self.figs[key]
        self.caption(f"Figure {n}: {cap}")

    # ---------- document ----------
    def build(self):
        d = self.d
        self.h1("Abstract", mark=False).paragraph_format.page_break_before = True
        d.add_paragraph()
        for t in C.ABSTRACT:
            self.para(t)
        kp = self.para(C.KEYWORDS)
        for r in kp.runs:
            r.italic = True
        kp.add_run().add_break(WD_BREAK.PAGE)   # break inside the paragraph: no blank page when the abstract is full
        self.index()
        self.lists()
        self.marks.append("@body")
        for n, (title, items) in enumerate(C.CH, 1):
            self.h1(f"{n}. {title}", new_page=True)
            for it in items:
                kind = it[0]
                if kind == "h":
                    self.h2(it[1])
                elif kind == "p":
                    self.para(it[1])
                elif kind == "b":
                    self.bullets(it[1])
                elif kind == "t":
                    self.table(*it[1:])
                elif kind == "img":
                    self.image(it[1], HERE / it[2], it[4])
                elif kind == "shot":
                    self.image(it[1], shot_file(it[1]), 15.0, 9.0)
                elif kind == "manual":
                    rows = json.loads(MANUAL.read_text(encoding="utf-8"))
                    self.table(it[1], it[2], ["ID", "Question / action", "Checked against", "Result"], rows,
                               [1.4, 7.0, 5.0, 1.8])
        n = len(C.CH) + 1
        self.h1(f"{n}. References", new_page=True)
        d.add_paragraph()
        for i, r in enumerate(C.REFS, 1):
            p = self.para(f"[{i}] {r}")
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        self.h1(f"{n + 1}. Appendix", new_page=True)
        self.h2("A.1 Project Files")
        self.table("files", "Main project files", ["File", "Role"], C.FILES, [7.0, 8.0])
        self.h2("A.2 Running the Application")
        self.bullets(C.RUN)
        self.meta()
        d.save(OUT_DOCX)

    def meta(self):
        cp = self.d.core_properties
        cp.author = cp.last_modified_by = ", ".join(n.title() for n, _ in MEMBERS)
        cp.title = "StudyPilot: Autonomous Multi-Agent Study Coach"
        cp.subject = "AI-603 Autonomous Systems & AGI project report, TYBCA (AI) Sem 6"
        cp.keywords = cp.comments = cp.category = ""
        cp.revision = 1

    def index_table(self, header, rows, widths):
        t = self.d.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
            run_fmt(c.paragraphs[0].add_run(h), 12, True)
        for vals, bold in rows:
            cells = t.add_row().cells
            for i, v in enumerate(vals):
                cp = cells[i].paragraphs[0]
                pf = cp.paragraph_format
                pf.first_line_indent = Cm(0); pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.0
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 1 else WD_ALIGN_PARAGRAPH.CENTER
                mark_size(cp, 11)                      # empty cells would otherwise be one 16 pt line high
                run_fmt(cp.add_run(v), 11, bold)
        fix_widths(t, widths)

    def index(self):
        self.h1("INDEX", center=True, mark=False)
        rows = []
        for n, (title, items) in enumerate(C.CH, 1):
            rows.append(((str(n), title, str(self.pages.get(f"{n}. {title}", ""))), True))
            rows += [(("", it[1], str(self.pages.get(it[1], ""))), False) for it in items if it[0] == "h"]
        n = len(C.CH) + 1
        for sr, t, key, bold in [(str(n), "References", f"{n}. References", True),
                                 (str(n + 1), "Appendix", f"{n + 1}. Appendix", True),
                                 ("", "A.1 Project Files", "A.1 Project Files", False),
                                 ("", "A.2 Running the Application", "A.2 Running the Application", False)]:
            rows.append(((sr, t, str(self.pages.get(key, ""))), bold))
        self.index_table(["SR. NO.", "CONTENT", "PAGE NO."], rows, [2.0, 10.6, 2.4])

    def lists(self):
        self.h1("LIST OF FIGURES", center=True, mark=False, new_page=True)
        rows = [((str(n), cap, str(self.pages.get(f"Figure {n}: {cap}", ""))), False) for n, cap in self.figs.values()]
        self.index_table(["FIG. NO.", "TITLE", "PAGE NO."], rows, [2.0, 10.6, 2.4])
        self.d.add_paragraph()
        self.h1("LIST OF TABLES", center=True, mark=False)
        rows = [((str(n), cap, str(self.pages.get(f"Table {n}: {cap}", ""))), False) for n, cap in self.tabs.values()]
        self.index_table(["TABLE NO.", "TITLE", "PAGE NO."], rows, [2.0, 10.6, 2.4])


def to_pdf(outdir):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(OUT_DOCX)],
                   check=True, capture_output=True, timeout=300)
    return Path(outdir) / (OUT_DOCX.stem + ".pdf")


def find_pages(pdf, marks):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                         text=True).stdout).group(1))
    texts = [re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"],
                                                capture_output=True, text=True).stdout) for i in range(1, n + 1)]
    lists_end = max(i for i, t in enumerate(texts) if "LIST OF TABLES" in t)
    pages, start = {}, lists_end + 1          # body starts after the lists; marks are in document order
    for m in marks:
        if m == "@body":
            continue
        key = re.sub(r"\s+", " ", m)
        for i in range(start, n):
            if key in texts[i]:
                pages[m] = i + 1                  # the cover is page 1 (number hidden), so PDF page = printed page
                start = i
                break
    return pages, n


if __name__ == "__main__":
    if not shutil.which("soffice") or not shutil.which("pdftotext"):
        sys.exit("Needs LibreOffice (soffice) and poppler (pdftotext, pdfinfo) on the PATH.")
    tmp = Path(tempfile.mkdtemp())
    b = Builder()
    b.build()
    pages, _ = find_pages(to_pdf(tmp), b.marks)
    b2 = Builder(pages)
    b2.build()
    pdf = to_pdf(tmp)
    pages2, n = find_pages(pdf, b2.marks)
    shutil.copy(pdf, OUT_PDF)
    shutil.rmtree(tmp, ignore_errors=True)
    missing = [m for m in b2.marks if m != "@body" and m not in pages2]
    print(f"saved {OUT_DOCX.relative_to(ROOT)} and .pdf: {n} pages, page numbers stable: {pages == pages2}")
    print("not found in the PDF:", missing or "none")
