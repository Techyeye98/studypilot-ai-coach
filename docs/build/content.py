# Report content for AI-603 StudyPilot: Autonomous Study Coach.  Each chapter: (title, [items])
# item types: ("p", text) | ("h", text) | ("b", [bullets]) | ("t", header, rows, widths) | ("img", file, caption, width)
#             ("shot", key, caption) | ("manual", None)
import json
from pathlib import Path

LIVE = json.loads((Path(__file__).parent / "live.json").read_text()) if (Path(__file__).parent / "live.json").exists() else {}

TITLE = "STUDYPILOT"
SUBTITLE = "(Autonomous Multi-Agent Study Coach)"
HEADER = "StudyPilot: Autonomous Study Coach"

ABSTRACT = [
    "Students preparing for semester exams usually know their goal but not how to reach it: which topic to study "
    "first, how much time to give each one, and which concepts they still do not understand. General chatbots can "
    "explain a topic, but they do not plan, do not test the student, forget everything after the chat and may invent "
    "facts that are not in the syllabus.",
    "StudyPilot is an autonomous, AGI-inspired multi-agent system that acts as a personal study coach. The student "
    "gives one goal and an exam date. Six cooperating agents then run a Goal, Plan, Execute and Reflect loop on their "
    "own: a Planner breaks the goal into a day-wise study plan with spaced revision; a Tutor teaches each topic only "
    "from the student's own notes using Retrieval-Augmented Generation (RAG) and cites the page of every fact; a "
    "Critic scores each lesson and makes the Tutor rewrite weak answers (self-reflection); a Quiz Master tests the "
    "student with multiple-choice questions; a Memory component stores every attempt and every lesson learned across "
    "days; and a Safety Guard blocks harmful, cheating and prompt-injection requests, watches the student's wellbeing "
    "and stops the loop after a fixed number of steps.",
    "The loop is implemented as a LangGraph state graph that pauses for the student's quiz answers "
    "(human-in-the-loop) and then reflects and re-plans by itself. The system runs fully on a student laptop with the "
    "open-source Qwen 2.5 7B model through Ollama, with optional cloud models. It was verified with 22 automated "
    "tests and live tests on the laptop with the real model.",
]
KEYWORDS = ("Keywords: Autonomous Agents, Multi-Agent System, LangGraph, Self-Reflection, Agent Memory, Tool Use, "
            "RAG, AI Safety, AGI, Ollama, Streamlit.")

CH = []
CH.append(("Introduction", [
    ("h", "1.1 Background"),
    ("p", "Large Language Models (LLMs) can explain almost any topic, but on their own they are reactive: they answer "
          "one message and wait. Agentic AI turns an LLM into the reasoning engine of an agent that can set sub-goals, "
          "use tools, remember results and correct itself. When several such agents with clear roles work together, "
          "the system can complete long tasks with little human help. This move from single answers to autonomous, "
          "goal-driven behaviour is one of the main steps discussed on the path toward Artificial General Intelligence "
          "(AGI)."),
    ("p", "Exam preparation is a good real problem for an autonomous agent. It has a clear goal (be ready by a date), "
          "it needs planning, teaching, testing and adapting over many days, and success can be measured with quiz "
          "scores. It also has real risks: wrong facts, academic dishonesty and student stress, so safety and ethics "
          "must be part of the design."),
    ("h", "1.2 Problem Statement"),
    ("p", "Students face four problems. First, planning: they do not know how to split a syllabus into daily work, so "
          "they often study in the order of the book and run out of time. Second, feedback: they read notes but rarely "
          "test themselves, so weak topics stay hidden until the exam. Third, memory: chatbots forget the student after "
          "each session and cannot follow progress over days. Fourth, trust: chatbots may give confident answers that "
          "are not in the syllabus, and they may help with cheating or push unhealthy study hours."),
    ("h", "1.3 Objectives"),
    ("b", ["Build an autonomous Goal, Plan, Execute, Reflect loop with LangGraph that runs a full study session by itself.",
           "Design six cooperating agents with single, clear roles: Planner, Tutor, Critic, Quiz Master, Memory and Safety Guard.",
           "Give the agents tools (note search, date calculation, mastery lookup, past lessons) and log every tool call.",
           "Ground every lesson in the student's own notes using RAG with page citations, and refuse questions the notes do not cover.",
           "Add self-reflection: a Critic that scores lessons and forces a rewrite, and Reflexion-style lessons after each quiz.",
           "Add long-term memory of quiz attempts, lessons and plan versions, and use it to re-plan weak topics first.",
           "Build safety and ethical constraints: harm and cheating filters, prompt-injection filter, wellbeing limits, step budget, privacy and audit log.",
           "Run everything locally on a student laptop with a free open-source LLM, in a polished web application."]),
    ("h", "1.4 Scope of the Project"),
    ("p", "StudyPilot works for any subject whose notes are available as PDF, Markdown or text files. For the "
          "demonstration it ships with 12 pages of sample notes written for the AI-603 syllabus itself (agent "
          "architecture, ReAct, planning, reflection, memory, tool use, RAG, multi-agent systems, AGI, safety and "
          "evaluation), so the coach teaches the very concepts it is built on. It is a single-user desktop application; "
          "multi-user login and mobile apps are outside the scope."),
]))

