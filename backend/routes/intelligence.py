from io import BytesIO
from xml.sax.saxutils import escape

from flask import Blueprint, make_response
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

from models import get_scan_detail
from services.intelligence_service import build_intelligence
from utils import fail, login_required, ok

intelligence_bp = Blueprint("intelligence", __name__, url_prefix="/api")


@intelligence_bp.get("/intelligence/<int:scan_id>")
@login_required
def intelligence(user, scan_id):
    scan = get_scan_detail(scan_id)
    if not scan or scan["user_id"] != user["id"]:
        return fail("Scan not found.", 404)
    return ok({"report": build_intelligence(scan)})


@intelligence_bp.get("/intelligence/<int:scan_id>/pdf")
@login_required
def intelligence_pdf(user, scan_id):
    scan = get_scan_detail(scan_id)
    if not scan or scan["user_id"] != user["id"]:
        return fail("Scan not found.", 404)
    report = build_intelligence(scan)
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
                            topMargin=15*mm, bottomMargin=15*mm,
                            title="AgriVision-AI Soil Intelligence Report")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="GreenTitle", parent=styles["Title"], textColor=colors.HexColor("#176b45"), alignment=TA_CENTER, fontSize=22, leading=26))
    styles.add(ParagraphStyle(name="SectionGreen", parent=styles["Heading2"], textColor=colors.HexColor("#176b45"), spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11, textColor=colors.HexColor("#52645a")))
    story = [
        Paragraph("AgriVision-AI", styles["GreenTitle"]),
        Paragraph("Soil Intelligence & Crop Decision Support", styles["Heading2"]),
        Paragraph(f"Scan #{scan_id} · {escape(str(report['location'].get('city') or 'Location not supplied'))}, {escape(str(report['location'].get('state_ut') or ''))}", styles["BodyText"]),
        Spacer(1, 9),
        Paragraph("01 · Executive Summary", styles["SectionGreen"]),
        Paragraph(f"Image classification confidence: <b>{report['confidence_percent']}%</b>. Regional dataset soil type: <b>{escape(str(report['dataset']['soil_type']))}</b>. "
                  "Confidence refers to image classification only, not laboratory accuracy.", styles["BodyText"]),
        Paragraph("02 · Visual Evidence", styles["SectionGreen"])
    ]
    for item in report["visual"]["observations"] or ["No visual observations recorded."]:
        story.append(Paragraph("- " + escape(str(item)), styles["BodyText"]))
    story.append(Paragraph(escape(report["visual"]["interpretation"]), styles["SmallNote"]))
    story.append(Paragraph("03 · Regional Soil Profile & Indicators", styles["SectionGreen"]))
    d = report["dataset"]
    rows = [["Indicator", "Regional dataset reference"],
            ["Soil type", escape(str(d["soil_type"]))],
            ["pH", f"{d['ph_min'] if d['ph_min'] is not None else 'N/A'} to {d['ph_max'] if d['ph_max'] is not None else 'N/A'} (average {d['ph_avg'] if d['ph_avg'] is not None else 'N/A'})"],
            ["pH class", escape(str(d["ph_class"] or "N/A"))],
            ["Moisture", f"{d['moisture_min'] if d['moisture_min'] is not None else 'N/A'} to {d['moisture_max'] if d['moisture_max'] is not None else 'N/A'}% (average {d['moisture_avg'] if d['moisture_avg'] is not None else 'N/A'}%)"],
            ["Moisture class", escape(str(d["moisture_class"] or "N/A"))]]
    table = Table(rows, colWidths=[45*mm, 115*mm], repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#176b45")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#d5e2d9")),("PADDING",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(table)
    story.append(Paragraph("04 · Crop Suitability Screening", styles["SectionGreen"]))
    story.append(Paragraph(escape(report["crop_score_method"]), styles["SmallNote"]))
    cell_style = ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontSize=8, leading=10)
    head_style = ParagraphStyle(name="TableHead", parent=cell_style, textColor=colors.white)
    crop_rows = [[Paragraph("<b>Crop</b>", head_style), Paragraph("<b>Indicative score</b>", head_style),
                  Paragraph("<b>Screening interpretation</b>", head_style)]]
    for crop in report["crop_recommendations"]:
        crop_rows.append([Paragraph(escape(str(crop["name"])), cell_style),
                          Paragraph(f"{crop['score']}/100" if crop["score"] is not None else "Not scored", cell_style),
                          Paragraph(escape(str(crop["reason"])), cell_style)])
    if len(crop_rows) == 1:
        crop_rows.append([Paragraph("No regional crop list", cell_style), "—",
                          Paragraph("No crops were listed in this dataset profile.", cell_style)])
    ct = Table(crop_rows, colWidths=[34*mm, 27*mm, 99*mm], repeatRows=1)
    ct.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#176b45")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#d5e2d9")),("PADDING",(0,0),(-1,-1),6),("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(ct)
    story.append(Paragraph("05 · Potential Issues & Evidence", styles["SectionGreen"]))
    for issue in report["problem_detection"]:
        story.append(KeepTogether([
            Paragraph(f"<b>{escape(issue['title'])} · {escape(issue['level'])}</b>", styles["BodyText"]),
            Paragraph(f"<b>Evidence:</b> {escape(issue['evidence'])}", styles["BodyText"]),
            Paragraph(f"<b>Meaning:</b> {escape(issue['meaning'])}", styles["BodyText"]),
            Paragraph(f"<b>Next step:</b> {escape(issue['next_step'])}", styles["BodyText"]), Spacer(1, 5)
        ]))
    story.append(Paragraph("06 · Prioritized Soil Improvement Plan", styles["SectionGreen"]))
    for i, action in enumerate(report["actions"], 1):
        story.append(KeepTogether([
            Paragraph(f"<b>{i}. {escape(action['title'])} · {escape(action['priority'])} priority</b>", styles["BodyText"]),
            Paragraph(escape(action["detail"]), styles["BodyText"]),
            Paragraph(f"<i>Why this is recommended:</i> {escape(action['why'])}", styles["SmallNote"]), Spacer(1, 5)
        ]))
    story.append(Paragraph("07 · General Dataset Guidance", styles["SectionGreen"]))
    for item in report["general_guidance"] or ["Use local laboratory results and extension advice before making input decisions."]:
        story.append(Paragraph("- " + escape(str(item)), styles["BodyText"]))
    story.extend([Paragraph("Important limitations", styles["SectionGreen"]),
                  Paragraph(escape(report["disclaimer"]), styles["SmallNote"]),
                  Spacer(1, 8),
                  Paragraph("Generated by AgriVision-AI · This report is decision support, not a substitute for laboratory testing or local agronomic advice.", styles["SmallNote"])])
    doc.build(story)
    response = make_response(buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f'attachment; filename="AgriVision-Soil-Intelligence-{scan_id}.pdf"'
    return response
