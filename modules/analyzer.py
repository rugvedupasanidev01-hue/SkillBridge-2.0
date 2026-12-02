import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from modules.parser import SKILLS

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_model = None

def get_embedding_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def extract_job_skills(text):
    lower = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, lower):
            found.append(skill)
    return sorted(set(found))

def _semantic_similarity(resume_text, job_text):
    model = get_embedding_model()
    vectors = model.encode([resume_text[:12000], job_text[:12000]], normalize_embeddings=True)
    # Cosine similarity is in [-1, 1]; convert to a 0-100 display scale.
    raw = float(vectors[0] @ vectors[1])
    return max(0.0, min(100.0, raw * 100.0))

def _tfidf_similarity(resume_text, job_text):
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform([resume_text, job_text])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        return 0.0

def _experience_relevance(profile, job_text):
    relevant_text = " ".join(profile.get("experience", []) + profile.get("projects", []))
    if not relevant_text.strip():
        return 0.0
    job_terms = set(extract_job_skills(job_text))
    resume_terms = set(extract_job_skills(relevant_text))
    if not job_terms:
        return 0.0
    return len(job_terms & resume_terms) / len(job_terms) * 100

def analyze_resume(resume_text, profile, job_text):
    resume_skills = set(profile.get("skills", []))
    job_skills = set(extract_job_skills(job_text))
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)
    skill_score = (len(matched) / len(job_skills) * 100) if job_skills else 0.0

    semantic_score = _semantic_similarity(resume_text, job_text)
    tfidf_score = _tfidf_similarity(resume_text, job_text)
    experience_score = _experience_relevance(profile, job_text)

    # Hybrid score: semantic score and TF-IDF are blended for a more balanced text signal.
    text_signal = 0.75 * semantic_score + 0.25 * tfidf_score
    overall = 0.50 * skill_score + 0.30 * text_signal + 0.20 * experience_score

    recommendations = []
    if missing:
        recommendations.append("Prioritize the missing required skills: " + ", ".join(missing[:8]) + ".")
    if not profile.get("projects"):
        recommendations.append("Add a clearly labelled Projects section with measurable contributions.")
    if not profile.get("experience"):
        recommendations.append("If applicable, include internships, training or practical experience.")
    if skill_score < 50:
        recommendations.append("Tailor your resume to accurately describe relevant skills already demonstrated in your work.")
    if not recommendations:
        recommendations.append("Your detected skills cover the listed requirements. Strengthen project descriptions with outcomes and evidence.")
    recommendations.append("Only add skills you genuinely know; do not insert keywords solely to increase the score.")

    return {
        "overall_score": round(overall, 2),
        "skill_score": round(skill_score, 2),
        "semantic_score": round(semantic_score, 2),
        "tfidf_score": round(tfidf_score, 2),
        "text_signal": round(text_signal, 2),
        "experience_score": round(experience_score, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "job_skills": sorted(job_skills),
        "resume_skills": sorted(resume_skills),
        "recommendations": recommendations
    }

def compare_multiple_jobs(resume_text, profile, job_list):
    rows = []
    for index, job in enumerate(job_list, start=1):
        result = analyze_resume(resume_text, profile, job)
        rows.append({
            "Job": f"Job {index}",
            "Overall match (%)": result["overall_score"],
            "Skill coverage (%)": result["skill_score"],
            "Semantic similarity (%)": result["semantic_score"],
            "Matched skills": ", ".join(result["matched_skills"]),
            "Missing skills": ", ".join(result["missing_skills"])
        })
    return sorted(rows, key=lambda row: row["Overall match (%)"], reverse=True)
