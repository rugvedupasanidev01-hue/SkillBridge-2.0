from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)

def create_pdf_report(profile, result, job_text):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=16*mm, bottomMargin=16*mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SBTitle", parent=styles["Title"],
        textColor=colors.HexColor("#342B78"), fontSize=23, leading=28, spaceAfter=5
    ))
    styles.add(ParagraphStyle(
        name="SBHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#342B78"), spaceBefore=12, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="SBBody", parent=styles["BodyText"],
        fontSize=9, leading=13, textColor=colors.HexColor("#263247")
    ))
    story = []
    story.append(Paragraph("SkillBridge", styles["SBTitle"]))
    story.append(Paragraph("Resume & Job Match Analysis Report", styles["Heading2"]))
    story.append(Paragraph("Generated locally by SkillBridge 2.0", styles["SBBody"]))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#8B7CFF")))
    story.append(Paragraph("Match summary", styles["SBHeading"]))

    data = [
        ["Overall match", f'{result["overall_score"]:.1f}%'],
        ["Technical skill coverage", f'{result["skill_score"]:.1f}%'],
        ["Semantic similarity", f'{result["semantic_score"]:.1f}%'],
        ["TF-IDF similarity", f'{result["tfidf_score"]:.1f}%'],
        ["Experience/project relevance", f'{result["experience_score"]:.1f}%']
    ]
    table = Table(data, colWidths=[85*mm, 55*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EAE8FF")),
        ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor("#263247")),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#D8DCEC")),
        ("PADDING", (0,0), (-1,-1), 8),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold")
    ]))
    story.append(table)

    story.append(Paragraph("Candidate information detected", styles["SBHeading"]))
    contact = profile.get("contact", {})
    story.append(Paragraph(
        f'Email: {contact.get("email", "Not detected")} &nbsp;&nbsp; '
        f'Phone: {contact.get("phone", "Not detected")}',
        styles["SBBody"]
    ))

    def add_list(title, values):
        story.append(Paragraph(title, styles["SBHeading"]))
        if values:
            for value in values[:20]:
                safe = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph("• " + safe, styles["SBBody"]))
        else:
            story.append(Paragraph("Not confidently detected.", styles["SBBody"]))

    add_list("Matched skills", result["matched_skills"])
    add_list("Skills to develop", result["missing_skills"])
    add_list("Detected resume skills", profile.get("skills", []))
    add_list("Education section excerpts", profile.get("education", []))
    add_list("Experience section excerpts", profile.get("experience", []))
    add_list("Projects section excerpts", profile.get("projects", []))
    add_list("Recommendations", result["recommendations"])

    story.append(Paragraph("Methodology and limitations", styles["SBHeading"]))
    story.append(Paragraph(
        "The overall score combines technical skill coverage (50%), a text signal "
        "(30%; 75% semantic embedding similarity and 25% TF-IDF similarity), and "
        "experience/project relevance (20%). Skill extraction uses a curated phrase "
        "dictionary. Experience relevance is a simple overlap heuristic. The result "
        "is an educational decision-support estimate, not a hiring probability, "
        "validated psychometric assessment or recruiter decision. PDF extraction "
        "works best with selectable text; scanned PDFs require OCR.",
        styles["SBBody"]
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Job description excerpt", styles["SBHeading"]))
    excerpt = (job_text or "")[:1800].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
    story.append(Paragraph(excerpt, styles["SBBody"] or styles["BodyText"]))
    doc.build(story)
    return buffer.getvalue()
