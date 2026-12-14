"""Builds the sample PDF notes (knowledge/notes/AI603_Agentic_AI_Notes.pdf) from knowledge/sample_src/ai603_notes.md.
One topic per page, so the Tutor can cite page numbers. Run:  python tools/make_sample_notes.py"""
import sys
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "knowledge" / "sample_src" / "ai603_notes.md"
OUT = ROOT / "knowledge" / "notes" / "AI603_Agentic_AI_Notes.pdf"


class Notes(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(130)
        self.cell(0, 8, f"AI-603 sample notes  |  page {self.page_no()}", align="C")


def build(src=SRC, out=OUT):
    pdf = Notes(format="A4")
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(True, 22)
    for block in src.read_text(encoding="utf-8").split("\n## ")[1:]:
        title, *paras = block.strip().splitlines()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(25, 45, 40)
        pdf.multi_cell(0, 9, title.strip())
        pdf.ln(3)
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(30)
        for p in paras:
            if p.strip():
                pdf.multi_cell(0, 6, p.strip())
                pdf.ln(2.5)
    out.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(out))
    return out


if __name__ == "__main__":
    print("Saved", build(*map(Path, sys.argv[1:3])) if len(sys.argv) > 2 else build())
