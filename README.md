# SkillBridge 2.0 — Resume Intelligence & Job Match Analyzer

A local NLP-powered Streamlit application that compares a text-based PDF resume with job descriptions, identifies matched and missing technical skills, calculates explainable similarity scores, compares multiple roles, stores local analysis history, and generates PDF reports.

## Features
- PDF resume text extraction with PyMuPDF
- Basic candidate profile extraction: email, phone, education, experience, projects
- Technical skill extraction using a curated skill dictionary
- Semantic similarity using the local Sentence Transformers model `all-MiniLM-L6-v2`
- TF-IDF cosine similarity
- Explainable hybrid score
- Skill gap recommendations
- Compare 2–5 job descriptions
- Download CSV and PDF reports
- Local SQLite analysis history

## Technology stack
Python, Streamlit, PyMuPDF, Sentence Transformers, Scikit-learn, Pandas, Plotly, SQLite, ReportLab.

## Windows / VS Code setup

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If `py` is unavailable, use `python` instead.

The first semantic analysis downloads the pretrained embedding model. Internet access is required for that initial download. Model inference then runs locally.

## How to use
1. Open the project folder in VS Code.
2. Run the commands above in the VS Code terminal.
3. Select **Analyze Resume**.
4. Upload a selectable-text PDF resume.
5. Paste a job description and click **Analyze resume**.
6. Download the CSV or PDF report.
7. Use **Compare Jobs** to compare 2–5 descriptions separated by a line containing `---JOB---`.
8. Use **History** to view saved analysis summaries.

## Scoring methodology
- Technical skill coverage: 50%
- Text signal: 30%, composed of 75% semantic similarity and 25% TF-IDF similarity
- Experience/project relevance: 20%

The experience/project component is a simple skill-overlap heuristic. Scores are estimates for learning and decision support, not hiring probabilities or validated recruitment assessments.

## Limitations
- Skill extraction depends on the curated dictionary in `modules/parser.py`.
- Scanned/image-only PDFs are not OCR processed.
- Section extraction is heuristic and may need adjustment for unusual resume layouts.
- The semantic model is pretrained and not fine-tuned for recruitment.
- Do not treat the score as a hiring decision.

## Project structure
```text
SkillBridge_2_0/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── modules/
│   ├── __init__.py
│   ├── parser.py
│   ├── analyzer.py
│   ├── database.py
│   └── report.py
└── data/                  # created automatically at runtime
```

## GitHub upload
```powershell
git init
git add .
git commit -m "Build SkillBridge 2.0 resume intelligence platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/SkillBridge-2.0.git
git push -u origin main
```

Replace the remote URL with your own repository URL. Do not commit private resumes, personal reports, database files, API keys or confidential information.