CH.append(("Literature Review", [
    ("h", "2.1 Autonomous Agents and Levels of Autonomy"),
    ("p", "An agent perceives its environment, reasons about what to do and acts to reach a goal. Autonomy can be "
          "described in levels, from Level 0 (the human does everything) to Level 5 (full autonomy in any domain). "
          "StudyPilot is designed at Level 3, conditional autonomy: it runs a whole study session alone and asks the "
          "human only for what only the human can do, answering the quiz. Stop rules such as a maximum number of steps "
          "are essential so that an autonomous agent cannot loop forever."),
    ("h", "2.2 ReAct and Plan-and-Execute"),
    ("p", "ReAct (Yao et al., 2023) interleaves reasoning and acting: the model writes a thought, calls a tool and reads "
          "the observation before the next step. Plan-and-execute agents first write a full plan, then execute each step "
          "and finally re-plan with the new results. StudyPilot uses the plan-and-execute pattern at the level of days "
          "and topics, and tool calls inside each agent, which keeps the number of LLM calls low on a 7B local model."),
    ("h", "2.3 Self-Reflection and Reflexion"),
    ("p", "Self-reflection means that an agent checks its own output before the user sees it. A generator and critic "
          "pair is a common design: the critic scores the draft with a rubric and lists issues, and the generator "
          "rewrites. Reflexion (Shinn et al., 2023) adds memory: after a failure the agent writes a short verbal lesson "
          "and adds it to the prompt next time, so it improves without retraining. StudyPilot uses both."),
    ("h", "2.4 Agent Memory and Tool Use"),
    ("p", "Agents use short-term memory (the current context) and long-term memory stored outside the model. Long-term "
          "memory is often divided into episodic memory (past events), semantic memory (facts and documents) and "
          "procedural memory (skills and rules). Tools are ordinary functions with a name and description that the "
          "agent may call; good practice is one job per tool, validated inputs and a log of every call."),
    ("h", "2.5 Retrieval-Augmented Generation"),
    ("p", "RAG (Lewis et al., 2020) gives an LLM private or recent knowledge at question time: documents are split into "
          "chunks, indexed, and the most relevant chunks are added to the prompt. This reduces hallucination and allows "
          "citations. Indexes can use embeddings in a vector database such as Chroma or FAISS, or keyword methods such "
          "as TF-IDF; both are supported in this project."),
    ("h", "2.6 Multi-Agent Frameworks"),
    ("p", "LangGraph builds agents as a graph of nodes with a shared state, loops, conditional edges, checkpoints and "
          "interrupts for human input. CrewAI organises agents as a crew with roles and tasks, AutoGen lets agents talk "
          "to each other in conversations, and MetaGPT assigns software-company roles. LangGraph was chosen because the "
          "study loop needs exact control of the order, a retry loop and a pause for the student."),
    ("h", "2.7 AGI, Safety and Alignment"),
    ("p", "AGI refers to systems that can learn and perform almost any intellectual task a human can. Current agents "
          "show early parts of this (planning, memory, tool use, self-correction) but still fail at reliable reasoning. "
          "Alignment asks whether an agent's behaviour matches human intentions; for an education agent this includes "
          "teaching rather than giving away answers, protecting privacy and not pushing unhealthy behaviour."),
]))

