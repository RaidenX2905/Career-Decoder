import math
import re
from engine.skill_taxonomy import extract_taxonomy_skills, get_skill_display

STOPWORDS = {
    "and", "the", "for", "with", "that", "this", "from", "into", "using",
    "our", "your", "have", "been", "will", "are", "were", "was", "has",
}


def tokenize(text: str):
    words = re.findall(r"\b[A-Za-z0-9+#.-]{2,}\b", text.lower())
    return [w for w in words if w not in STOPWORDS]


def compute_tfidf_vectors(tokens_a: list, tokens_b: list):
    """Compute smoothed 2-document TF-IDF vectors."""
    tf_a, tf_b = {}, {}
    for t in tokens_a:
        tf_a[t] = tf_a.get(t, 0) + 1
    for t in tokens_b:
        tf_b[t] = tf_b.get(t, 0) + 1

    len_a = len(tokens_a) or 1
    len_b = len(tokens_b) or 1
    vocab = set(tf_a.keys()) | set(tf_b.keys())

    vec_a, vec_b = {}, {}
    for term in vocab:
        df = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        idf = math.log((2 + 1) / (df + 1)) + 1.0
        if term in tf_a:
            vec_a[term] = (tf_a[term] / len_a) * idf
        if term in tf_b:
            vec_b[term] = (tf_b[term] / len_b) * idf
    return vec_a, vec_b


def cosine_similarity(vec1: dict, vec2: dict):
    intersection = set(vec1.keys()) & set(vec2.keys())
    dot_product = sum(vec1[k] * vec2[k] for k in intersection)
    mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
    if not mag1 or not mag2:
        return 0.0
    return dot_product / (mag1 * mag2)


def _split_required_preferred(jd_text: str):
    """Split JD text into required vs preferred sections when headings exist."""
    m = re.search(r"(?i)\b(preferred|nice to have|bonus|optional)\b", jd_text)
    if not m:
        return jd_text, ""
    return jd_text[:m.start()], jd_text[m.start():]


def match_resume_to_job_description(resume_text: str, jd_text: str):
    """Deterministic, advisory-only Job Description matching using TF-IDF & skill overlap."""
    if not jd_text or not resume_text:
        return {}

    req_text, pref_text = _split_required_preferred(jd_text)
    jd_skills = extract_taxonomy_skills(jd_text)
    req_skills = extract_taxonomy_skills(req_text)
    pref_skills = extract_taxonomy_skills(pref_text) if pref_text else {}
    resume_skills = extract_taxonomy_skills(resume_text)

    jd_keys = set(jd_skills.keys())
    res_keys = set(resume_skills.keys())

    matched_skills = sorted(jd_keys & res_keys)
    missing_skills = sorted(jd_keys - res_keys)

    no_requirements = len(jd_keys) == 0
    skill_coverage_pct = 0 if no_requirements else int((len(matched_skills) / len(jd_keys)) * 100)

    jd_tokens = tokenize(jd_text)
    res_tokens = tokenize(resume_text)
    vec_jd, vec_res = compute_tfidf_vectors(jd_tokens, res_tokens)
    semantic_sim = int(cosine_similarity(vec_jd, vec_res) * 100)

    if no_requirements:
        composite_score = semantic_sim
    else:
        composite_score = int((skill_coverage_pct * 0.65) + (semantic_sim * 0.35))
    composite_score = min(max(composite_score, 0), 100)

    return {
        "overall_match_score": composite_score,
        "skill_coverage_pct": skill_coverage_pct,
        "semantic_similarity_pct": semantic_sim,
        "matched_skills": [get_skill_display(s) for s in matched_skills],
        "missing_skills": [get_skill_display(s) for s in missing_skills],
        "missing_raw": missing_skills,
        "required_missing": [get_skill_display(s) for s in sorted(set(req_skills.keys()) - res_keys)],
        "preferred_missing": [get_skill_display(s) for s in sorted(set(pref_skills.keys()) - res_keys)],
        "total_jd_skills_detected": len(jd_keys),
        "no_requirements_detected": no_requirements,
        "advisory_only": True,
    }
