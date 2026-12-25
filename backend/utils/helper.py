import os, uuid
from datetime import datetime

def generate_pdf_report(result, reports_folder):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                    Spacer, Table, TableStyle, HRFlowable)

    os.makedirs(reports_folder, exist_ok=True)
    filename = f"report_{result.id}_{uuid.uuid4().hex[:6]}.pdf"
    path     = os.path.join(reports_folder, filename)

    doc    = SimpleDocTemplate(path, pagesize=A4,
                               topMargin=2*cm, bottomMargin=2*cm,
                               leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    # Title
    title_style = ParagraphStyle('Title2', parent=styles['Title'],
                                  textColor=colors.HexColor('#2563eb'), fontSize=22)
    story.append(Paragraph('Resume ATS Checker - Analysis Report', title_style))
    story.append(Paragraph(
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        styles['Normal']))
    story.append(HRFlowable(width='100%', thickness=1,
                             color=colors.HexColor('#2563eb'), spaceAfter=12))

    # Scores
    story.append(Paragraph('Score Summary', styles['Heading2']))
    tbl = Table(
        [['Metric', 'Score'],
         ['ATS Score', f"{result.ats_score:.1f} / 100"],
         ['Job Match', f"{result.job_match:.1f}%" if result.job_match else 'N/A']],
        colWidths=[8*cm, 8*cm]
    )
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#6c63ff')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1),
         [colors.white, colors.HexColor('#eff6ff')]),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.5*cm))

    # Skills
    matched = result.get_matched_skills()
    missing = result.get_missing_skills()
    story.append(Paragraph('Skills Analysis', styles['Heading2']))
    story.append(Paragraph(
        f"<b>Matched ({len(matched)}):</b> {', '.join(matched) or 'None'}",
        styles['Normal']))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        f"<b>Missing ({len(missing)}):</b> {', '.join(missing) or 'None'}",
        styles['Normal']))
    story.append(Spacer(1, 0.5*cm))

    # Recommendations
    recs = result.get_recommendations()
    if recs:
        story.append(Paragraph('Recommendations', styles['Heading2']))
        for r in recs:
            story.append(Paragraph(f'• {r}', styles['Normal']))
        story.append(Spacer(1, 0.5*cm))

    # Interview Questions
    questions = result.get_interview_questions()
    if questions:
        story.append(Paragraph('Interview Questions', styles['Heading2']))
        for i, q in enumerate(questions, 1):
            story.append(Paragraph(f'{i}. {q}', styles['Normal']))
        story.append(Spacer(1, 0.5*cm))

    # AI Feedback
    if result.ai_feedback:
        story.append(Paragraph('AI Feedback', styles['Heading2']))
        feedback = result.get_ai_feedback()
        if isinstance(feedback, dict):
            for key, val in feedback.items():
                story.append(Paragraph(f'<b>{key}:</b>', styles['Normal']))
                if isinstance(val, list):
                    for v in val:
                        story.append(Paragraph(f'  • {v}', styles['Normal']))
                else:
                    story.append(Paragraph(str(val), styles['Normal']))
                story.append(Spacer(1, 0.15*cm))
        else:
            story.append(Paragraph(str(feedback)[:2000], styles['Normal']))

    doc.build(story)
    return path
