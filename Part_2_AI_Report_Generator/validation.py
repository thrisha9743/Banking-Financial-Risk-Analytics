import pandas as pd

REQUIRED_COLUMNS = {
    "Customer_Details": [
        "Customer_ID",
        "Customer_Name",
        "Age",
        "Employment_Type",
        "Monthly_Income",
        "City",
        "Branch_ID",
    ],
    "Loan_Applications": [
        "Loan_ID",
        "Customer_ID",
        "Loan_Type",
        "Loan_Amount",
        "Interest_Rate",
        "Loan_Tenure_Months",
        "EMI_Amount",
        "Application_Date",
        "Loan_Status",
        "Branch_ID",
    ],
    "Repayment_History": [
        "Repayment_ID",
        "Loan_ID",
        "Due_Date",
        "Payment_Date",
        "Amount_Due",
        "Amount_Paid",
        "Payment_Status",
    ],
    "Branch_Details": [
        "Branch_ID",
        "Branch_Name",
        "City",
        "Region",
    ],
}


def validate_workbook(uploaded_file):
    """
    Validate the uploaded banking Excel workbook.
    Returns validation status, messages, and loaded data.
    """

    result = {
        "valid": False,
        "messages": [],
        "data": {},
    }

    try:
        uploaded_file.seek(0)
        excel_file = pd.ExcelFile(uploaded_file)

        # Check required sheets
        missing_sheets = [
            sheet for sheet in REQUIRED_COLUMNS
            if sheet not in excel_file.sheet_names
        ]

        if missing_sheets:
            result["messages"].append(
                f"Missing required sheets: {', '.join(missing_sheets)}"
            )
            return result

        # Read and validate each required sheet
        for sheet_name, required_columns in REQUIRED_COLUMNS.items():
            df = pd.read_excel(excel_file, sheet_name=sheet_name)

            # Remove accidental spaces from column names
            df.columns = df.columns.astype(str).str.strip()

            if df.empty:
                result["messages"].append(
                    f"{sheet_name} is empty."
                )
                return result

            missing_columns = [
                column for column in required_columns
                if column not in df.columns
            ]

            if missing_columns:
                result["messages"].append(
                    f"{sheet_name} is missing columns: "
                    f"{', '.join(missing_columns)}"
                )
                return result

            result["data"][sheet_name] = df

        result["valid"] = True
        result["messages"].append(
            "Workbook validation successful. All required sheets and columns are available."
        )

    except Exception as error:
        result["messages"].append(
            f"Unable to read Excel workbook: {error}"
        )

    return result