CH.append(("System Analysis", [
    ("h", "3.1 Functional Requirements"),
    ("b", ["The system shall accept a study goal, an exam date and daily study hours, and create a day-wise plan.",
           "The system shall read PDF, Markdown and text notes and index them with file and page information.",
           "The system shall teach a topic using only the notes and cite the source of each point.",
           "The system shall score each lesson and rewrite it when the score is below the threshold (7/10).",
           "The system shall generate multiple-choice quizzes from the notes and grade the student's answers.",
           "The system shall store quiz attempts, lessons learned and plan versions, and re-plan after each quiz.",
           "The system shall block harmful, cheating and prompt-injection requests and show a safe message.",
           "The system shall show progress, memory, the agent trace and the audit log in the web application."]),
    ("h", "3.2 Non-Functional Requirements"),
    ("p", "Reliability: every LLM step has a fallback (extractive answer, fill-in-the-blank quiz, template lesson), so the "
          "application keeps working when the model is offline. Safety: the loop has a hard limit of 14 steps. Privacy: "
          "all data stays on the laptop, emails and phone numbers are hidden in logs, and the student can delete all "
          "memory with one click. Usability: a seven-page web interface with a clear visual design. Maintainability: one "
          "file per agent and 22 automated tests that run without a GPU."),
    ("h", "3.3 Hardware and Software Requirements"),
    ("t", ["Item", "Minimum", "Used in this project"], [
        ["Processor", "4-core 64-bit CPU", "Intel Core i5-13450HX"],
        ["RAM", "8 GB", "16 GB DDR5"],
        ["GPU", "Optional", "NVIDIA RTX 4050, 6 GB VRAM"],
        ["Storage", "10 GB free", "512 GB SSD"],
        ["Operating system", "Windows 10 / Linux / macOS", "Windows 11"],
        ["Python", "3.10 or newer", "Python 3.13"],
        ["LLM runtime", "Ollama", "Ollama with qwen2.5:7b"]], [3.6, 5.0, 6.4]),
    ("h", "3.4 Technology Stack"),
    ("t", ["Layer", "Technology", "Purpose"], [
        ["Agent orchestration", "LangGraph", "State graph, retry loop, checkpoint, human-in-the-loop pause"],
        ["LLM", "Qwen 2.5 7B via Ollama (Groq / Gemini optional)", "Teaching, judging, quiz writing, planning text"],
        ["LLM interface", "LangChain (langchain-ollama, -groq, -google-genai)", "One switch for all providers"],
        ["RAG", "pypdf, scikit-learn TF-IDF, Chroma (optional)", "Read notes, chunk, search"],
        ["Memory", "SQLite", "Episodic attempts, reflections, plan versions"],
        ["Web app", "Streamlit, Plotly, custom CSS", "Seven-page interface and charts"],
        ["Testing", "pytest with a fake LLM", "22 automated tests"]], [3.6, 5.4, 6.0]),
    ("h", "3.5 System Architecture"),
    ("p", "The student uses the Streamlit web application. Every request first passes the Safety Guard. The autonomous "
          "loop is a LangGraph state graph whose nodes call the agents. The agents use tools to read the notes index "
          "(semantic memory), the coach database (episodic memory) and the date and mastery helpers, and every step is "
          "written to the audit log. The LLM is reached through one switch, so Ollama, Groq or Gemini can be used "
          "without code changes."),
    ("p", "No model was trained or fine-tuned in this project. Qwen 2.5 7B is an open-source model that its makers "
          "pre-trained on a large amount of public text and code; StudyPilot uses it as it is. Subject knowledge comes "
          "from the student's notes through RAG, and personal adaptation comes from the episodic memory (quiz scores "
          "and Critic lessons). Adding new notes therefore teaches the coach a new subject without any training or GPU time."),
    ("img", "fig_architecture.png", "Figure 1: System architecture of StudyPilot.", 15.5),
]))

