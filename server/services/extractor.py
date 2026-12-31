"""Skill extraction service combining exact regex phrase matching + fuzzy difflib fallback."""
import difflib
import re


def extract_skills(raw_text: str, master_skills: list[dict]) -> list[dict]:
    """Matches resume/JD text against master_skills ([{id, name, category}]).

    Returns list of dicts: {skill_id, skill_name, category, confidence, matched_text}
    sorted by confidence descending.
    """
    if not raw_text or not master_skills:
        return []

    text_lower = raw_text.lower()
    # Token n-grams (1 to 3 words) for fuzzy matching
    tokens = re.findall(r"[a-zA-Z0-9+#.\-/]+", text_lower)
    candidates = set(tokens)
    for i in range(len(tokens) - 1):
        candidates.add(f"{tokens[i]} {tokens[i+1]}")
    for i in range(len(tokens) - 2):
        candidates.add(f"{tokens[i]} {tokens[i+1]} {tokens[i+2]}")

    found = []
    for sk in master_skills:
        name = sk["name"]
        nl = name.lower()
        # 1. Exact word-boundary match
        pattern = r"(?<![a-z0-9])" + re.escape(nl) + r"(?![a-z0-9])"
        if re.search(pattern, text_lower):
            found.append({
                "skill_id": sk["id"],
                "skill_name": name,
                "category": sk.get("category", "General"),
                "confidence": 1.0,
                "matched_text": name,
            })
            continue

        # Special common aliases
        aliases = {
            "postgresql": ["postgres", "psql"],
            "javascript": ["js", "es6"],
            "typescript": ["ts"],
            "node.js": ["nodejs", "node js"],
            "express.js": ["expressjs"],
            "next.js": ["nextjs"],
            "vue.js": ["vuejs"],
            "scikit-learn": ["sklearn"],
            "kubernetes": ["k8s"],
            "ci/cd": ["cicd", "ci-cd"],
            "rest apis": ["rest api", "restful api", "restful"],
            "machine learning": ["ml"],
            "deep learning": ["dl"],
            "llms": ["llm", "large language model", "large language models"],
            "tailwind css": ["tailwind", "tailwindcss"],
            "data visualization": ["data viz", "matplotlib", "seaborn"],
        }
        matched_alias = None
        for al in aliases.get(nl, []):
            if re.search(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", text_lower):
                matched_alias = al
                break
        if matched_alias:
            found.append({
                "skill_id": sk["id"],
                "skill_name": name,
                "category": sk.get("category", "General"),
                "confidence": 0.96,
                "matched_text": matched_alias,
            })
            continue

        # 2. Fuzzy match (difflib cutoff 0.87 for names len >= 4)
        if len(nl) >= 4:
            matches = difflib.get_close_matches(nl, list(candidates), n=1, cutoff=0.87)
            if matches:
                score = difflib.SequenceMatcher(None, nl, matches[0]).ratio()
                found.append({
                    "skill_id": sk["id"],
                    "skill_name": name,
                    "category": sk.get("category", "General"),
                    "confidence": round(score, 2),
                    "matched_text": matches[0],
                })

    found.sort(key=lambda x: (-x["confidence"], x["skill_name"]))
    return found
