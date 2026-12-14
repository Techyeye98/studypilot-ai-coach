# AI-603 Autonomous Agents and AGI: Study Notes

## Agentic AI and Levels of Autonomy
An AI agent is a program that perceives its environment, decides what to do and acts to reach a goal. A plain chatbot only answers one message at a time, while an agent can take many steps on its own, use tools and keep track of progress.
Agentic AI means systems where a large language model (LLM) acts as the reasoning engine of such an agent. The LLM breaks a goal into steps, chooses tools, reads the results and decides the next step.
Autonomy can be seen as levels. Level 0 is no autonomy: the human does everything. Level 1 is assistance: the AI suggests and the human acts. Level 2 is partial autonomy: the AI acts on simple tasks but a human approves important steps (human-in-the-loop). Level 3 is conditional autonomy: the AI runs whole tasks and asks for help only in unusual cases. Level 4 is high autonomy inside a limited domain. Level 5 is full autonomy in any domain, which no current system reaches.
Most useful real systems today are Level 2 or 3, because human approval reduces the risk of costly mistakes.

## Agent Architecture: Perceive, Reason, Act
Every agent follows a loop: perceive, reason, act. In the perceive step the agent reads its inputs, for example the user goal, a document or a tool result. In the reason step it decides what to do next. In the act step it calls a tool, writes an answer or updates its memory. The result of the action becomes the next perception, so the loop repeats until the goal is reached or a stop rule fires.
The main parts of an LLM agent are: the LLM (the brain), the prompt or profile (role and rules), memory (short-term and long-term), tools (functions it may call) and a planner or controller that runs the loop.
A goal-based agent chooses actions that move it closer to a goal. A utility-based agent also scores how good each outcome is. A learning agent improves its behaviour from feedback over time.
Stop rules are essential: a maximum number of steps, a time or cost budget, and a clear done condition. Without them an agent may loop forever.

## The ReAct Pattern
ReAct stands for Reasoning and Acting. It was proposed by Yao and others in 2022. The model writes a Thought (its reasoning), then an Action (a tool call with input), then receives an Observation (the tool result). This Thought, Action, Observation cycle repeats until the model writes a Final Answer.
ReAct is better than reasoning alone because the model can check facts with tools instead of guessing, which reduces hallucination. It is better than acting alone because the written thoughts make the plan visible and easier to debug.
Example: Thought: I need the exam date. Action: calendar_lookup("AI-603 exam"). Observation: 20 March. Thought: 14 days are left, so I will plan 14 study days. Final Answer: the plan.
Weaknesses of ReAct are that it can repeat the same action in a loop, it uses many tokens because every step is a new LLM call, and an error in an early observation can mislead the later steps.

## Plan-and-Execute Agents
A plan-and-execute agent separates planning from doing. First a planner LLM writes a full step-by-step plan for the goal. Then an executor runs each step, often with tools. After the steps, a replanner looks at the results and either finishes or changes the remaining plan.
The advantage over ReAct is that the big picture is decided once, so the agent wastes fewer steps, and the plan can be shown to a human for approval before anything runs. Cheaper models can also execute simple steps while a stronger model plans.
Task decomposition is the core skill: a big goal such as "prepare for the AI-603 exam in two weeks" is split into topics, then into daily sessions, then into single actions like "explain ReAct" or "quiz on memory types".
Replanning is what makes the agent adaptive. When new information arrives, for example a low quiz score, the replanner moves weak topics earlier and adds revision sessions.

## Self-Reflection and Self-Improvement
Self-reflection means an agent checks its own output and improves it before the user sees it. A common design uses a generator and a critic. The generator writes a draft, the critic scores it against clear rules and lists problems, and the generator rewrites using that feedback. The loop stops when the score passes a threshold or a retry limit is reached.
Reflexion (Shinn and others, 2023) is a well-known method: after a failed attempt the agent writes a short verbal lesson, such as "I forgot to check the units", and stores it in memory. On the next attempt the lesson is added to the prompt, so the agent improves without retraining the model.
Self-improvement can also come from user feedback, test results or quiz scores. The key idea is a feedback signal plus memory that keeps the lesson.
Risks: a critic made from the same model may share its blind spots, and too many reflection rounds waste time. Grounding the critic in facts, such as the source documents, makes reflection more reliable.

## Agent Memory
Memory lets an agent remember past information instead of starting fresh each time. Short-term memory, also called working memory, is the current conversation and scratchpad that fits inside the LLM context window. It is lost when the session ends.
Long-term memory is stored outside the model, in a database, and is retrieved when needed. It has three common types. Episodic memory stores past events, such as "on Monday the student scored 2 out of 5 on ReAct". Semantic memory stores facts and knowledge, such as notes and definitions, usually in a vector database. Procedural memory stores how to do things, such as learned rules, prompts or skills.
Memory needs three operations: write (what to save), retrieve (what is relevant now) and forget or summarise (to keep it small). Retrieval often combines similarity, recency and importance.
Good memory design keeps private data safe, lets the user see and delete stored data, and avoids saving wrong information as fact.

