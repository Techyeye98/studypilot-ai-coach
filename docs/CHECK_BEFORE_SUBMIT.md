# AI-603 StudyPilot: submit karne se pehle check karo

Yeh cheezein maine assume ki hain ya Sem 5 report se copy ki hain. Ek baar verify kar lo.

## Cover page / naam
- Team names aur roll no: **Namya Mehta (3143)**, **Fravash Gulestan (3120)**. Sahi naam, roll no aur 3rd member (agar hai) daal do.
- Guide: **Dr. Nitesh Patel**. Is subject ka guide alag ho toh badlo.
- Cover pe "(AUTONOMOUS & AGI, AI-603)" aur "SEMESTER VI", "YEAR 2026-27" likha hai.
- College logos, society ka naam, footer "SASCMA English Medium College, Surat" Sem 5 report se copy hai.

## Report content
- Hardware table (ch. 3.3) mein Hemin ke laptop ke specs hain (i5-13450HX, 16 GB, RTX 4050, Windows 11). Demo kisi aur laptop pe ho toh badlo.
- Python version "3.13" likha hai. Laptop pe `python --version` check karo.
- Sample notes (12 AI-603 topics) project ke liye likhe gaye hain, university ke official notes nahi hain.
- Tele-MANAS helpline 14416 (Govt. of India) safety rule mein hai.
- Groq model `openai/gpt-oss-120b` sirf optional cloud option hai, test nahi kiya.
- References (ch. 10) real papers/docs hain, phir bhi guide ka preferred format check kar lo.
- Index, List of Figures aur List of Tables ke page numbers PDF se match karte hain. Word mein .docx kholo toh 1-2 page shift ho sakta hai, isliye print/submit ke liye PDF use karo.
- Screenshots: home, plan, autopilot, tutor, progress 12 Dec 2026 ke live test ke hain (Qwen 2.5 7B). Notes, Ask Tutor (blocked) aur Safety ke screenshots naye hain (model pe depend nahi karte).
- Best hai ki submit se pehle laptop pe sab screenshots dobara le lo (Ollama chalu karke): `python docs/build/take_screenshots.py`, phir slides aur report dobara banao (steps `docs/build/README.md` mein).

## Viva ke liye yaad rakho
- Model train nahi kiya: pre-trained Qwen 2.5 7B + RAG (notes) + memory (SQLite).
- Live test mein 6 bugs mile aur fix kiye (report 7.4 mein likha hai).
- Tests chalane ke liye: `python -m pytest` (27 pass hone chahiye).
