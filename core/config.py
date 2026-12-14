"""All settings in one place. Values can be changed from .env without touching code."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
try:  # online (Streamlit Cloud): keys typed in the app's Secrets box work the same as .env
    import streamlit as st
    for _k, _v in st.secrets.items():
        if isinstance(_v, (str, int, float, bool)):
            os.environ.setdefault(_k, str(_v))
except Exception:  # no secrets file locally, or streamlit not installed (tests)
    pass

MAX_LOOP_STEPS = int(os.getenv("MAX_LOOP_STEPS", 14))      # safety: hard stop for the autonomous loop
CRITIC_MIN_SCORE = int(os.getenv("CRITIC_MIN_SCORE", 7))   # below this the Tutor must rewrite its answer
MAX_TUTOR_RETRIES = int(os.getenv("MAX_TUTOR_RETRIES", 2))  # how many rewrites the Critic may ask for
MAX_HOURS_PER_DAY = 8                                       # wellbeing cap used by the Planner
RAG_BACKEND = os.getenv("RAG_BACKEND", "tfidf").lower()     # tfidf (no setup) | chroma (needs nomic-embed-text)
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
ALLOW_WEB_SEARCH = os.getenv("ALLOW_WEB_SEARCH", "false").lower() == "true"

NOTES_DIR = ROOT / "knowledge" / "notes"
CHROMA_DIR = ROOT / "knowledge" / "chroma_db"
EPISODIC_DB = Path(os.getenv("COACH_DB", ROOT / "memory" / "coach.db"))
AUDIT_LOG = Path(os.getenv("AUDIT_LOG", ROOT / "logs" / "audit.jsonl"))
