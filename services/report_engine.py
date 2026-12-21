"""PDF report generation using ReportLab."""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

def _pdf_text(value) -> str:
    text=str(value)
    return (text.replace("₹", "INR ").replace("—", "-").replace("–", "-").replace("•", "-")
            .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def build_pdf_report(title: str, sections: list[tuple[str,str]], tables: list[tuple[str,list[list[str]]]]|None=None) -> bytes:
    buffer=BytesIO(); doc=SimpleDocTemplate(buffer,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=18*mm,bottomMargin=18*mm)
    styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name="BrandTitle",parent=styles["Title"],textColor=colors.HexColor("#7041C5"),fontSize=22,leading=26,spaceAfter=8))
    styles.add(ParagraphStyle(name="Section",parent=styles["Heading2"],textColor=colors.HexColor("#7041C5"),spaceBefore=10,spaceAfter=5))
    story=[Paragraph("InvestIQ 2.0",styles["BrandTitle"]),Paragraph(title,styles["Heading1"]),Paragraph("Educational information only - not personal financial advice.",styles["Italic"]),Spacer(1,8)]
    for heading,body in sections:
        story.extend([Paragraph(heading,styles["Section"]),Paragraph(_pdf_text(body).replace("\n","<br/>"),styles["BodyText"]),Spacer(1,5)])
    for heading,rows in tables or []:
        story.append(Paragraph(heading,styles["Section"]))
        safe_rows=[[Paragraph(_pdf_text(cell),styles["BodyText"]) for cell in row] for row in rows]
        t=Table(safe_rows,repeatRows=1,hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#7041C5")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#ddd3ee")),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F8F5FF")]),("FONTSIZE",(0,0),(-1,-1),8),("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5)])); story.extend([t,Spacer(1,8)])
    doc.build(story); return buffer.getvalue()
