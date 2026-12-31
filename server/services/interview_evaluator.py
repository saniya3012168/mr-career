"""Interview Answer Evaluator with strict rubric JSON, filler-word counter, and caching."""
import hashlib
import json
import re

from config import Config
from db import _now_iso, execute, query_one
from services.llm_client import call_llm, extract_json_block

FILLER_PATTERNS = [r"\bum\b", r"\buh\b", r"\blike\b", r"\byou know\b", r"\bbasically\b", r"\bactually\b", r"\bsort of\b"]


def count_fillers(text: str) -> int:
    tl = (text or "").lower()
    return sum(len(re.findall(p, tl)) for p in FILLER_PATTERNS)


def evaluate_answer(question: str, answer: str, skill_name: str, pressure: str = "friendly_hr") -> dict:
    clean_ans = (answer or "").strip()[: Config.MAX_ANSWER_CHARS]
    fillers = count_fillers(clean_ans)

    if not clean_ans or len(clean_ans) < 5:
        return {
            "relevance": 1.0, "depth": 1.0, "clarity": 1.0, "structure": 1.0,
            "avg_score": 1.0, "tip": "Answer was too brief—aim for a concrete 3–5 sentence STAR explanation.",
            "followup_question": f"Could you share even one practical example of using {skill_name}?",
            "filler_count": fillers,
        }

    cache_key = hashlib.sha256(f"{question}|{clean_ans}|{pressure}".encode("utf-8")).hexdigest()
    cached = query_one("SELECT result_json FROM eval_cache WHERE cache_key = ?", (cache_key,))
    if cached:
        data = json.loads(cached["result_json"])
        data["filler_count"] = fillers
        return data

    mode_tone = {
        "friendly_hr": "warm and encouraging",
        "strict_tech": "rigorous and probing about internals and trade-offs",
        "stress": "direct, demanding brevity and precision under pressure",
    }.get(pressure, "constructive")

    sys_prompt = (
        f"You are an interview evaluator ({mode_tone}). Return STRICT JSON ONLY with keys: "
        f'relevance (0-10), depth (0-10), clarity (0-10), structure (0-10), tip (one concise sentence), '
        f'followup_question (short string or null).'
    )
    user_prompt = f"Skill: {skill_name}\nQuestion: {question}\nCandidate answer: {clean_ans}"

    def _fallback():
        words = clean_ans.split()
        wc = len(words)
        has_example = any(w in clean_ans.lower() for w in ["project", "built", "used", "deployed", "team", "improved", "reduced", "latency", "api", "query", "model", "%"])
        has_star = any(w in clean_ans.lower() for w in ["situation", "problem", "challenge", "result", "outcome", "impact", "first", "then", "finally", "because"])
        has_skill_mention = skill_name.lower() in clean_ans.lower() or any(t in clean_ans.lower() for t in skill_name.lower().split())
        rel = min(10.0, 5.0 + (2.0 if has_skill_mention else 0.0) + (1.5 if wc >= 25 else 0.5) + (1.0 if has_example else 0.0))
        dep = min(10.0, 3.5 + (2.5 if wc >= 45 else (1.5 if wc >= 25 else 0.0)) + (2.0 if has_example else 0.5))
        cla = min(10.0, 6.0 + (2.0 if 15 <= wc <= 180 else 0.5) - min(2.0, fillers * 0.4))
        strc = min(10.0, 4.5 + (2.5 if has_star else 0.5) + (1.5 if "." in clean_ans else 0.0))
        if pressure == "strict_tech":
            dep = max(1.0, dep - 0.5)
        elif pressure == "stress":
            cla = max(1.0, cla - 0.4)
        followup = None
        if dep < 5.5:
            followup = f"What specific trade-off or bottleneck did you encounter with {skill_name}?"
        tip = (
            "Quantify your result (e.g., % faster, users served) to elevate credibility."
            if not has_example else
            ("Try trimming filler words and tightening your conclusion." if fillers >= 3 else "Solid structure—add one edge case or alternative you considered.")
        )
        return json.dumps({
            "relevance": round(rel, 1),
            "depth": round(dep, 1),
            "clarity": round(max(1.0, cla), 1),
            "structure": round(strc, 1),
            "tip": tip,
            "followup_question": followup,
        })

    raw = call_llm(sys_prompt, user_prompt, max_tokens=Config.MAX_EVAL_TOKENS, temperature=0.2, fallback_fn=_fallback)
    parsed = extract_json_block(raw) or json.loads(_fallback())

    rel = round(min(10.0, max(0.0, float(parsed.get("relevance", 5)))), 1)
    dep = round(min(10.0, max(0.0, float(parsed.get("depth", 5)))), 1)
    cla = round(min(10.0, max(0.0, float(parsed.get("clarity", 5)))), 1)
    strc = round(min(10.0, max(0.0, float(parsed.get("structure", 5)))), 1)
    result = {
        "relevance": rel,
        "depth": dep,
        "clarity": cla,
        "structure": strc,
        "avg_score": round((rel + dep + cla + strc) / 4.0, 2),
        "tip": str(parsed.get("tip") or "Keep answers concrete and structured with STAR."),
        "followup_question": parsed.get("followup_question"),
        "filler_count": fillers,
    }
    execute(
        "INSERT OR REPLACE INTO eval_cache (cache_key, result_json, created_at) VALUES (?, ?, ?)",
        (cache_key, json.dumps(result), _now_iso()),
    )
    return result
