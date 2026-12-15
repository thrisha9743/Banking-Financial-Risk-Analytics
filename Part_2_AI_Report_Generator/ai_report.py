
import requests
import json
import pandas as pd

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:3b"


# ==========================================
# CONVERT KPI DATA INTO SAFE JSON
# ==========================================

def build_ai_context(kpis):

    if not isinstance(kpis, dict):
        raise ValueError("KPI data must be a dictionary.")

    clean_data = {}

    for key, value in kpis.items():

        if isinstance(value, pd.DataFrame):
            clean_data[key] = value.head(20).to_dict(
                orient="records"
            )

        elif isinstance(value, pd.Series):
            clean_data[key] = value.head(20).to_dict()

        elif isinstance(value, (int, float)):
            clean_data[key] = round(float(value), 2)

        elif isinstance(value, (str, bool)) or value is None:
            clean_data[key] = value

        elif isinstance(value, (list, dict)):
            clean_data[key] = value

        else:
            clean_data[key] = str(value)

    return json.dumps(
        clean_data,
        indent=2,
        ensure_ascii=False,
        default=str
    )


# ==========================================
# OLLAMA API
# ==========================================

def call_ollama(
    prompt,
    model_name=DEFAULT_MODEL,
    max_tokens=450
):

    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "num_predict": max_tokens,
            "num_ctx": 2048,
            "temperature": 0.1,
            "top_p": 0.8
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=(10, 600)
        )

        response.raise_for_status()

        result = response.json()

        answer = result.get("response", "").strip()

        if not answer:
            raise RuntimeError(
                "Ollama returned an empty response."
            )

        return answer

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Check whether Ollama is running."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "AI response timed out. "
            "Please try again."
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Ollama API error: {error}"
        )


# ==========================================
# AI EXECUTIVE REPORT
# ==========================================

def generate_ai_report(
    kpis,
    model_name=DEFAULT_MODEL
):

    context = build_ai_context(kpis)

    prompt = f"""
You are a professional banking financial risk analyst.

Prepare a professional Banking Financial Risk Analysis Report.

IMPORTANT: Use ONLY the following Python-calculated banking data.

BANKING DATA:
{context}

STRICT FINANCIAL ACCURACY RULES:

1. Never invent financial numbers.
2. Never change the supplied KPI values.
3. Never add extra zeros to currency values.
4. Never confuse total loan amount with outstanding amount.
5. Never calculate missing figures by guessing.
6. Do not invent branch rankings.
7. Do not invent loan counts or repayment counts.
8. If a value is unavailable, clearly say it is unavailable.
9. Use the exact figures from the supplied data.
10. Use Indian Rupees (₹) for currency.
11. Python calculations are the source of truth.
12. AI provides decision support only.

Write the report using these sections:

# Banking Financial Risk Analysis Report

## 1. Executive Summary
Summarize the overall banking position using available KPIs.

## 2. Financial Overview
Explain customer count, loan count, total loan amount,
repayments received and outstanding amount.

## 3. Loan Portfolio Analysis
Explain loan categories and their distribution
only when the supplied data supports it.

## 4. Repayment Analysis
Explain repayment status using available figures.

## 5. Overdue Risk Analysis
Discuss overdue accounts, overdue percentage
and overdue balance using exact values.

## 6. Data Quality Findings
Discuss missing dates, duplicates and negative records.

## 7. Branch Performance
Use branch figures only when available.
Do not invent branch rankings.

## 8. Key Financial Risks
Explain the major risks supported by the data.

## 9. Recommendations
Provide five practical management recommendations.

## 10. Management Action Plan
Give immediate, short-term and medium-term actions.

## 11. Conclusion
Give a concise professional conclusion.

Use simple professional English.
Avoid repeating the same information.
Do not make automatic loan approval or rejection decisions.
"""

    return call_ollama(
        prompt=prompt,
        model_name=model_name,
        max_tokens=450
    )


# ==========================================
# BANKING AI ASSISTANT
# ==========================================

def answer_manager_question(
    question,
    kpis,
    model_name=DEFAULT_MODEL
):

    if not question or not question.strip():
        raise ValueError(
            "Please enter a management question."
        )

    context = build_ai_context(kpis)

    prompt = f"""
You are a professional banking financial analyst.

BANKING DATA:
{context}

MANAGER QUESTION:
{question}

RULES:

1. Answer using only the supplied banking data.
2. Never invent financial numbers.
3. Never change Python-calculated KPI values.
4. Do not add extra zeros to amounts.
5. Use Indian Rupees (₹).
6. If information is unavailable, say so.
7. Give practical management recommendations.
8. Do not automatically approve or reject loans.
9. Python calculations are the source of truth.

Give a clear and direct answer in professional English.
Use short paragraphs and bullet points.
"""

    return call_ollama(
        prompt=prompt,
        model_name=model_name,
        max_tokens=180
    )
