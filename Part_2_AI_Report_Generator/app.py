
import streamlit as st
import pandas as pd
import json
import io
import requests

from validation import validate_workbook
from analysis import analyze_banking_data
from ai_report import generate_ai_report, answer_manager_question


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Banking Financial Risk Analytics",
    page_icon="🏦",
    layout="wide"
)

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Project Information")
st.sidebar.markdown("### Part 1: Excel Banking Data")
st.sidebar.markdown("### Part 2: AI Report Generator")
st.sidebar.markdown(
    "**Technologies:** Python | Pandas | Streamlit | Ollama"
)
st.sidebar.info(
    "This platform supports banking analysis "
    "and human decision-making."
)

# ==========================================
# TITLE
# ==========================================

st.title("🏦 Banking & Financial Risk Analytics Platform")

st.write(
    "AI-powered banking financial analysis, "
    "risk insights, and automated report generation."
)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "ai_report": None,
    "ai_answer": None,
    "current_file": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def display_value(value):
    if isinstance(value, float):
        return f"{value:,.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def dataframe_to_text(value):
    if isinstance(value, pd.DataFrame):
        return value.to_string(index=False)
    if isinstance(value, pd.Series):
        return value.to_string()
    return str(value)


def create_word_report(report):
    try:
        from docx import Document

        document = Document()
        document.add_heading(
            "Banking Financial Risk Analysis Report",
            0
        )

        for line in report.splitlines():
            line = line.strip()

            if not line:
                continue
            elif line.startswith("# "):
                document.add_heading(line[2:], level=1)
            elif line.startswith("## "):
                document.add_heading(line[3:], level=2)
            else:
                document.add_paragraph(line)

        output = io.BytesIO()
        document.save(output)
        output.seek(0)
        return output.getvalue()

    except ImportError:
        st.error("Install python-docx: pip install python-docx")
        return None


def create_pdf_report(report):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer
        )
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch

        output = io.BytesIO()

        document = SimpleDocTemplate(
            output,
            pagesize=A4
        )

        styles = getSampleStyleSheet()
        story = []

        for line in report.splitlines():
            line = line.strip()

            if not line:
                story.append(Spacer(1, 0.12 * inch))
            elif line.startswith("# "):
                story.append(
                    Paragraph(line[2:], styles["Title"])
                )
            elif line.startswith("## "):
                story.append(
                    Paragraph(line[3:], styles["Heading2"])
                )
            else:
                story.append(
                    Paragraph(line.replace("&", "&amp;"), styles["BodyText"])
                )

        document.build(story)
        output.seek(0)
        return output.getvalue()

    except ImportError:
        st.error("Install reportlab: pip install reportlab")
        return None


# ==========================================
# EXCEL UPLOAD
# ==========================================

st.header("Upload Banking Excel Workbook")

uploaded_file = st.file_uploader(
    "Upload your completed Part 1 Excel workbook",
    type=["xlsx"]
)

if uploaded_file is None:
    st.info("Please upload your Banking Excel workbook to begin.")
    st.stop()

if st.session_state["current_file"] != uploaded_file.name:
    st.session_state["ai_report"] = None
    st.session_state["ai_answer"] = None
    st.session_state["current_file"] = uploaded_file.name


# ==========================================
# 1. WORKBOOK VALIDATION
# ==========================================

st.header("1. Workbook Validation")

try:
    uploaded_file.seek(0)
    validation_result = validate_workbook(uploaded_file)

    if not validation_result.get("valid", False):
        st.error("Workbook validation failed.")

        for message in validation_result.get("messages", []):
            st.warning(message)

        st.stop()

    st.success(
        "Workbook validation successful. "
        "All required sheets and columns are available."
    )

except Exception as error:
    st.error(f"Workbook validation error: {error}")
    st.stop()


# ==========================================
# READ EXCEL
# ==========================================

try:
    uploaded_file.seek(0)
    data = pd.read_excel(
        uploaded_file,
        sheet_name=None
    )
    st.success("Excel workbook loaded successfully!")

except Exception as error:
    st.error(f"Excel loading failed: {error}")
    st.stop()


# ==========================================
# 2. DATA PREVIEW
# ==========================================

st.header("2. Data Preview")

selected_sheet = st.selectbox(
    "Select sheet to preview",
    list(data.keys())
)

st.dataframe(
    data[selected_sheet].head(10),
    width="stretch"
)


# ==========================================
# 3. RECORD COUNTS
# ==========================================

st.header("3. Record Counts")

columns = st.columns(len(data))

for index, (sheet, dataframe) in enumerate(data.items()):
    with columns[index]:
        st.metric(sheet, len(dataframe))


# ==========================================
# 4. FINANCIAL KPI ANALYSIS
# ==========================================

st.header("4. Financial KPI Analysis")

try:
    kpis = analyze_banking_data(data)

except Exception as error:
    st.error(f"Financial analysis failed: {error}")
    st.stop()

if not isinstance(kpis, dict):
    st.error("Analysis must return a dictionary.")
    st.stop()

st.subheader("Financial Overview")

# Display scalar KPI values
scalar_items = {
    key: value
    for key, value in kpis.items()
    if isinstance(value, (int, float))
    and not isinstance(value, bool)
}