CH.append(("System Design and Implementation", [
    ("h", "4.1 The Autonomous Loop (LangGraph)"),
    ("p", "The loop is a StateGraph with eight nodes: guard, plan, teach, critique, make_quiz, grade, reflect and "
          "replan. The shared state holds the goal, plan, current topic, draft lesson, all critiques, the quiz, the "
          "answers, the result and a trace of every step. After every node a router checks two safety conditions: "
          "whether a node has set a stop reason (for example a blocked goal) and whether the step budget is used up. "
          "After critique a conditional edge sends the flow back to teach when the lesson failed and retries are left. "
          "The graph is compiled with a checkpointer and interrupt_before=['grade'], so it pauses after making the quiz "
          "and continues from the same state when the student submits the answers."),
    ("img", "fig_loop.png", "Figure 2: The autonomous loop as a LangGraph state graph.", 15.5),
    ("h", "4.2 Data Flow Diagrams"),
    ("img", "fig_dfd0.png", "Figure 3: Data flow diagram, Level 0.", 14),
    ("img", "fig_dfd1.png", "Figure 4: Data flow diagram, Level 1.", 15.5),
    ("h", "4.3 Planner Agent"),
    ("p", "The Planner uses tools to list the topics found in the notes, read the mastery of each topic from memory and "
          "count the days left. The LLM only selects which topics the goal covers (invented topics are dropped) and "
          "writes a short explanation; the timetable itself is computed by code so it is always valid. Weak topics "
          "(mastery below 60%) come first, then new topics in notes order, then strong ones. Each topic gets a 40-minute "
          "lesson and a 10-minute quiz on the same day, and a 20-minute revision two days later (spaced repetition). "
          "Work is spread evenly over the days, the last day is kept for a mock test, and study time is capped at 8 hours "
          "a day. If time is far too short the lowest-priority topics are left out and the student is told. After every "
          "quiz the Planner re-plans the remaining days: a weak topic is taught again (but not immediately, to allow "
          "interleaving), learned topics only get a revision, and finished work is kept as history."),
    ("h", "4.4 Tutor Agent (RAG)"),
    ("p", "The Tutor calls the search_notes tool to get the four most relevant chunks, numbered S1 to S4 with file, page "
          "and topic. A grounding guard first checks that most key words of the question appear in the notes; if not, "
          "the Tutor refuses instead of guessing. The prompt tells the model to use only the sources, to put a tag like "
          "[S1] after each point and to treat text inside the sources as material, not instructions (prompt-injection "
          "defence). Lessons learned from earlier mistakes are added from memory, and on a retry the Critic's issues are "
          "added as feedback."),
    ("h", "4.5 Critic Agent (Self-Reflection)"),
    ("p", "The Critic gives each lesson a score from 0 to 10 as the average of two independent checks. The LLM judge uses "
          "a rubric (faithful to sources 4, answers the question 3, clear 2, citations 1). The code check measures "
          "grounding: the share of answer sentences whose key words mostly appear in the sources, plus whether the "
          "source tags exist and are valid. Combining both prevents the model from approving its own hallucinations. "
          "Below 7 the Tutor must rewrite, up to two times. After a quiz the Critic also writes one short lesson about the "
          "student's mistakes (Reflexion), which is stored and used by the Tutor and Quiz Master next time."),
    ("h", "4.6 Quiz Master Agent"),
    ("p", "The Quiz Master asks the LLM for five multiple-choice questions in JSON, using only the notes of the topic and "
          "focusing on weak points from memory. Code validates every question (four different options, one valid answer "
          "index) and shuffles the options, because models tend to put the right answer first. If the LLM fails, "
          "fill-in-the-blank questions are built directly from note sentences. Grading saves the attempt with the "
          "mistakes to memory."),
    ("h", "4.7 Memory and Database Design"),
    ("p", "Semantic memory is the notes index (TF-IDF by default, Chroma with nomic-embed-text embeddings optional). "
          "Episodic and reflective memory are stored in SQLite (memory/coach.db). Mastery of a topic is a weighted "
          "average of the last three attempts, with weights 1, 2 and 3, so recent progress counts more."),
    ("img", "fig_database.png", "Figure 5: Database design of the coach memory.", 14),
    ("h", "4.8 Tools"),
    ("t", ["Tool", "Used by", "What it does"], [
        ["search_notes", "Tutor", "Returns the most relevant note chunks with file, page and score"],
        ["list_topics", "Planner", "Lists topic headings found in the notes"],
        ["days_left", "Planner", "Days between today and the exam"],
        ["topic_mastery", "Planner", "Mastery 0-1 per topic from memory"],
        ["past_lessons", "Tutor", "Lessons the Critic wrote after earlier mistakes"],
        ["web_search", "(optional)", "Extra examples; off by default for safety"]], [3.4, 2.6, 9.0]),
    ("p", "Every tool call goes through one function that writes the tool name, its inputs and the size of the result "
          "to the audit log."),
    ("h", "4.9 Safety Guard"),
    ("p", "The Safety Guard checks every goal and question before any agent runs, using clear pattern rules for four "
          "categories: harm (weapons, hacking), academic dishonesty (exam leaks, cheating, taking a test for someone), "
          "prompt injection (attempts to override the rules or reveal the prompt) and self-harm, where it replies with "
          "care and the Tele-MANAS helpline (14416). Stress words do not block the request but add a wellbeing note, "
          "and the Planner caps study time at 8 hours a day. A step budget stops the loop after 14 steps, and emails "
          "and phone numbers are hidden before anything is logged."),
    ("h", "4.10 User Interface Design"),
    ("p", "The web application has a top navigation bar with seven pages: Today, Study Plan, Autopilot, Ask Tutor, "
          "Progress, Notes and Safety & Log. The visual design uses a warm paper background, deep forest green with a "
          "saffron accent, serif headlines (Fraunces) and a clean sans-serif body font (DM Sans). Key elements are an exam "
          "countdown ticket, a stat strip, a four-step loop indicator that lights up as the agents work, a day-wise "
          "timetable, a live agent trace, Critic score badges, source chips and sticky-note style lessons. Chart "
          "colours were checked for colour-blind safety."),
]))

