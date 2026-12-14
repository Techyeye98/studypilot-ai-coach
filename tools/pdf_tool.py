"""Reads the student's notes (PDF, .md, .txt) and cuts them into small chunks for RAG.
Each chunk remembers its file, page and topic, so answers can cite "file p.3"."""
import re
from pathlib import Path

from pypdf import PdfReader

SUPPORTED = {".pdf", ".md", ".txt"}


def _clean(text: str) -> str:
    text = re.sub(r"-\n(\w)", r"\1", text)           # join words split by a line-break hyphen
    return re.sub(r"[ \t]+", " ", text).strip()


def _pages(path: Path):
    """Yield (page_no, text) for any supported file. For .md/.txt every '## ' section counts as a page."""
    if path.suffix.lower() == ".pdf":
        for i, page in enumerate(PdfReader(str(path)).pages, 1):
            lines = (page.extract_text() or "").strip().splitlines()
            if lines and len(lines[-1]) < 60 and re.search(r"page\s*\d+|^\s*\d+\s*$", lines[-1], re.I):
                lines = lines[:-1]                  # drop the page-number footer
            yield i, _clean("\n".join(lines))
    else:
        parts = re.split(r"\n(?=## )", path.read_text(encoding="utf-8", errors="ignore"))
        for i, part in enumerate(parts, 1):
            yield i, _clean(part.replace("## ", "").lstrip("# "))


def _topic(text: str, fallback: str) -> str:
    """First short line of a page is treated as its heading (works for most class notes)."""
    first = text.split("\n", 1)[0].strip()
    if 3 <= len(first) <= 80 and not first.endswith((".", ",", ":")):
        return first
    return fallback


def chunk_text(text: str, size: int = 900) -> list:
    """Sentence-based chunks of about `size` characters; the last sentence is repeated as overlap."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.replace("\n", " ")) if s.strip()]
    chunks, cur = [], []
    for s in sentences:
        if cur and sum(map(len, cur)) + len(s) > size:
            chunks.append(" ".join(cur))
            cur = cur[-1:] if len(cur[-1]) < 300 else []
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def load_notes(folder) -> list:
    chunks = []
    for path in sorted(Path(folder).glob("*")):
        if path.suffix.lower() not in SUPPORTED:
            continue
        topic = path.stem.replace("_", " ")
        for page, text in _pages(path):
            if len(text) < 40:
                continue
            topic = _topic(text, topic)
            body = text.split("\n", 1)[1] if text.startswith(topic) and "\n" in text else text
            for i, c in enumerate(chunk_text(body)):
                chunks.append({"id": f"{path.name}:{page}:{i}", "source": path.name, "page": page,
                               "topic": topic, "text": c})
    return chunks
