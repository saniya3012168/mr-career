"""TF-IDF + Cosine Similarity recommender for Career Roles and Jobs."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_items(user_skill_names: list[str], items: list[dict], skills_key: str = "required_skill_names") -> list[dict]:
    """Ranks occupations or jobs against the user's skill list using TF-IDF cosine similarity."""
    if not items:
        return []
    user_set = {s.lower() for s in user_skill_names}
    user_doc = " ".join(s.replace(" ", "_") for s in user_skill_names) if user_skill_names else ""
    item_docs = [" ".join(s.replace(" ", "_") for s in item.get(skills_key, [])) for item in items]

    sims = [0.0] * len(items)
    if user_doc.strip():
        try:
            vec = TfidfVectorizer()
            matrix = vec.fit_transform([user_doc] + item_docs)
            raw_sims = cosine_similarity(matrix[0:1], matrix[1:])[0]
            sims = [float(x) for x in raw_sims]
        except Exception:
            sims = [0.0] * len(items)

    ranked = []
    for item, sim in zip(items, sims):
        req = item.get(skills_key, [])
        matched = [s for s in req if s.lower() in user_set]
        missing = [s for s in req if s.lower() not in user_set]
        ratio = (len(matched) / len(req)) if req else 0.0
        # Blend cosine similarity and direct overlap ratio for intuitive match %
        match_pct = round(min(100, (0.55 * sim + 0.45 * ratio) * 100)) if user_skill_names else 0
        enriched = dict(item)
        enriched["match_pct"] = match_pct
        enriched["matched_skills"] = matched
        enriched["missing_skills"] = missing
        ranked.append(enriched)

    ranked.sort(key=lambda x: (-x["match_pct"], len(x["missing_skills"])))
    return ranked