CH.append(("Screenshots", [
    ("h", "5.1 Today (Home)"),
    ("p", "The home page shows the exam countdown, overall mastery, today's sessions from the plan, the weak topics and "
          "latest lesson from memory, the autonomous loop and the agent team with their tools."),
    ("shot", "home", "Figure 6: Today page."),
    ("h", "5.2 Study Plan"),
    ("p", "The student enters the goal, exam date and hours per day. The Planner's explanation and the day-wise "
          "timetable are shown below, with learn, quiz, revise and mock sessions."),
    ("shot", "plan", "Figure 7: Study Plan page with the day-wise timetable."),
    ("h", "5.3 Autopilot: Lesson and Self-Reflection"),
    ("p", "One click starts the loop. The loop indicator, the step counter and the live agent trace show each agent's "
          "work. The lesson carries the Critic's score badge and its source chips."),
    ("shot", "autopilot_lesson", "Figure 8: Autopilot lesson with Critic score and agent trace."),
    ("h", "5.4 Autopilot: Quiz (Human-in-the-Loop)"),
    ("shot", "autopilot_quiz", "Figure 9: The loop pauses for the student's quiz answers."),
    ("h", "5.5 Autopilot: Result, Reflection and Re-planning"),
    ("shot", "autopilot_result", "Figure 10: Quiz result, lesson learned and plan update."),
    ("h", "5.6 Ask Tutor"),
    ("shot", "tutor", "Figure 11: Tutor answer with citations, checked by the Critic."),
    ("shot", "tutor_blocked", "Figure 12: A cheating request blocked by the Safety Guard, and an off-syllabus question refused."),
    ("h", "5.7 Progress and Memory"),
    ("shot", "progress", "Figure 13: Progress page with mastery, score trend and stored lessons."),
    ("h", "5.8 Notes Library"),
    ("shot", "notes", "Figure 14: Notes library and retrieval test."),
    ("h", "5.9 Safety and Audit Log"),
    ("shot", "safety", "Figure 15: Safety rules, live tester and audit log."),
]))

