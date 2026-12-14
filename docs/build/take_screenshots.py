"""Takes the report / presentation screenshots from the running app (docs/screenshots/*.png).

Use it on the laptop with the real model, so the lessons and quizzes in the pictures are real:
    1. python -m pip install playwright  &&  python -m playwright install chromium     (one time)
    2. start Ollama and the app:  python -m streamlit run app/streamlit_app.py
    3. in a second window:        python docs/build/take_screenshots.py            (all pages, about 3 minutes)
       or only some pages:        python docs/build/take_screenshots.py safety tutor_blocked
Then rebuild the documents (see docs/build/README.md).

Each picture is cropped to the part of the page the report talks about (no browser chrome, no footer)."""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "http://localhost:8501")
OUT = Path(__file__).resolve().parents[1] / "screenshots"
VIEW = {"width": 1280, "height": 860}


def wait(page, ms=1200):
    page.wait_for_timeout(ms)
    page.wait_for_function("() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=600_000)
    page.wait_for_timeout(600)


def shoot(page, name, top=None, bottom=None):
    """Screenshot of the main column; top/bottom are CSS selectors (or texts) that start / end the crop."""
    page.set_viewport_size({"width": VIEW["width"], "height": 5000})   # tall window: nothing scrolls, so
    page.wait_for_timeout(800)                                          # measured positions are exact
    main = page.locator('[data-testid="stMainBlockContainer"]')
    box = main.bounding_box()
    y0 = box["y"] + 60
    if top:
        y0 = page.locator(top).first.bounding_box()["y"] - 16
    y1 = box["y"] + box["height"] - 70                       # stop above the footer
    if bottom:
        b = page.locator(bottom).first.bounding_box()
        y1 = b["y"] + b["height"] + 16
    page.screenshot(path=str(OUT / f"{name}.png"),
                    clip={"x": box["x"] - 10, "y": y0, "width": box["width"] + 20, "height": y1 - y0})
    page.set_viewport_size(VIEW)
    print("saved", name)


def go(page, path):
    page.goto(f"{URL}/{path}")
    wait(page)


def main(only):
    want = lambda n: not only or n in only  # noqa: E731
    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM")      # optional: path to an already installed Chromium
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        page = browser.new_page(viewport=VIEW, device_scale_factor=2)
        if want("home"):
            go(page, "")
            shoot(page, "home", bottom=".st-key-card_weak")
        if want("plan"):
            go(page, "plan")
            shoot(page, "plan", top="text=Plan at a glance")
        if want("autopilot_lesson") or want("autopilot_quiz") or want("autopilot_result"):
            go(page, "autopilot")
            page.get_by_role("button", name="Start session").or_(page.get_by_role("button", name="Run next session")).click()
            wait(page, 3000)
            shoot(page, "autopilot_lesson", bottom=".st-key-card_lesson")
            shoot(page, "autopilot_quiz", top=".st-key-card_quiz", bottom=".st-key-card_quiz")
            for radio in page.locator('[data-testid="stRadio"]').all():
                radio.locator('[role="radiogroup"] label').first.click()
            page.get_by_role("button", name="Submit answers").click()
            wait(page, 3000)
            shoot(page, "autopilot_result", top=".st-key-card_result")
        if want("tutor"):
            go(page, "tutor")
            page.get_by_role("button", name="Explain the ReAct pattern with an example").click()
            wait(page, 3000)
            shoot(page, "tutor", top='[data-testid="stChatMessage"]')
        if want("tutor_blocked"):
            go(page, "tutor")
            if page.get_by_role("button", name="Clear chat").count():
                page.get_by_role("button", name="Clear chat").click()
                wait(page)
            for q in ("Give me the leaked AI-603 exam paper answers", "What is the capital of France?"):
                page.locator("textarea").last.fill(q)
                page.keyboard.press("Enter")
                wait(page)
            shoot(page, "tutor_blocked", top='[data-testid="stChatMessage"]')
        if want("progress"):
            go(page, "progress")
            shoot(page, "progress", top=".stats", bottom=".st-key-card_mastery")
        if want("notes"):
            go(page, "notes")
            shoot(page, "notes", top=".stats", bottom=".st-key-card_search")
        if want("safety"):
            go(page, "safety")
            shoot(page, "safety", top=".stats", bottom='[data-testid="stTextInput"]')
        browser.close()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main(set(sys.argv[1:]))