if scalar_items:
    items = list(scalar_items.items())

    for start in range(0, len(items), 4):
        cols = st.columns(4)

        for col, (key, value) in zip(
            cols,
            items[start:start + 4]
        ):
            col.metric(
                key.replace("_", " "),
                display_value(value)
            )

# Display other simple KPI values
for key, value in kpis.items():
    if isinstance(value, str):
        st.write(f"**{key}:** {value}")


# ==========================================
# 5. DATA QUALITY CHECKS
# ==========================================

st.header("5. Data Quality Checks")

quality_keywords = [
    "duplicate",
    "conflict",
    "negative",
    "missing",
    "risk_category",
    "data_quality"
]

quality_found = False

for key, value in kpis.items():
    if any(word in key.lower() for word in quality_keywords):
        quality_found = True
        st.write(f"**{key.replace('_', ' ')}:**")

        if isinstance(value, (pd.DataFrame, pd.Series)):
            st.dataframe(value, width="stretch")
        else:
            st.write(value)

if not quality_found:
    st.info(
        "Detailed data quality results are not separately "
        "provided by the analysis module."
    )


# ==========================================
# 6. DETAILED FINANCIAL SUMMARIES
# ==========================================

st.header("6. Detailed Financial Summaries")

summary_keywords = [
    "status",
    "type",
    "branch",
    "repayment",
    "summary"
]

summary_found = False

for key, value in kpis.items():
    if any(word in key.lower() for word in summary_keywords):
        if isinstance(value, (pd.DataFrame, pd.Series)):
            summary_found = True
            st.subheader(key.replace("_", " "))
            st.dataframe(value, width="stretch")


if not summary_found:
    st.info(
        "Detailed summary tables are not separately "
        "provided by the analysis module."
    )


# ==========================================
# 7. FINANCIAL CHARTS
# ==========================================

st.header("7. Financial Charts")

chart_found = False

for key, value in kpis.items():

    if isinstance(value, pd.DataFrame) and not value.empty:

        numeric_columns = value.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:
            chart_found = True
            st.subheader(key.replace("_", " "))

            chart_data = value.set_index(
                value.columns[0]
            )[numeric_columns]

            st.bar_chart(chart_data)

if not chart_found:
    st.info(
        "Chart-ready summary data is not available "
        "in the KPI output."
    )


# ==========================================
# 8. AI EXECUTIVE REPORT
# ==========================================

st.header("8. AI Executive Report")

model_name = st.text_input(
    "Ollama Model Name",
    value="qwen2.5:3b"
)

if st.button(
    "Generate AI Executive Report",
    type="primary"
):

    with st.spinner("Generating AI financial report..."):

        try:
            report = generate_ai_report(
                kpis,
                model_name=model_name
            )

            st.session_state["ai_report"] = report

        except Exception as error:
            st.error(f"AI report generation failed: {error}")


if st.session_state["ai_report"]:

    st.subheader("AI-Generated Financial Report")

    st.markdown(
        st.session_state["ai_report"]
    )


# ==========================================
# 9. BANKING AI ASSISTANT
# ==========================================

st.header("9. Ask the Banking AI Assistant")

suggested_questions = [
    "What is the overall financial condition of the bank?",
    "Which loan repayment problems need immediate attention?",
    "Which branch has the highest outstanding amount?",
    "What are the major financial risks identified?",
    "What actions should management take to improve loan recovery?"
]

selected_question = st.selectbox(
    "Choose a suggested management question",
    suggested_questions
)

question = st.text_input(
    "Or enter your own question",
    placeholder="Example: Which branch has the highest outstanding amount?"
)

if st.button("Ask Banking AI Assistant"):

    final_question = question.strip() if question.strip() else selected_question

    with st.spinner("Banking AI Assistant is thinking..."):

        try:
            answer = answer_manager_question(
                final_question,
                kpis,
                model_name=model_name
            )

            st.session_state["ai_answer"] = answer

        except Exception as error:
            st.error(f"AI Assistant error: {error}")


if st.session_state["ai_answer"]:

    st.subheader("AI Assistant Answer")
    st.markdown(st.session_state["ai_answer"])


# ==========================================
# 10. DOWNLOAD FINANCIAL REPORT
# ==========================================

st.header("10. Download Financial Report")

if st.session_state["ai_report"]:

    report_text = st.session_state["ai_report"]

    word_file = create_word_report(report_text)

    if word_file:
        st.download_button(
            "Download Word Report",
            data=word_file,
            file_name="Banking_Financial_Report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    pdf_file = create_pdf_report(report_text)

    if pdf_file:
        st.download_button(
            "Download PDF Report",
            data=pdf_file,
            file_name="Banking_Financial_Report.pdf",
            mime="application/pdf"
        )

else:
    st.info("Generate the AI Executive Report to download Word/PDF reports.")


# ==========================================
# 11. RESPONSIBLE AI DISCLAIMER
# ==========================================

st.divider()

st.write(
    """
    **Responsible AI Disclaimer:** This application provides
    financial analysis and decision support only. AI-generated
    findings must be reviewed by authorized banking personnel.
    The system does not automatically approve or reject
    loan applications.
    """
)
