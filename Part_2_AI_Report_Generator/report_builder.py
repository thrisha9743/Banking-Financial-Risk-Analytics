
from docx import Document
from docx.shared import Pt
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from xml.sax.saxutils import escape
import os


def get_report_folder():
    folder = "sample_reports"
    os.makedirs(folder, exist_ok=True)
    return folder


def add_dataframe_to_word(document, heading, dataframe):
    document.add_heading(heading, level=1)

    if dataframe is None or dataframe.empty:
        document.add_paragraph("No summary data available.")
        return

    table = document.add_table(rows=1, cols=len(dataframe.columns))
    table.style = "Table Grid"

    for index, column in enumerate(dataframe.columns):
        table.rows[0].cells[index].text = str(column)

    for _, record in dataframe.iterrows():
        cells = table.add_row().cells

        for index, value in enumerate(record):
            cells[index].text = str(value)


def create_word_report(
    kpis,
    ai_report,
    output_path="sample_reports/Banking_Financial_Risk_Report.docx"
):
    document = Document()

    title = document.add_heading(
        "Banking & Financial Risk Analysis Report",
        level=0
    )
    title.alignment = 1

    document.add_paragraph(
        "Generated on: " + datetime.now().strftime("%d-%m-%Y %H:%M")
    )

    document.add_paragraph(
        "AI-powered financial analysis and decision-support report"
    )

    document.add_heading("1. Financial KPI Summary", level=1)

    kpi_names = {
        "total_customers": "Total Customers",
        "total_loans": "Total Loans",
        "total_loan_amount": "Total Loan Amount (Rs.)",
        "total_repayments_received": "Total Repayments Received (Rs.)",
        "total_amount_due": "Total Amount Due (Rs.)",
        "outstanding_amount": "Outstanding Amount (Rs.)",
        "overdue_accounts": "Overdue Accounts",
        "overdue_percentage": "Overdue Percentage",
        "overdue_balance": "Overdue Balance (Rs.)",
        "negative_payment_count": "Negative Payment Records"
    }

    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"

    table.rows[0].cells[0].text = "KPI"
    table.rows[0].cells[1].text = "Value"

    for key, label in kpi_names.items():
        row = table.add_row().cells
        row[0].text = label
        row[1].text = str(kpis.get(key, "Not available"))

    document.add_heading("2. AI Financial Analysis", level=1)
    document.add_paragraph(
        ai_report if ai_report else "AI analysis not generated."
    )

    add_dataframe_to_word(
        document, "3. Loan Status Summary",
        kpis.get("loan_status_summary")
    )

    add_dataframe_to_word(
        document, "4. Loan Type Summary",
        kpis.get("loan_type_summary")
    )

    add_dataframe_to_word(
        document, "5. Branch Performance",
        kpis.get("branch_performance")
    )

    add_dataframe_to_word(
        document, "6. Repayment Summary",
        kpis.get("repayment_summary")
    )

    document.add_heading("7. Data Quality Findings", level=1)

    for note in kpis.get("data_quality_notes", []):
        document.add_paragraph(note, style="List Bullet")

    document.add_heading("8. Key Observations", level=1)

    for observation in kpis.get("observations", []):
        document.add_paragraph(observation, style="List Bullet")

    document.add_heading("9. Responsible AI Disclaimer", level=1)

    document.add_paragraph(
        "This report is generated for financial analysis and decision "
        "support only. AI-generated observations must be reviewed by "
        "authorized banking personnel. This system does not automatically "
        "approve or reject loan applications."
    )

    document.sections[0].footer.paragraphs[0].text = (
        "Banking & Financial Risk Analytics Platform"
    )

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    document.save(output_path)

    return output_path


def add_dataframe_to_pdf(story, heading, dataframe, styles):
    story.append(Paragraph(escape(heading), styles["Heading2"]))
    story.append(Spacer(1, 8))

    if dataframe is None or dataframe.empty:
        story.append(Paragraph("No summary data available.", styles["BodyText"]))
        story.append(Spacer(1, 12))
        return

    headers = [Paragraph(escape(str(col)), styles["Small"]) for col in dataframe.columns]

    rows = [headers]

    for _, record in dataframe.iterrows():
        row = [
            Paragraph(escape(str(value)), styles["Small"])
            for value in record
        ]
        rows.append(row)

    table = Table(rows, repeatRows=1, hAlign="LEFT")

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#EAF1F8")
        ]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(table)
    story.append(Spacer(1, 14))


def create_pdf_report(
    kpis,
    ai_report,
    output_path="sample_reports/Banking_Financial_Risk_Report.pdf"
):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    document = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        leading=23,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="Small",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9
    ))

    story = []

    story.append(Paragraph(
        "Banking &amp; Financial Risk Analysis Report",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Generated on: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
        styles["BodyText"]
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "1. Financial KPI Summary",
        styles["Heading2"]
    ))

    kpi_names = {
        "total_customers": "Total Customers",
        "total_loans": "Total Loans",
        "total_loan_amount": "Total Loan Amount (Rs.)",
        "total_repayments_received": "Total Repayments Received (Rs.)",
        "total_amount_due": "Total Amount Due (Rs.)",
        "outstanding_amount": "Outstanding Amount (Rs.)",
        "overdue_accounts": "Overdue Accounts",
        "overdue_percentage": "Overdue Percentage",
        "overdue_balance": "Overdue Balance (Rs.)",
        "negative_payment_count": "Negative Payment Records"
    }

    kpi_rows = [["KPI", "Value"]]

    for key, label in kpi_names.items():
        kpi_rows.append([
            Paragraph(escape(label), styles["Small"]),
            Paragraph(escape(str(kpis.get(key, "Not available"))), styles["Small"])
        ])

    kpi_table = Table(kpi_rows, colWidths=[3.4 * inch, 3.4 * inch])

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#EAF1F8")
        ]),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(kpi_table)
    story.append(Spacer(1, 18))

    story.append(Paragraph(
        "2. AI Financial Analysis",
        styles["Heading2"]
    ))

    for line in (ai_report or "AI analysis not generated.").splitlines():
        if line.strip():
            story.append(Paragraph(escape(line), styles["BodyText"]))
            story.append(Spacer(1, 5))

    story.append(Spacer(1, 12))

    add_dataframe_to_pdf(
        story, "3. Loan Status Summary",
        kpis.get("loan_status_summary"), styles
    )

    add_dataframe_to_pdf(
        story, "4. Loan Type Summary",
        kpis.get("loan_type_summary"), styles
    )

    add_dataframe_to_pdf(
        story, "5. Branch Performance",
        kpis.get("branch_performance"), styles
    )

    add_dataframe_to_pdf(
        story, "6. Repayment Summary",
        kpis.get("repayment_summary"), styles
    )

    story.append(Paragraph(
        "7. Data Quality Findings",
        styles["Heading2"]
    ))

    for note in kpis.get("data_quality_notes", []):
        story.append(Paragraph(
            "• " + escape(note),
            styles["BodyText"]
        ))
        story.append(Spacer(1, 5))

    story.append(Paragraph(
        "8. Key Observations",
        styles["Heading2"]
    ))

    for observation in kpis.get("observations", []):
        story.append(Paragraph(
            "• " + escape(observation),
            styles["BodyText"]
        ))
        story.append(Spacer(1, 5))

    story.append(Paragraph(
        "9. Responsible AI Disclaimer",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "This report is generated for financial analysis and decision "
        "support only. AI-generated observations must be reviewed by "
        "authorized banking personnel. This system does not automatically "
        "approve or reject loan applications.",
        styles["BodyText"]
    ))

    document.build(story)

    return output_path
