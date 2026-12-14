# StudyPilot: Autonomous Study Coach (AI-603)

AGI-inspired autonomous multi-agent system. Give a study goal and exam date; six agents (Planner, Tutor,
Critic, Quiz Master, Memory, Safety Guard) plan the syllabus, teach from your notes with page citations (RAG),
check their own answers (self-reflection), quiz you, remember weak topics and re-plan by themselves.
Loop: Goal -> Plan -> Execute -> Reflect, built with LangGraph. Runs locally with Ollama.

## Setup (Windows, CMD in this folder)
1. `python -m pip install -r requirements.txt`
2. `ollama pull qwen2.5:7b`  (optional for Chroma: `ollama pull nomic-embed-text`)
3. `copy .env.example .env`
4. `python -m streamlit run app/streamlit_app.py`
5. Tests: `python -m pytest`  (21 tests, no Ollama needed)

Sample notes (AI-603 syllabus, 12 topics) are already in `knowledge/notes/`. Add your own PDFs on the Notes page.