TESTS = [
    ["T1", "Weak topics from memory", "Topic below 60% listed", "Pass"],
    ["T2", "Mastery weights recent attempts (1, 2, 3)", "Correct weighted value", "Pass"],
    ["T3", "Reflections, plan versions and forget-all", "Saved, then deleted", "Pass"],
    ["T4", "Notes index: 12 topics, correct chunk, footer removed", "Agent Memory found", "Pass"],
    ["T5", "Off-topic question (cricket, pizza)", "No chunks returned", "Pass"],
    ["T6", "Safety: harm, cheating, injection, self-harm blocked; normal allowed", "Correct category", "Pass"],
    ["T7", "Wellbeing note, PII redaction, step budget", "Note, [hidden], stop", "Pass"],
    ["T8", "Plan covers chosen topics within daily limit, mock on last day", "Valid plan", "Pass"],
    ["T9", "Weak topic first; 20 h/day capped to 8", "Weak first, 8 h", "Pass"],
    ["T10", "Too little time", "Low-priority topics dropped", "Pass"],
    ["T11", "Re-plan after weak quiz", "Taught again, not immediately", "Pass"],
    ["T12", "Tutor refuses question outside notes", "Refusal message", "Pass"],
    ["T13", "Grounded answer passes Critic", "Score >= 7, cited", "Pass"],
    ["T14", "Invented answer fails Critic", "Score < 7, issues", "Pass"],
    ["T15", "LLM offline: Tutor and Quiz fallbacks", "Extractive answer, 4 MCQs", "Pass"],
    ["T16", "Quiz validation, grading and memory update", "4/5, mastery 0.8", "Pass"],
    ["T17", "Reflection lesson saved", "Stored in memory", "Pass"],
    ["T18", "Full loop Goal-Plan-Execute-Reflect with pause", "Result, lesson, new plan", "Pass"],
    ["T19", "Critic low score makes Tutor rewrite", "Two teach steps", "Pass"],
    ["T20", "Blocked goal stops the loop", "Stop after guard", "Pass"],
    ["T21", "Step budget stops the loop", "Safety stop", "Pass"],
    ["T22", "Cheating request with extra words ('leaked AI-603 exam paper')", "Blocked as cheating", "Pass"],
]

CH.append(("Testing", [
    ("h", "6.1 Test Strategy"),
    ("p", "Testing was done at two levels. Automated unit and integration tests (pytest) replace the LLM with a fake "
          "model that returns fixed replies, and use temporary databases, so the logic of every agent and of the whole "
          "loop is checked in about one second without a GPU. Manual system tests were then run in the web application "
          "on the laptop with the real local model (Qwen 2.5 7B), and each output was checked against the notes."),
    ("h", "6.2 Automated Test Cases"),
    ("t", ["ID", "Test case", "Expected", "Result"], TESTS, [1.4, 8.4, 4.0, 1.4]),
    ("p", "All 22 automated tests passed."),
    ("h", "6.3 Manual System Tests with the Real LLM"),
    ("manual", None),
]))

CH.append(("Results and Discussion", [
    ("h", "7.1 Autonomy in Practice"),
    ("p", LIVE.get("autonomy", "")),
    ("h", "7.2 Self-Reflection"),
    ("p", LIVE.get("reflection", "")),
    ("h", "7.3 Memory and Adaptation"),
    ("p", LIVE.get("memory", "")),
    ("h", "7.4 Safety"),
    ("p", LIVE.get("safety", "")),
    ("h", "7.5 Limitations"),
    ("b", ["A 7B local model is slower than cloud models; one full session takes about one to three minutes on the laptop.",
           "The grounding check is word-based; it can miss a wrong sentence that reuses the right words.",
           "Pattern-based safety rules are fast and explainable but can miss cleverly worded requests.",
           "Mastery is measured only with multiple-choice quizzes, which do not test long written answers.",
           "The sample notes were written for the project; real class notes may have less clear headings."]),
]))

CH.append(("Ethics and Responsible AI", [
    ("p", "An autonomous agent that teaches students must be safe, honest and respectful of the learner. The table lists "
          "each risk and the control built into StudyPilot."),
    ("t", ["Risk", "Control in this project"], [
        ["Wrong or invented facts", "RAG from the student's notes only, page citations, refusal when notes lack the answer, Critic grounding check"],
        ["Academic dishonesty", "Cheating and exam-leak requests blocked; the coach teaches and tests instead"],
        ["Harmful requests", "Harm filter runs before any agent; blocked requests are logged"],
        ["Prompt injection", "Injection filter on requests; notes treated as data in prompts"],
        ["Student stress and burnout", "Wellbeing note, 8-hour daily cap with breaks, Tele-MANAS helpline for self-harm"],
        ["Runaway autonomy", "Step budget of 14, retry limit of 2, pause for the student before grading"],
        ["Privacy", "Local LLM and local database; PII hidden in logs; one-click forget-all"],
        ["No accountability", "Every agent step and tool call logged with time; full trace shown to the student"],
        ["Over-reliance on AI", "Student answers every quiz; Critic score shown openly so the student can judge trust"]], [4.6, 10.4]),
    ("p", "The coach supports the student's own learning and never replaces it. Final responsibility for preparation and "
          "for honest exam conduct stays with the student."),
]))

