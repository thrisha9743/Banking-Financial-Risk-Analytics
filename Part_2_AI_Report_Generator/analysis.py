
import pandas as pd
from datetime import date


def analyze_banking_data(data):
    # 1. Create separate copies. Original Excel data is not modified.
    customers = data["Customer_Details"].copy()
    loans = data["Loan_Applications"].copy()
    repayments = data["Repayment_History"].copy()
    branches = data["Branch_Details"].copy()

    # 2. Clean column names.
    for df in [customers, loans, repayments, branches]:
        df.columns = df.columns.astype(str).str.strip()

    # 3. Remove identical duplicate customer records.
    duplicate_customer_ids = (
        customers.loc[
            customers["Customer_ID"].duplicated(keep=False),
            "Customer_ID"
        ].dropna().unique().tolist()
    )

    conflicting_customer_ids = []

    for customer_id in duplicate_customer_ids:
        records = customers[
            customers["Customer_ID"] == customer_id
        ]

        if records.drop(columns=["Customer_ID"]).nunique(
            dropna=False
        ).max() > 1:
            conflicting_customer_ids.append(customer_id)

    # Remove duplicates only when all records for that ID are identical.
    for customer_id in duplicate_customer_ids:
        if customer_id not in conflicting_customer_ids:
            customers = customers.drop_duplicates(
                subset=["Customer_ID"],
                keep="first"
            )

    # 4. Standardize status values.
    loans["Loan_Status"] = (
        loans["Loan_Status"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.title()
    )

    repayments["Payment_Status"] = (
        repayments["Payment_Status"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.title()
    )

    # 5. Convert financial columns into numbers.
    for column in ["Loan_Amount", "EMI_Amount"]:
        loans[column] = pd.to_numeric(
            loans[column], errors="coerce"
        ).fillna(0)

    for column in ["Amount_Due", "Amount_Paid"]:
        repayments[column] = pd.to_numeric(
            repayments[column], errors="coerce"
        ).fillna(0)

    # 6. Identify invalid negative payments.
    negative_payment_rows = repayments["Amount_Paid"] < 0
    negative_payment_count = int(negative_payment_rows.sum())
    negative_payment_total = float(
        repayments.loc[negative_payment_rows, "Amount_Paid"].sum()
    )

    # Do not count negative payments as money received.
    repayments["Effective_Amount_Paid"] = (
        repayments["Amount_Paid"].clip(lower=0)
    )

    # 7. Calculate outstanding amount.
    repayments["Outstanding"] = (
        repayments["Amount_Due"]
        - repayments["Effective_Amount_Paid"]
    ).clip(lower=0)

    # 8. Identify overdue repayments.
    due_dates = pd.to_datetime(
        repayments["Due_Date"], errors="coerce"
    )

    explicit_overdue = repayments["Payment_Status"].isin(
        ["Overdue", "Late", "Missed", "Defaulted"]
    )

    date_based_overdue = (
        due_dates.notna()
        & (due_dates.dt.date < date.today())
    )

    repayments["Is_Overdue"] = (
        repayments["Outstanding"].gt(0)
        & (explicit_overdue | date_based_overdue)
    )

    # Outstanding balance belonging to overdue repayments.
    repayments["Overdue_Outstanding"] = (
        repayments["Outstanding"].where(
            repayments["Is_Overdue"], 0
        )
    )

    # 9. Calculate main KPIs.
    total_customers = customers["Customer_ID"].nunique()
    total_loans = loans["Loan_ID"].nunique()

    total_loan_amount = loans["Loan_Amount"].sum()
    repayments_received = repayments["Effective_Amount_Paid"].sum()
    total_amount_due = repayments["Amount_Due"].sum()
    outstanding_amount = repayments["Outstanding"].sum()

    overdue_rows = repayments[
        repayments["Is_Overdue"]
    ].copy()

    overdue_loan_count = overdue_rows["Loan_ID"].nunique()
    overdue_balance = overdue_rows["Outstanding"].sum()

    overdue_percentage = (
        overdue_loan_count / total_loans * 100
        if total_loans else 0
    )

    # 10. Loan status summary.
    loan_status_summary = (
        loans.groupby("Loan_Status", dropna=False)
        .agg(
            Loan_Count=("Loan_ID", "nunique"),
            Loan_Amount=("Loan_Amount", "sum")
        )
        .reset_index()
    )

    # 11. Loan type summary.
    loan_type_summary = (
        loans.groupby("Loan_Type", dropna=False)
        .agg(
            Loan_Count=("Loan_ID", "nunique"),
            Total_Loan_Amount=("Loan_Amount", "sum")
        )
        .reset_index()
    )

    overdue_loan_ids = set(
        overdue_rows["Loan_ID"].dropna()
    )

    loans["Is_Overdue"] = loans["Loan_ID"].isin(
        overdue_loan_ids
    )

    category_overdue = (
        loans.groupby("Loan_Type", dropna=False)
        .agg(
            Total_Loans=("Loan_ID", "nunique"),
            Overdue_Loans=("Is_Overdue", "sum")
        )
        .reset_index()
    )

    category_overdue["Overdue_Percentage"] = (
        category_overdue["Overdue_Loans"]
        / category_overdue["Total_Loans"].replace(0, pd.NA)
        * 100
    ).fillna(0)

    loan_type_summary = loan_type_summary.merge(
        category_overdue,
        on="Loan_Type",
        how="left"
    )

    # 12. Branch-wise loan analysis.
    branch_loans = (
        loans.groupby("Branch_ID", dropna=False)
        .agg(
            Total_Loans=("Loan_ID", "nunique"),
            Total_Loan_Amount=("Loan_Amount", "sum")
        )
        .reset_index()
    )

    loan_branch_map = loans[
        ["Loan_ID", "Branch_ID"]
    ].drop_duplicates(subset=["Loan_ID"])

    repayment_branch = repayments.merge(
        loan_branch_map,
        on="Loan_ID",
        how="left"
    )

    branch_repayments = (
        repayment_branch.groupby("Branch_ID", dropna=False)
        .agg(
            Repayments_Received=(
                "Effective_Amount_Paid", "sum"
            ),
            Amount_Due=("Amount_Due", "sum"),
            Outstanding_Amount=("Outstanding", "sum"),
            Overdue_Balance=("Overdue_Outstanding", "sum")
        )
        .reset_index()
    )

    branch_performance = branch_loans.merge(
        branch_repayments,
        on="Branch_ID",
        how="left"
    )

    branch_performance = branch_performance.merge(
        branches[
            ["Branch_ID", "Branch_Name", "City", "Region"]
        ].drop_duplicates(subset=["Branch_ID"]),
        on="Branch_ID",
        how="left"
    )

    numeric_branch_columns = [
        "Repayments_Received",
        "Amount_Due",
        "Outstanding_Amount",
        "Overdue_Balance"
    ]

    branch_performance[numeric_branch_columns] = (
        branch_performance[numeric_branch_columns].fillna(0)
    )

    # 13. Repayment status summary.
    repayment_summary = (
        repayments.groupby("Payment_Status", dropna=False)
        .agg(
            Repayment_Count=("Repayment_ID", "nunique"),
            Amount_Due=("Amount_Due", "sum"),
            Amount_Paid=("Effective_Amount_Paid", "sum"),
            Outstanding_Amount=("Outstanding", "sum")
        )
        .reset_index()
    )

    # 14. Risk category summary.
    if "Risk_Category" in loans.columns:
        risk_distribution = (
            loans.groupby("Risk_Category", dropna=False)
            .agg(
                Loan_Count=("Loan_ID", "nunique"),
                Loan_Amount=("Loan_Amount", "sum")
            )
            .reset_index()
        )
        risk_note = (
            "Risk distribution calculated from Risk_Category."
        )
    else:
        risk_distribution = pd.DataFrame()
        risk_note = (
            "Risk_Category column is not available in the workbook. "
            "Risk distribution cannot be calculated."
        )

    # 15. Generate observations.
    observations = []

    if not branch_performance.empty:
        highest_loan_branch = branch_performance.loc[
            branch_performance["Total_Loan_Amount"].idxmax()
        ]

        highest_outstanding_branch = branch_performance.loc[
            branch_performance["Outstanding_Amount"].idxmax()
        ]

        highest_overdue_branch = branch_performance.loc[
            branch_performance["Overdue_Balance"].idxmax()
        ]

        observations.append(
            "Branch with highest loan amount: "
            f"{highest_loan_branch.get('Branch_Name', 'Unknown')} "
            f"(Rs. {highest_loan_branch['Total_Loan_Amount']:,.2f})."
        )

        observations.append(
            "Branch with highest outstanding amount: "
            f"{highest_outstanding_branch.get('Branch_Name', 'Unknown')} "
            f"(Rs. {highest_outstanding_branch['Outstanding_Amount']:,.2f})."
        )

        observations.append(
            "Branch with highest overdue balance: "
            f"{highest_overdue_branch.get('Branch_Name', 'Unknown')} "
            f"(Rs. {highest_overdue_branch['Overdue_Balance']:,.2f})."
        )

    if not loan_type_summary.empty:
        highest_category = loan_type_summary.loc[
            loan_type_summary["Total_Loan_Amount"].idxmax()
        ]

        observations.append(
            "Loan category with highest loan amount: "
            f"{highest_category['Loan_Type']} "
            f"(Rs. {highest_category['Total_Loan_Amount']:,.2f})."
        )

    observations.append(
        f"Overdue loans: {overdue_loan_count} out of "
        f"{total_loans} loans ({overdue_percentage:.2f}%)."
    )

    # 16. Data quality notes.
    data_quality_notes = [
        f"Identical duplicate customer IDs found: "
        f"{len(duplicate_customer_ids) - len(conflicting_customer_ids)}. "
        "Identical duplicate records were removed from the analysis copy.",
        f"Customer IDs with conflicting records: "
        f"{len(conflicting_customer_ids)}.",
        f"Negative payment records found: {negative_payment_count}. "
        "Negative amounts were excluded from received-payment calculations "
        "and should be investigated.",
        f"Missing payment dates: "
        f"{int(repayments['Payment_Date'].isna().sum())}.",
    ]

    # 17. Final results.
    results = {
        "total_customers": int(total_customers),
        "total_loans": int(total_loans),
        "total_loan_amount": round(float(total_loan_amount), 2),
        "total_repayments_received": round(float(repayments_received), 2),
        "total_amount_due": round(float(total_amount_due), 2),
        "outstanding_amount": round(float(outstanding_amount), 2),
        "overdue_accounts": int(overdue_loan_count),
        "overdue_percentage": round(float(overdue_percentage), 2),
        "overdue_balance": round(float(overdue_balance), 2),
        "negative_payment_count": negative_payment_count,
        "negative_payment_total": round(negative_payment_total, 2),
        "loan_status_summary": loan_status_summary,
        "loan_type_summary": loan_type_summary,
        "branch_performance": branch_performance,
        "repayment_summary": repayment_summary,
        "risk_distribution": risk_distribution,
        "risk_note": risk_note,
        "observations": observations,
        "data_quality_notes": data_quality_notes,
        "metric_definitions": {
            "total_customers": (
                "Distinct Customer_ID count after removing identical "
                "duplicate customer records."
            ),
            "total_loans": (
                "Distinct Loan_ID count across all loan statuses."
            ),
            "total_loan_amount": (
                "Sum of Loan_Amount across all loan records, "
                "including approved, rejected and pending applications."
            ),
            "outstanding_amount": (
                "Sum of positive Amount_Due minus non-negative "
                "Amount_Paid per repayment row."
            ),
            "overdue_accounts": (
                "Distinct loans with an overdue repayment and "
                "a positive outstanding balance."
            ),
            "overdue_percentage": (
                "Overdue loans divided by all distinct loans, multiplied by 100."
            )
        }
    }

    return results
