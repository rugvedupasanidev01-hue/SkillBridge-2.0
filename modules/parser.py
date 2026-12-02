import re
import fitz

SKILLS = [
    "python", "java", "c++", "c", "javascript", "typescript",
    "html", "css", "react", "node.js", "express", "php",
    "sql", "mysql", "postgresql", "mongodb", "sqlite",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "machine learning", "deep learning", "artificial intelligence",
    "natural language processing", "nlp", "scikit-learn",
    "tensorflow", "pytorch", "sentence transformers",
    "flask", "django", "fastapi", "streamlit",
    "git", "github", "docker", "aws", "azure",
    "rest api", "data structures", "algorithms",
    "object oriented programming", "oop",
    "operating systems", "computer networks", "dbms",
    "data analysis", "power bi", "tableau", "excel",
    "linux", "cloud computing", "cybersecurity",
    "generative ai", "large language models", "rag"
]

CATEGORY_MAP = {
    "Programming": ["python", "java", "c++", "c", "javascript", "typescript", "php"],
    "Web development": ["html", "css", "react", "node.js", "express", "flask", "django", "fastapi", "streamlit"],
    "Databases": ["sql", "mysql", "postgresql", "mongodb", "sqlite", "dbms"],
    "Data & AI": ["pandas", "numpy", "matplotlib", "seaborn", "plotly", "machine learning",
                  "deep learning", "artificial intelligence", "natural language processing",
                  "nlp", "scikit-learn", "tensorflow", "pytorch", "generative ai",
                  "large language models", "rag", "sentence transformers"],
    "Tools & Cloud": ["git", "github", "docker", "aws", "azure", "linux", "cloud computing"],
    "Core CS": ["data structures", "algorithms", "object oriented programming", "oop",
                "operating systems", "computer networks", "rest api", "cybersecurity"],
    "Analytics": ["data analysis", "power bi", "tableau", "excel"]
}

def _extract_section(text, headings):
    lines = text.splitlines()
    active = False
    collected = []
    for line in lines:
        clean = line.strip()
        lower = clean.lower().strip(" :")
        if any(h in lower for h in headings):
            active = True
            continue
        if active and re.match(r"^[A-Z][A-Z &/]{2,}$", clean) and len(clean) < 45:
            break
        if active and clean:
            collected.append(clean)
    return collected[:30]

def parse_resume(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("No selectable text found. This may be a scanned PDF. Please use a text-based PDF.")
    lower = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, lower):
            found.append(skill)
    found = sorted(set(found))

    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(r"(?<!\d)(?:\+?\d{1,3}[-\s]?)?[6-9]\d{9}(?!\d)", text)

    education = _extract_section(lower_title(text), ["education", "academic background", "qualification"])
    experience = _extract_section(lower_title(text), ["experience", "internship", "work history"])
    projects = _extract_section(lower_title(text), ["projects", "academic projects", "personal projects"])

    categorized = {}
    for category, terms in CATEGORY_MAP.items():
        categorized[category] = [s for s in found if s in terms]

    profile = {
        "contact": {
            "email": email_match.group(0) if email_match else "Not detected",
            "phone": phone_match.group(0) if phone_match else "Not detected"
        },
        "skills": found,
        "categorized_skills": categorized,
        "education": education,
        "experience": experience,
        "projects": projects
    }
    return text, profile

def lower_title(text):
    # Preserve original line content; the name is retained for section parsing.
    return text
