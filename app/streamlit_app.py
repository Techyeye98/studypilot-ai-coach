"""StudyPilot - Autonomous Study Coach (AI-603).   Run:  python -m streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st  # noqa: E402

import ui  # noqa: E402
from views import autopilot, home, library, plan, progress, safety_log, tutor_chat  # noqa: E402

st.set_page_config(page_title="StudyPilot · Autonomous Study Coach", page_icon=":material/school:", layout="wide")
ui.setup()
st.logo(str(Path(__file__).parent / "assets" / "logo.svg"), size="large")

PAGES = {
    "home": st.Page(home.page, title="Today", icon=":material/wb_sunny:", url_path="today", default=True),
    "plan": st.Page(plan.page, title="Study Plan", icon=":material/calendar_month:", url_path="plan"),
    "autopilot": st.Page(autopilot.page, title="Autopilot", icon=":material/autorenew:", url_path="autopilot"),
    "tutor": st.Page(tutor_chat.page, title="Ask Tutor", icon=":material/forum:", url_path="tutor"),
    "progress": st.Page(progress.page, title="Progress", icon=":material/insights:", url_path="progress"),
    "library": st.Page(library.page, title="Notes", icon=":material/menu_book:", url_path="notes"),
    "safety": st.Page(safety_log.page, title="Safety & Log", icon=":material/shield:", url_path="safety"),
}
st.session_state["pages"] = PAGES
st.navigation(list(PAGES.values()), position="top").run()