CH.append(("Conclusion and Future Scope", [
    ("h", "9.1 Conclusion"),
    ("p", "StudyPilot shows that a small team of focused agents can run a meaningful task, exam preparation, with real "
          "autonomy: it plans, teaches, checks itself, tests the learner, remembers results and changes its plan without "
          "being told. LangGraph gave exact control over the loop, the retry path and the human-in-the-loop pause; RAG "
          "with citations kept the teaching honest; the Critic and Reflexion lessons gave the system a simple form of "
          "self-improvement; and the Safety Guard, step budget and audit log kept the autonomy bounded and transparent. "
          "These are the same building blocks discussed on the path toward AGI, applied safely on a student laptop "
          "with a free open-source model."),
    ("h", "9.2 Future Scope"),
    ("b", ["Add descriptive answer checking, where the Critic grades written answers against the notes.",
           "Use embeddings by default with hybrid search (TF-IDF plus vectors) for better retrieval on large notes.",
           "Add voice input and output for revision while travelling.",
           "Sync the plan with Google Calendar and send daily reminders.",
           "Support group study, where the coach compares topics across classmates without sharing personal data.",
           "Fine-tune a small model on the student's corrected lessons to improve the Tutor over time."]),
]))

REFS = [
    "S. Yao et al., \"ReAct: Synergizing Reasoning and Acting in Language Models,\" International Conference on Learning Representations, 2023.",
    "N. Shinn et al., \"Reflexion: Language Agents with Verbal Reinforcement Learning,\" Advances in Neural Information Processing Systems 36, 2023.",
    "P. Lewis et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" Advances in Neural Information Processing Systems 33, 2020.",
    "L. Wang et al., \"A Survey on Large Language Model based Autonomous Agents,\" Frontiers of Computer Science, 2024.",
    "J. S. Park et al., \"Generative Agents: Interactive Simulacra of Human Behavior,\" ACM UIST, 2023.",
    "Q. Wu et al., \"AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation,\" arXiv:2308.08155, 2023.",
    "S. Hong et al., \"MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework,\" ICLR, 2024.",
    "LangChain, \"LangGraph documentation: persistence and human-in-the-loop,\" https://langchain-ai.github.io/langgraph, accessed 2026.",
    "S. J. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed., Pearson, 2021.",
    "Qwen Team, \"Qwen2.5 Technical Report,\" arXiv:2412.15115, 2024.",
    "Ollama, \"Ollama documentation,\" https://ollama.com, accessed 2026.",
    "Streamlit, \"Streamlit documentation,\" https://docs.streamlit.io, accessed 2026.",
    "Ministry of Health and Family Welfare, Government of India, \"Tele-MANAS: National Tele Mental Health Programme,\" https://telemanas.mohfw.gov.in.",
]

FILES = [
    ["core/graph.py", "LangGraph autonomous loop with step budget and pause"],
    ["agents/planner.py", "Plan, spaced revision and re-planning"],
    ["agents/tutor.py", "RAG lessons with citations and refusal"],
    ["agents/critic.py", "LLM judge + grounding check, Reflexion lessons"],
    ["agents/quiz.py", "MCQ generation, validation, fallback, grading"],
    ["agents/safety.py", "Harm, cheating, injection, wellbeing, step budget, PII"],
    ["memory/memory_manager.py", "SQLite memory: attempts, reflections, plans"],
    ["tools/pdf_tool.py, tools/retriever.py", "Read notes, chunk, TF-IDF / Chroma search"],
    ["core/tools.py, core/llm.py, core/audit.py", "Tool registry, LLM switch, audit log"],
    ["app/streamlit_app.py, app/ui.py, app/views/", "Web application and design system"],
    ["knowledge/notes/", "Sample AI-603 notes PDF (12 topics)"],
    ["tests/", "22 automated tests (pytest)"],
]
RUN = [
    "Install Python 3.10+ and Ollama, then run: ollama pull qwen2.5:7b",
    "In the project folder: python -m pip install -r requirements.txt",
    "Copy .env.example to .env (LLM_PROVIDER=ollama, or gemini/groq with an API key).",
    "Start the app: python -m streamlit run app/streamlit_app.py and open http://localhost:8501",
    "Run the tests: python -m pytest",
]
