# StudyPilot ko online kaise chalayein (Gemini free API + Streamlit Cloud)

Laptop pe app **Ollama (Qwen)** se chalta hai. Online server pe Ollama nahi chal sakta (GPU nahi hota), isliye online version **Gemini API** use karega. Code same rehta hai, sirf settings badalti hain.

---

## Step 1: Gemini API key lo (free)

1. https://aistudio.google.com kholo, Google account se login karo.
2. **Get API key** → **Create API key**. Key copy karo (`AIza...` se shuru hoti hai).
3. Key kisi ko mat bhejna, GitHub pe mat daalna.
4. AI Studio ke **Rate limits** page pe dekho kaunse Flash model pe free quota dikh raha hai. Default humne `gemini-2.5-flash` rakha hai. Agar wahan free quota na dikhe toh jo Flash / Flash-Lite model free dikh raha ho uska exact naam `GEMINI_MODEL` mein daal dena.

## Step 2: Pehle laptop pe Gemini test karo

Project folder ki `.env` file (Notepad mein kholo) mein yeh lines badlo:

```
LLM_PROVIDER=gemini
GOOGLE_API_KEY=AIza...tumhari key...
GEMINI_MODEL=gemini-2.5-flash
```

Phir Streamlit restart karo (Ctrl+C, `python -m streamlit run app/streamlit_app.py`). Upar chip mein `gemini · gemini-2.5-flash` dikhna chahiye. Ek Ask Tutor question aur ek Autopilot session chala ke dekh lo.

Wapas Ollama pe jaana ho toh bas `LLM_PROVIDER=ollama` kar do.

> Ek autopilot session mein lagbhag 5-8 LLM calls hoti hain, Ask Tutor mein 2-4. Thode tests ke liye free quota kaafi hai.

## Step 3: Code GitHub pe daalo

1. github.com pe account banao (agar nahi hai) aur ek **naya repository** banao, jaise `studypilot-ai603` (Private bhi chalega).
2. **GitHub Desktop** install karo (sabse aasaan): File → Add local repository → `AI-603 Study Coach Agent` folder chuno → "create a repository" → Publish.
3. `.gitignore` already hai, toh `.env`, database aur logs upload **nahi** honge. Upload se pehle check karo ki list mein `.env` nahi hai.

Zaroori cheezein jo upload honi chahiye: `app/`, `agents/`, `core/`, `memory/memory_manager.py`, `tools/`, `knowledge/notes/AI603_Agentic_AI_Notes.pdf`, `.streamlit/config.toml`, `requirements.txt`.

## Step 4: Streamlit Community Cloud pe deploy (free)

1. https://share.streamlit.io kholo, GitHub se login karo.
2. **Create app** → **Deploy a public app from GitHub**.
3. Repository: tumhara repo, Branch: `main`, Main file path: `app/streamlit_app.py`.
4. **Advanced settings** → **Secrets** box mein yeh paste karo:

```
LLM_PROVIDER = "gemini"
GOOGLE_API_KEY = "AIza...tumhari key..."
GEMINI_MODEL = "gemini-2.5-flash"
```

5. **Deploy**. 2-4 minute mein link milega jaise `https://studypilot-ai603.streamlit.app`.

App ka code Secrets ko khud `.env` jaisa padh leta hai (`core/config.py`), kuch aur badalna nahi hai.

## Online version ke baare mein dhyan rakho

- **Memory reset ho sakti hai:** free server sota hai / restart hota hai toh `coach.db` (quiz history) khaali ho jaati hai. Demo ke liye theek hai. Progress page pe "Load demo history" button hai.
- **Sab users ek hi memory share karte hain** (single-student app hai). Link sirf teacher/friends ko do.
- **App so jaata hai:** kuch din use na ho toh "wake up" button dabana padta hai, 30-60 sec lagte hain. Viva se pehle ek baar khol lena.
- **Chroma online nahi:** online pe TF-IDF search hi chalega (default). Chroma ke liye Ollama embeddings chahiye.
- **API key safe:** key sirf Secrets mein, kabhi code ya GitHub pe nahi.

## Viva mein kya bolna hai

> "Locally the app uses Qwen 2.5 7B through Ollama for privacy and zero cost. For the online demo the same code switches to the Gemini API through one setting, LLM_PROVIDER, and is hosted on Streamlit Community Cloud. The API key is kept in Streamlit secrets, not in the code."

Recommendation: viva mein **main demo laptop pe Ollama** se do (internet ki tension nahi), online link backup ke liye rakho.
