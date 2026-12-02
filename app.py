import streamlit as st
import pandas as pd
import plotly.express as px

from modules.parser import parse_resume
from modules.analyzer import analyze_resume, compare_multiple_jobs
from modules.database import init_db, save_analysis, get_history
from modules.report import create_pdf_report

st.set_page_config(
    page_title="SkillBridge 2.0",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: linear-gradient(135deg,#0b1020 0%,#10172b 55%,#15112a 100%); color:#edf2ff; }
section[data-testid="stSidebar"] { background:#0a0f1e; border-right:1px solid #26304b; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; color:#f5f7ff !important; }
p, label, .stMarkdown { color:#d7def0; }
div[data-testid="stMetric"] { background:#151f35; border:1px solid #293653; padding:16px; border-radius:14px; }
div[data-testid="stMetric"] label { color:#9eacc9; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#f5f7ff; }
.stButton > button, .stDownloadButton > button { border-radius:10px; border:1px solid #6c63ff; background:linear-gradient(90deg,#635bff,#8b5cf6); color:white; font-weight:700; }
.stTextArea textarea, .stTextInput input { background:#111a2d; color:#edf2ff; border:1px solid #354363; border-radius:10px; }
div[data-testid="stFileUploader"] { background:#111a2d; border:1px dashed #59678a; border-radius:14px; padding:12px; }
.sb-card { background:linear-gradient(145deg,#17223b,#111a2e); border:1px solid #2b3958; border-radius:16px; padding:18px; margin-bottom:12px; }
.sb-muted { color:#9eacc9; font-size:0.88rem; }
.sb-pill { display:inline-block; background:#202d4b; color:#cbd5ff; border:1px solid #384a70; padding:5px 10px; border-radius:20px; margin:3px; font-size:0.82rem; }
div[data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#635bff,#25c6a5); }
</style>
""", unsafe_allow_html=True)

init_db()

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "resume_profile" not in st.session_state:
    st.session_state.resume_profile = None
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

with st.sidebar:
    st.markdown("# 🎯 SkillBridge")
    st.caption("RESUME INTELLIGENCE PLATFORM")
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Analyze Resume", "Compare Jobs", "History", "About"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown("**SkillBridge 2.0**")
    st.caption("Local NLP • Explainable matching • Career insights")

def show_skill_chips(items, color="#202d4b"):
    if not items:
        st.caption("No skills detected.")
        return
    st.markdown("".join(
        f'<span class="sb-pill">{str(x).title()}</span>' for x in items
    ), unsafe_allow_html=True)

def render_result(result, profile, job_text, show_report=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall match", f'{result["overall_score"]:.1f}%')
    c2.metric("Skill coverage", f'{result["skill_score"]:.1f}%')
    c3.metric("Semantic similarity", f'{result["semantic_score"]:.1f}%')
    c4.metric("Matched skills", len(result["matched_skills"]))

    st.progress(min(100, max(0, int(result["overall_score"]))) / 100)
    st.caption("The score is an explainable project-specific estimate, not a hiring probability or recruiter decision.")

    left, right = st.columns(2)
    with left:
        st.markdown("### ✅ Matched skills")
        show_skill_chips(result["matched_skills"])
    with right:
        st.markdown("### 🎯 Skills to develop")
        show_skill_chips(result["missing_skills"])

    st.markdown("### Score breakdown")
    score_df = pd.DataFrame({
        "Component": ["Technical skills", "Semantic similarity", "Experience/project relevance"],
        "Score": [
            result["skill_score"],
            result["semantic_score"],
            result["experience_score"]
        ],
        "Weight": ["50%", "30%", "20%"]
    })
    fig = px.bar(score_df, x="Score", y="Component", orientation="h",
                 text="Score", range_x=[0, 100], color="Component",
                 color_discrete_sequence=["#8b7cff", "#25c6a5", "#f5b95c"])
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e7ecff", showlegend=False, height=260,
        xaxis_title="Score (%)", yaxis_title=""
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 💡 Recommendations")
    for recommendation in result["recommendations"]:
        st.markdown(f"- {recommendation}")

    with st.expander("View extracted candidate profile"):
        st.write("**Contact details**")
        st.write(profile.get("contact", {}))
        st.write("**Education**")
        st.write(profile.get("education", []) or ["No education details confidently detected"])
        st.write("**Experience / internships**")
        st.write(profile.get("experience", []) or ["No experience section confidently detected"])
        st.write("**Projects**")
        st.write(profile.get("projects", []) or ["No projects section confidently detected"])
        st.write("**All detected resume skills**")
        show_skill_chips(profile.get("skills", []))

    csv_df = pd.DataFrame({
        "Skill": result["job_skills"],
        "Status": [
            "Matched" if s in result["matched_skills"] else "Missing"
            for s in result["job_skills"]
        ]
    })
    st.download_button(
        "⬇ Download skill analysis CSV",
        csv_df.to_csv(index=False).encode("utf-8"),
        file_name="skillbridge_skill_analysis.csv",
        mime="text/csv"
    )

    if show_report:
        pdf_bytes = create_pdf_report(profile, result, job_text)
        st.download_button(
            "⬇ Download detailed PDF report",
            pdf_bytes,
            file_name="SkillBridge_Analysis_Report.pdf",
            mime="application/pdf"
        )

if page == "Overview":
    st.markdown("# Resume intelligence, made practical.")
    st.markdown("Turn a resume and a job description into an explainable skill-match report.")
    st.markdown('<div class="sb-card"><h3>Welcome to SkillBridge 2.0</h3><p class="sb-muted">Analyze candidate skills, compare job requirements, identify gaps and create a downloadable report. All text analysis runs locally on your machine after the model is downloaded.</p></div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Core analysis", "NLP + Skills")
    b.metric("Matching", "Hybrid score")
    c.metric("Storage", "Local SQLite")
    st.markdown("### Your workflow")
    x, y, z = st.columns(3)
    x.markdown('<div class="sb-card"><h3>01 · Upload</h3><p class="sb-muted">Upload a text-based PDF resume.</p></div>', unsafe_allow_html=True)
    y.markdown('<div class="sb-card"><h3>02 · Analyze</h3><p class="sb-muted">Paste a job description and inspect matched skills.</p></div>', unsafe_allow_html=True)
    z.markdown('<div class="sb-card"><h3>03 · Improve</h3><p class="sb-muted">Compare opportunities and download reports.</p></div>', unsafe_allow_html=True)
    st.info("Start with **Analyze Resume** in the left sidebar. The first semantic analysis may take longer because the local language model must be downloaded.")

elif page == "Analyze Resume":
    st.markdown("# Analyze your resume")
    st.caption("Upload a PDF and paste the complete job description.")
    col1, col2 = st.columns([0.9, 1.1])
    with col1:
        uploaded = st.file_uploader("Resume PDF", type=["pdf"], key="single_resume")
        if uploaded:
            st.success(f"Selected: {uploaded.name}")
    with col2:
        job_description = st.text_area(
            "Job description",
            height=260,
            placeholder="Paste role overview, responsibilities and required skills..."
        )
    if st.button("🚀 Analyze resume", use_container_width=True):
        if not uploaded:
            st.error("Please upload a resume PDF.")
        elif len(job_description.strip()) < 40:
            st.error("Please paste a more complete job description (at least 40 characters).")
        else:
            with st.spinner("Extracting resume and running local NLP analysis..."):
                try:
                    resume_text, profile = parse_resume(uploaded.getvalue())
                    result = analyze_resume(resume_text, profile, job_description)
                    st.session_state.resume_text = resume_text
                    st.session_state.resume_profile = profile
                    st.session_state.analysis_result = result
                    save_analysis(uploaded.name, job_description, result)
                    st.success("Analysis completed.")
                except Exception as exc:
                    st.error(f"Analysis could not be completed: {exc}")
                    st.exception(exc)
    if st.session_state.analysis_result:
        st.markdown("---")
        render_result(
            st.session_state.analysis_result,
            st.session_state.resume_profile,
            job_description or ""
        )

elif page == "Compare Jobs":
    st.markdown("# Compare multiple job opportunities")
    st.caption("Upload your resume once, then separate job descriptions using a line containing ---JOB---.")
    uploaded = st.file_uploader("Resume PDF", type=["pdf"], key="compare_resume")
    jobs_text = st.text_area(
        "Paste 2–5 job descriptions",
        height=300,
        placeholder="Paste job description 1...\n---JOB---\nPaste job description 2..."
    )
    if st.button("📊 Compare jobs", use_container_width=True):
        if not uploaded:
            st.error("Please upload a resume PDF.")
        else:
            job_list = [j.strip() for j in jobs_text.split("---JOB---") if len(j.strip()) >= 40]
            if len(job_list) < 2:
                st.error("Enter at least two job descriptions, separated by ---JOB---.")
            elif len(job_list) > 5:
                st.error("For this version, compare up to five job descriptions at a time.")
            else:
                with st.spinner("Comparing opportunities using local NLP..."):
                    try:
                        resume_text, profile = parse_resume(uploaded.getvalue())
                        rows = compare_multiple_jobs(resume_text, profile, job_list)
                        st.session_state.compare_rows = rows
                        st.success("Comparison completed.")
                    except Exception as exc:
                        st.error(f"Comparison failed: {exc}")
    if st.session_state.get("compare_rows"):
        df = pd.DataFrame(st.session_state.compare_rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
        fig = px.bar(df, x="Job", y="Overall match (%)", color="Overall match (%)",
                     color_continuous_scale=["#f5b95c", "#8b7cff", "#25c6a5"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#e7ecff")
        st.plotly_chart(fig, use_container_width=True)
        st.download_button("Download comparison CSV", df.to_csv(index=False).encode(),
                           "SkillBridge_Job_Comparison.csv", "text/csv")

elif page == "History":
    st.markdown("# Analysis history")
    st.caption("Previous analyses saved locally in the SkillBridge SQLite database.")
    history = get_history()
    if history.empty:
        st.info("No analyses saved yet. Run an analysis to create your first history record.")
    else:
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.download_button("Download history CSV", history.to_csv(index=False).encode(),
                           "SkillBridge_History.csv", "text/csv")

elif page == "About":
    st.markdown("# About SkillBridge")
    st.markdown("""
    SkillBridge is a resume and job-description analysis prototype built with Python and Streamlit.

    **How the score works**
    - Technical skill coverage: 50% of the overall score.
    - Semantic similarity: 30%, using a locally executed Sentence Transformers model.
    - Experience/project relevance: 20%, using a transparent text-overlap heuristic.

    **Important limitations**
    - Skill extraction uses a curated skill dictionary and phrase matching.
    - PDF parsing works best with selectable text; scanned image PDFs need OCR, which is not included.
    - Experience relevance is a heuristic, not a verified assessment of years or quality of experience.
    - Scores are decision-support estimates, not hiring recommendations or selection probabilities.
    - The local embedding model is downloaded on first use and then used locally.
    """)
    st.markdown("**Model:** `sentence-transformers/all-MiniLM-L6-v2`")
    st.markdown("**Data storage:** Local SQLite database in `data/skillbridge.db`")
