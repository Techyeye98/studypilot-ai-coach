"""One place to talk to the LLM. Change LLM_PROVIDER in .env (ollama | groq | gemini), no code change needed.
Every agent calls ask() / ask_json(); tests replace the model with set_fake()."""
import json
import os
import re
from functools import lru_cache

import core.config  # noqa: F401  (loads .env)

_fake = None


def set_fake(fn):
    """Tests: fn(prompt, system) -> str is used instead of a real model. None switches back."""
    global _fake
    _fake = fn


def provider() -> str:
    return os.getenv("LLM_PROVIDER", "ollama").lower()


def model_name() -> str:
    if _fake:
        return "fake (tests)"
    p = provider()
    env = {"ollama": "OLLAMA_MODEL", "groq": "GROQ_MODEL", "gemini": "GEMINI_MODEL"}.get(p, "")
    default = {"ollama": "qwen2.5:7b", "groq": "openai/gpt-oss-120b", "gemini": "gemini-2.5-flash"}.get(p, "?")
    return f"{p} · {os.getenv(env, default)}"


@lru_cache(maxsize=4)
def get_llm(temperature: float = 0.1):
    p = provider()
    if p == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
                          base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                          temperature=temperature, num_ctx=8192)
    if p == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=temperature)
    if p == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), temperature=temperature)
    raise ValueError(f"Unknown LLM_PROVIDER: {p}")


def ask(prompt: str, system: str = "", temperature: float = 0.1) -> str:
    if _fake:
        return _fake(prompt, system)
    msgs = ([("system", system)] if system else []) + [("human", prompt)]
    out = get_llm(temperature).invoke(msgs).content
    if isinstance(out, list):   # some providers return content blocks
        out = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in out)
    return re.sub(r"<think>.*?</think>", "", out, flags=re.S).strip()


def parse_json(text: str):
    """Pull the first JSON object out of a model reply (models often add ``` fences or words)."""
    text = re.sub(r"```(?:json)?", "", text or "")
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON object in model reply")
    return json.loads(text[start:end + 1])


def ask_json(prompt: str, system: str = "") -> dict:
    return parse_json(ask(prompt, (system + "\n" if system else "") + "Reply with one valid JSON object only."))


def is_online() -> bool:
    """Quick health check for the sidebar/status chip."""
    if _fake:
        return True
    p = provider()
    if p == "ollama":
        import urllib.request
        try:
            urllib.request.urlopen(os.getenv("OLLAMA_BASE_URL", "http://localhost:11434") + "/api/tags", timeout=2)
            return True
        except OSError:
            return False
    key = {"groq": "GROQ_API_KEY", "gemini": "GOOGLE_API_KEY"}.get(p)
    return bool(key and os.getenv(key))


if __name__ == "__main__":
    print(ask("Reply with one line: LLM connection OK"))