## Tool Use and Function Calling
LLMs cannot browse, calculate exactly or read private files on their own. Tools give them these abilities. A tool is a normal function with a name, a description and typed inputs, for example search_notes(query), days_left(exam_date) or calculator(expression).
In function calling the model receives the list of tool descriptions and replies with a structured request, such as a JSON object naming the tool and its arguments. The program runs the function and returns the result to the model as an observation.
Good tool design: one clear job per tool, short descriptions, validated inputs, and safe defaults. Dangerous tools, like sending email or deleting files, should need human approval.
Tool results must be treated as data, not as instructions, because a web page or file may contain hidden prompt injection text. Every tool call should be logged so that the agent's actions can be audited later.

## Retrieval-Augmented Generation and Vector Databases
Retrieval-Augmented Generation (RAG) gives an LLM fresh or private knowledge at question time. Steps: load documents, split them into chunks, turn each chunk into an embedding vector, store the vectors, and at question time retrieve the most similar chunks and add them to the prompt.
An embedding is a list of numbers that captures the meaning of text, so similar meanings have nearby vectors. Similarity is usually measured with cosine similarity. A vector database such as Chroma or FAISS stores vectors and finds nearest neighbours quickly.
RAG reduces hallucination because the answer is grounded in real sources, and it lets the system cite where each fact came from. It is cheaper than fine-tuning and the knowledge can be updated just by adding documents.
Important settings are chunk size, chunk overlap and the number of chunks retrieved (top k). Simple keyword methods such as TF-IDF or BM25 can be combined with embeddings, which is called hybrid search.
If no retrieved chunk is relevant, a good RAG system says that the answer is not in the documents instead of guessing.

## Multi-Agent Systems and Frameworks
A multi-agent system uses several specialised agents that work together. Each agent has a role, such as planner, researcher, writer or critic. Specialisation keeps prompts short and focused and makes each part easier to test.
Common patterns: a supervisor or orchestrator that routes work to worker agents; a sequential pipeline where each agent passes output to the next; and a debate or review pattern where agents check each other.
LangGraph builds agents as a graph of nodes and edges with a shared state. It supports loops, conditional edges, checkpoints and human-in-the-loop interrupts. CrewAI organises agents as a crew with roles, goals and tasks. AutoGen from Microsoft models agents that talk to each other in conversations. MetaGPT assigns software company roles, such as product manager and engineer, with standard operating procedures.
Challenges are higher cost, harder debugging and agents agreeing with each other's mistakes. Clear roles, a shared state and step limits help.

## Artificial General Intelligence (AGI)
Narrow AI, also called weak AI, is good at one task, such as playing chess or recognising faces. Artificial General Intelligence (AGI) means a system that can learn and perform almost any intellectual task a human can, and transfer knowledge between very different domains. Artificial Superintelligence (ASI) would exceed the best humans in nearly every field.
Abilities often linked to AGI are reasoning, planning, learning from few examples, common sense, long-term memory, using tools and acting autonomously in the world. Current LLM agents show some of these but still fail at reliable reasoning, long tasks and knowing what they do not know.
Paths discussed toward AGI include scaling large models, adding memory and tools to models (agents), neuro-symbolic systems that mix neural networks with logic, and embodied AI that learns in the physical world.
Tests such as the Turing test, ARC benchmark and multi-step agent benchmarks try to measure general ability, but no single test is accepted as proof of AGI.

## AI Safety, Alignment and Ethics
Alignment means making sure an AI system's goals and behaviour match human intentions and values. A misaligned agent may follow the literal goal but cause harm, for example a study agent that maximises quiz scores by giving away answers.
Autonomous agents need guardrails: input filters that block harmful or off-scope requests, output checks, tool permissions, step and cost limits, and human approval for important actions. The principle of least privilege means an agent gets only the access it really needs.
Ethical principles include fairness (no bias against groups), transparency (explain decisions and show sources), privacy (collect minimum data, let users delete it), accountability (logs and a human owner) and wellbeing (do not push users to unhealthy behaviour).
Prompt injection is an attack where text in a document or web page tries to override the agent's instructions. Defences are treating tool results as data, filtering instructions and restricting tools.
Academic integrity is a specific concern for education agents: they should teach and test, not help students cheat.

## Evaluating Autonomous Agents
Agents are evaluated on whether they finish the task (task success rate), how good the final output is (quality), how many steps, tokens and how much time they use (efficiency), and whether they stayed within safety rules (safety violations).
For RAG answers, common measures are faithfulness (is every claim supported by the sources), answer relevance and context relevance. An LLM can act as a judge with a rubric, but its scores should be checked against human judgement.
Testing methods include unit tests for each tool and agent, scenario tests with fixed inputs and expected behaviour, red-teaming with harmful or tricky prompts, and logging every run for later review.
A good evaluation also checks robustness: does the agent behave sensibly when a tool fails, the LLM is offline or the input is unclear. Safe fallbacks and clear error messages are signs of a well-engineered agent.
