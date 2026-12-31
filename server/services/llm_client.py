"""Single centralized LLM gateway for Mr.Career 2.0.

Routes every AI call through one function enforcing:
- Provider selection (OpenAI -> Gemini -> Smart Deterministic Fallback)
- max_tokens cap
- Timeout safety
- Zero crash when API keys are omitted
"""
import json
import re
import requests

from config import Config


def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 350, temperature: float = 0.4,
             fallback_fn=None) -> str:
    """Calls configured LLM provider or falls back cleanly to deterministic logic."""
    # 1. OpenAI
    if Config.OPENAI_API_KEY:
        try:
            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {Config.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": Config.OPENAI_MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                },
                timeout=18,
            )
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            pass

    # 2. Gemini
    if Config.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{Config.GEMINI_MODEL}:generateContent?key={Config.GEMINI_API_KEY}"
            resp = requests.post(
                url,
                json={
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"parts": [{"text": user_prompt}]}],
                    "generationConfig": {"maxOutputTokens": max_tokens, "temperature": temperature},
                },
                timeout=18,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            pass

    # 3. Smart built-in fallback
    if fallback_fn:
        return fallback_fn()
    return "I'm running in local smart mode right now. Connect an OpenAI or Gemini API key in `.env` for live generative responses."


def extract_json_block(text: str):
    """Safely extracts the first JSON object from an LLM response."""
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        pass
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            return None
    return None
