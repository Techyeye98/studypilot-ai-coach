from pathlib import Path

import streamlit as st

import ui
from common import status_chips
from core import audit, llm
from core.config import NOTES_DIR, RAG_BACKEND
from tools.pdf_tool import SUPPORTED
from tools.retriever import get_index


def page():
    idx = get_index()
    s = idx.stats()
    ui.head("Semantic memory · RAG", "Your notes are the <em>only</em> source of truth.",
            "Upload class notes or syllabus PDFs. They are split into chunks and indexed, and the Tutor and Quiz "
            "Master use only these. Each chunk keeps its file and page, so every answer can be checked.", status_chips())
    ui.stats([("folder", "Files", f"{len(s['files'])}", "in knowledge/notes", None),
              ("segment", "Chunks", f"{s['chunks']}", "about 900 characters each", None),
              ("topic", "Topics found", f"{s['topics']}", "from page headings", None),
              ("memory", "Search engine", s["backend"].upper(), "chroma = embeddings" if s["backend"] == "chroma"
               else "set RAG_BACKEND=chroma for embeddings", None)])
    c1, c2 = st.columns([1, 1.2], gap="large")
    with c1, ui.card("upload"):
        ui.title("upload_file", "Add notes", "PDF, Markdown or text. A new file is indexed automatically.")
        files = st.file_uploader("Notes", type=[x[1:] for x in SUPPORTED], accept_multiple_files=True,
                                 label_visibility="collapsed")
        if files and st.button("Save to library", type="primary", icon=":material/save:"):
            NOTES_DIR.mkdir(parents=True, exist_ok=True)
            for f in files:
                name = Path(f.name).name             # never write outside the notes folder
                (NOTES_DIR / name).write_bytes(f.getvalue())
                audit.log("notes_added", "memory", file=name, size=f.size)
            st.rerun()
        for name in s["files"]:
            c, b = st.columns([5, 1])
            c.markdown(f'<div class="row"><span class="kind">{ui.e(name.rsplit(".", 1)[-1])}</span><span class="t">{ui.e(name)}</span></div>',
                       unsafe_allow_html=True)
            if b.button("", icon=":material/delete:", key=f"del_{name}", help=f"Remove {name}"):
                (NOTES_DIR / name).unlink(missing_ok=True)
                audit.log("notes_removed", "memory", file=name)
                st.rerun()
    with c2, ui.card("search"):
        ui.title("search", "Test the retrieval", "See exactly what the Tutor would read for a question.")
        q = st.text_input("Question", "What are the three types of long-term memory?", label_visibility="collapsed")
        hits = idx.search(q, 4) if q else []
        if q and not hits:
            ui.alert("Nothing relevant in your notes. The Tutor would refuse to guess.", ic="search_off")
        for i, h in enumerate(hits, 1):
            st.markdown(f'<div class="row"><span class="kind">S{i} · {h["score"]:.2f}</span><span class="t">'
                        f'<b>{ui.e(h["topic"])}</b> · p.{h["page"]}<br><span class="m">{ui.e(h["text"][:220])}...</span>'
                        "</span></div>", unsafe_allow_html=True)
    ui.section("Topics in your notes", "The Planner builds the syllabus from these headings.")
    st.markdown("".join(f'<span class="chip" style="margin:3px">{ui.icon("bookmark")}{ui.e(t)}</span>'
                        for t in idx.topics()), unsafe_allow_html=True)
    ui.footer(llm.model_name() + f" · RAG {RAG_BACKEND}")
