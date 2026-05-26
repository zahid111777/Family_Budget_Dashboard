from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from services.budget_analytics_service import get_monthly_overview, get_budget_vs_actual
from sqlalchemy.orm import Session
import io
from datetime import date


def generate_monthly_report(db: Session, user_id: int, month: int = None, year: int = None) -> bytes:
    """Generate a PDF monthly financial report."""
    if not month:
        month = date.today().month
    if not year:
        year = date.today().year

    overview = get_monthly_overview(db, user_id, month, year)
    budget_data = get_budget_vs_actual(db, user_id, month, year)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, textColor=colors.HexColor("#059669"))
    elements.append(Paragraph(f"Family Budget Report - {month}/{year}", title_style))
    elements.append(Spacer(1, 20))

    # Summary
    elements.append(Paragraph("Financial Summary", styles["Heading2"]))
    summary_data = [
        ["Metric", "Amount"],
        ["Total Income", f"{overview['total_income']:,.2f}"],
        ["Total Expenses", f"{overview['total_expenses']:,.2f}"],
        ["Surplus/Deficit", f"{overview['surplus']:,.2f}"],
        ["Health Score", f"{overview['health_score']}/100"],
    ]
    summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # Category Breakdown
    if overview["category_breakdown"]:
        elements.append(Paragraph("Spending by Category", styles["Heading2"]))
        cat_data = [["Category", "Amount", "% of Total"]]
        for cat in overview["category_breakdown"]:
            cat_data.append([
                cat["category_name"],
                f"{cat['amount']:,.2f}",
                f"{cat['percentage']:.1f}%",
            ])
        cat_table = Table(cat_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
        cat_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(cat_table)
        elements.append(Spacer(1, 20))

    # Budget vs Actual
    if budget_data:
        elements.append(Paragraph("Budget vs Actual", styles["Heading2"]))
        budget_table_data = [["Category", "Budgeted", "Actual", "Status"]]
        for b in budget_data:
            budget_table_data.append([
                b["category_name"],
                f"{b['budgeted_amount']:,.2f}",
                f"{b['actual_amount']:,.2f}",
                b["status"].replace("_", " ").title(),
            ])
        bt = Table(budget_table_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        bt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(bt)

    doc.build(elements)
    return buffer.getvalue()
