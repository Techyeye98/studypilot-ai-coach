# AI-603 StudyPilot (Autonomous Study Coach): Folder Guide

| Folder / File | Kya hai |
| --- | --- |
| `app/streamlit_app.py` | App start yahi se: `python -m streamlit run app/streamlit_app.py` (top menu wale 7 pages) |
| `app/ui.py` | Design system: colours, fonts, cards, timeline (saare pages yahi use karte hain) |
| `app/views/` | Har page ki file: Today, Study Plan, Autopilot, Ask Tutor, Progress, Notes, Safety & Log |
| `core/graph.py` | **Autonomous loop (LangGraph)**: guard → plan → teach → critique (retry) → quiz → [tum answer do] → grade → reflect → replan |
| `core/llm.py` | LLM switch (ollama / groq / gemini) `.env` se |
| `core/tools.py` | Tools jo agents use karte hain (search_notes, days_left, topic_mastery, save_lesson...). Har agent ki allow-list hai, har call log hota hai |
| `core/config.py` | Settings: max loop steps (14), critic min score (7), folders |
| `core/audit.py` | Audit log `logs/audit.jsonl` |
| `agents/planner.py` | Goal → day-wise plan, weak topics pehle, spaced revision, mock test; quiz ke baad re-plan |
| `agents/tutor.py` | Notes se padhata hai (RAG), har point pe [S1] source; notes me nahi to mana kar deta hai |
| `agents/critic.py` | Tutor ka answer score karta hai (LLM judge + grounding check); 7 se kam → rewrite. Quiz ke baad lesson likhta hai |
| `agents/quiz.py` | Notes se MCQ banata hai, validate karta hai, grade karta hai. LLM band ho to notes se fill-in-the-blank |
| `agents/safety.py` | Harm / cheating / prompt-injection block, stress pe wellbeing note, loop step limit, PII hide |
| `memory/memory_manager.py` | SQLite memory: quiz attempts, lessons (reflections), plan versions. `memory/coach.db` apne aap banega |
| `tools/pdf_tool.py` | PDF/MD/TXT padhke chunks banata hai (file + page yaad rakhta hai) |
| `tools/retriever.py` | Notes search: TF-IDF (default) ya Chroma + nomic-embed-text |
| `tools/make_sample_notes.py` | Sample notes PDF banata hai `knowledge/sample_src/ai603_notes.md` se |
| `knowledge/notes/` | Notes yaha. Sample `AI603_Agentic_AI_Notes.pdf` (12 topics) already hai |
| `tests/` | 27 pytest tests (fake LLM, Ollama ki zarurat nahi) |
| `docs/` | Report, PPT, screenshots, viva Q&A. `docs/build/` mein inko banane wali scripts |
