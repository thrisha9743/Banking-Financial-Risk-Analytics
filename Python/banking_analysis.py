
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "Excel" / "Banking_Risk_Analysis_Raw.xlsx"
output_folder = BASE_DIR / "Python" / "output"

output_folder.mkdir(exist_ok=True)

# Load data
loans = pd.read_excel(file_path, sheet_name="Loan_Applications")
repayments = pd.read_excel(file_path, sheet_name="Repayment_History")

# Clean loan status
loans["Loan_Status"] = (
    loans["Loan_Status"].astype(str).str.strip().str.title()
)

# Clean payment status
repayments["Payment_Status"] = (
    repayments["Payment_Status"].astype(str).str.strip().str.title()
)

# Numeric conversion
repayments["Amount_Due"] = pd.to_numeric(
    repayments["Amount_Due"], errors="coerce"
).fillna(0)

repayments["Amount_Paid"] = pd.to_numeric(
    repayments["Amount_Paid"], errors="coerce"
).fillna(0)

# Outstanding amount
repayments["Outstanding_Amount"] = (
    repayments["Amount_Due"] - repayments["Amount_Paid"]
).clip(lower=0)

# 1. Loan status report
loan_status = (
    loans.groupby("Loan_Status")
    .size()
    .reset_index(name="Application_Count")
)

loan_status["Percentage"] = (
    loan_status["Application_Count"] / len(loans) * 100
).round(2)

loan_status.to_csv(
    output_folder / "loan_status_report.csv", index=False
)

# 2. Loan type report
loan_type = (
    loans.groupby("Loan_Type")
    .agg(
        Application_Count=("Loan_ID", "count"),
        Total_Loan_Amount=("Loan_Amount", "sum")
    )
    .reset_index()
)

loan_type.to_csv(
    output_folder / "loan_type_report.csv", index=False
)

# 3. Branch report
branch_report = (
    loans.groupby("Branch_ID")
    .agg(
        Application_Count=("Loan_ID", "count"),
        Total_Loan_Amount=("Loan_Amount", "sum")
    )
    .reset_index()
)

branch_report.to_csv(
    output_folder / "branch_report.csv", index=False
)

# 4. Repayment report
repayment_report = (
    repayments.groupby("Payment_Status")
    .agg(
        Record_Count=("Repayment_ID", "count"),
        Amount_Due=("Amount_Due", "sum"),
        Amount_Paid=("Amount_Paid", "sum"),
        Outstanding_Amount=("Outstanding_Amount", "sum")
    )
    .reset_index()
)

repayment_report.to_csv(
    output_folder / "repayment_report.csv", index=False
)

# 5. Loan-wise outstanding report
loan_outstanding = (
    repayments.groupby("Loan_ID")
    .agg(
        Amount_Due=("Amount_Due", "sum"),
        Amount_Paid=("Amount_Paid", "sum"),
        Outstanding_Amount=("Outstanding_Amount", "sum")
    )
    .reset_index()
    .sort_values("Outstanding_Amount", ascending=False)
)

loan_outstanding.to_csv(
    output_folder / "loan_outstanding_report.csv", index=False
)

# 6. Full repayment details
repayments.to_csv(
    output_folder / "repayment_details.csv", index=False
)

print("BANKING REPORT EXPORT COMPLETED")
print("--------------------------------")
print("1. loan_status_report.csv")
print("2. loan_type_report.csv")
print("3. branch_report.csv")
print("4. repayment_report.csv")
print("5. loan_outstanding_report.csv")
print("6. repayment_details.csv")
print("\nAll CSV reports saved successfully!")
print("Output folder:", output_folder)
