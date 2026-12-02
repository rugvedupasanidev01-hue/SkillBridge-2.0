# SkillBridge 2.0 — Project Documentation

## 1. Abstract
SkillBridge 2.0 is a local resume and job-description analysis prototype. It extracts text from a PDF resume, detects technical skills, compares them with a job description, calculates text similarity, identifies skill gaps and generates downloadable reports. It also supports comparison of multiple job descriptions and stores analysis summaries in SQLite.

## 2. Problem statement
Candidates often struggle to understand how closely their resume reflects a job description. Manual comparison is time-consuming and keyword-only checks can miss related wording. SkillBridge provides an explainable first-pass comparison to help candidates identify areas to improve.

## 3. Objectives
- Extract selectable text from PDF resumes.
- Identify candidate contact details and common resume sections.
- Detect technical skills using a curated taxonomy.
- Compare resume and job-description text using semantic and lexical similarity.
- Highlight matched and missing skills.
- Compare several job opportunities.
- Generate downloadable CSV and PDF reports.
- Store local analysis history.

## 4. Proposed system
The user uploads a PDF and supplies a job description. The parser extracts text and candidate information. The analyzer detects skills and calculates a hybrid score. Streamlit displays results, while ReportLab and Pandas create downloadable reports. SQLite stores analysis summaries locally.

## 5. Architecture and workflow
1. Streamlit receives the PDF and job description.
2. PyMuPDF extracts selectable text from PDF pages.
3. Regex-based extraction identifies email and phone; section heuristics collect education, experience and projects.
4. A curated skill dictionary detects technical skills.
5. Sentence Transformers creates sentence/document embeddings locally.
6. Scikit-learn calculates TF-IDF similarity and cosine similarity.
7. The scoring engine combines components and creates recommendations.
8. Streamlit displays the results; ReportLab generates PDF; SQLite stores summary records.

## 6. Technology stack
- Python: application logic.
- Streamlit: interactive web interface.
- PyMuPDF: PDF text extraction.
- Sentence Transformers: pretrained semantic embeddings.
- Scikit-learn: TF-IDF and cosine similarity.
- Pandas: tabular data and CSV exports.
- Plotly: interactive charts.
- SQLite: local analysis history.
- ReportLab: PDF report generation.

## 7. Modules
- `app.py`: UI, navigation, workflow and output rendering.
- `modules/parser.py`: PDF parsing, contact extraction, section heuristics and skill taxonomy.
- `modules/analyzer.py`: job skill extraction, semantic similarity, TF-IDF, weighted scoring and multi-job comparison.
- `modules/database.py`: SQLite initialization, inserts and history retrieval.
- `modules/report.py`: PDF report creation.

## 8. Algorithms

### 8.1 Skill coverage
Let J be the set of skills detected in the job description and R be the set of skills detected in the resume.

Matched skills = J ∩ R

Missing skills = J − R

Skill coverage = (|J ∩ R| / |J|) × 100

If no job skills are detected, the skill coverage is set to zero.

### 8.2 TF-IDF
Term Frequency–Inverse Document Frequency gives higher weight to terms that are frequent in a document but less common across documents. Scikit-learn's `TfidfVectorizer` converts the resume and job text into weighted vectors.

### 8.3 Cosine similarity
Cosine similarity compares the angle between two vectors:

cos(θ) = (A · B) / (||A|| × ||B||)

The application uses this with TF-IDF vectors and with normalized sentence-transformer embeddings.

### 8.4 Semantic embeddings
`sentence-transformers/all-MiniLM-L6-v2` converts text into dense vectors. Similar meanings can be closer in embedding space even when exact words differ. The model is pretrained and is not fine-tuned for hiring decisions.

### 8.5 Hybrid score
Text signal = 0.75 × semantic similarity + 0.25 × TF-IDF similarity

Overall score = 0.50 × skill coverage + 0.30 × text signal + 0.20 × experience/project relevance

The experience/project component is a heuristic based on detected skill overlap in extracted sections. The weights are design choices for this prototype, not an industry standard.

## 9. Resume extraction and skill identification
PyMuPDF reads selectable text from each PDF page. Regex patterns detect email and phone numbers. Heuristic heading matching attempts to collect education, experience and project sections. A curated skill dictionary identifies known technology terms using case-insensitive phrase matching.

## 10. Matching methodology
The job description is processed using the same skill taxonomy. Exact skill intersection produces matched skills; job skills not found in the resume become missing skills. Semantic similarity and TF-IDF provide complementary text-level signals.

## 11. Database
SQLite stores timestamp, resume filename, score components, counts of matched/missing skills and a limited job-description excerpt. Resume PDF contents are not stored in the database.

## 12. Installation
1. Install Python 3.10 or newer.
2. Open the folder in VS Code.
3. Create and activate a virtual environment:
   `py -m venv .venv`
   `.venv\\Scripts\\activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Run:
   `streamlit run app.py`

The pretrained embedding model downloads the first time it is required. Internet access is needed for the initial model download.

## 13. Testing plan
- Upload a text-based PDF with known skills and verify that those skills are detected.
- Paste a job description containing some overlapping and some absent skills.
- Verify matched and missing skill lists against the source text.
- Compare two job descriptions separated by `---JOB---`.
- Download and open the CSV and PDF reports.
- Run a second analysis and confirm that it appears in History.
- Test a scanned PDF and verify that the application reports that no selectable text was found.

Do not claim tests passed until they have actually been run.

## 14. Limitations
- Skill dictionary coverage is incomplete and may miss synonyms or new technologies.
- Section parsing is heuristic and can fail on unusual layouts.
- Scanned PDFs need OCR, which is not included.
- The embedding model is general-purpose, not a recruitment-specific trained model.
- Experience relevance does not verify duration, proficiency or quality.
- Scores should not be used to make automated hiring decisions.

## 15. Future scope
- OCR support for scanned resumes.
- Editable skill taxonomy and synonym mapping.
- Better structured resume parsing.
- Evidence snippets showing where each skill was found.
- User-defined scoring weights.
- Secure multi-user authentication and deployment.
- Evaluation against a labelled dataset, with bias and validity testing.

## 16. Conclusion
SkillBridge 2.0 demonstrates a practical combination of PDF processing, NLP, machine-learning similarity, explainable scoring, data visualization and report generation. It is intended as a candidate self-assessment tool and a learning project, not as an automated hiring authority.
