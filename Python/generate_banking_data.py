import pandas as pd
import numpy as np
import random
from faker import Faker
from pathlib import Path
from datetime import datetime, timedelta

# ==========================================
# BANKING & FINANCIAL RISK ANALYTICS PROJECT
# ==========================================

fake = Faker("en_IN")

Faker.seed(42)
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
EXCEL_DIR = BASE_DIR / "Excel"
EXCEL_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = EXCEL_DIR / "Banking_Risk_Analysis_Raw.xlsx"

print("Banking Risk Analytics Project Started!")


# ==========================================
# STEP 1: GENERATE 20 BANK BRANCHES
# ==========================================

cities = [
    "Hyderabad",
    "Bengaluru",
    "Chennai",
    "Mumbai",
    "Delhi",
    "Pune",
    "Kolkata",
    "Visakhapatnam",
    "Vijayawada",
    "Coimbatore"
]

regions = {
    "Hyderabad": "South",
    "Bengaluru": "South",
    "Chennai": "South",
    "Mumbai": "West",
    "Delhi": "North",
    "Pune": "West",
    "Kolkata": "East",
    "Visakhapatnam": "South",
    "Vijayawada": "South",
    "Coimbatore": "South"
}

branches = []

for i in range(1, 21):

    city = cities[(i - 1) % len(cities)]

    branches.append({
        "Branch_ID": f"B{i:03d}",
        "Branch_Name": f"Fictional Bank Branch {i}",
        "City": city,
        "Region": regions[city]
    })

branch_df = pd.DataFrame(branches)

print("20 Branch Records Generated Successfully!")


# ==========================================
# STEP 2: GENERATE 500 CUSTOMERS
# ==========================================

customers = []

employment_types = [
    "Salaried",
    "Self-Employed",
    "Business",
    "Unemployed"
]

for i in range(1, 501):

    customer_id = f"C{i:04d}"

    customer_name = fake.name()

    age = random.randint(21, 65)

    employment = random.choice(employment_types)

    monthly_income = random.randint(15000, 200000)

    city = random.choice(cities)

    matching_branches = branch_df[
        branch_df["City"] == city
    ]

    branch_id = random.choice(
        matching_branches["Branch_ID"].tolist()
    )

    customers.append({
        "Customer_ID": customer_id,
        "Customer_Name": customer_name,
        "Age": age,
        "Employment_Type": employment,
        "Monthly_Income": monthly_income,
        "City": city,
        "Branch_ID": branch_id
    })

customer_df = pd.DataFrame(customers)

print("500 Customer Records Generated Successfully!")


# ==========================================
# STEP 3: GENERATE 700 LOAN APPLICATIONS
# ==========================================

loans = []

loan_types = [
    "Personal",
    "Home",
    "Vehicle"
]

loan_statuses = [
    "Approved",
    "Rejected",
    "Pending"
]

# Ensure enough approved loans for repayments
statuses = (
    ["Approved"] * 500
    + ["Rejected"] * 100
    + ["Pending"] * 100
)

random.shuffle(statuses)

for i in range(1, 701):

    loan_id = f"L{i:04d}"

    customer = customer_df.sample(
        n=1,
        random_state=i
    ).iloc[0]

    customer_id = customer["Customer_ID"]

    branch_id = customer["Branch_ID"]

    loan_type = random.choice(loan_types)

    if loan_type == "Personal":
        loan_amount = random.randint(50000, 1000000)
        tenure = random.choice([12, 24, 36, 48, 60])

    elif loan_type == "Home":
        loan_amount = random.randint(1000000, 10000000)
        tenure = random.choice([120, 180, 240, 300])

    else:
        loan_amount = random.randint(100000, 2500000)
        tenure = random.choice([24, 36, 48, 60, 72])

    interest_rate = round(
        random.uniform(7.0, 15.0), 2
    )

    monthly_rate = interest_rate / (12 * 100)

    emi = (
        loan_amount
        * monthly_rate
        * (1 + monthly_rate) ** tenure
        / ((1 + monthly_rate) ** tenure - 1)
    )

    application_date = fake.date_between(
        start_date="-3y",
        end_date="-1y"
    )

    loan_status = statuses[i - 1]

    loans.append({
        "Loan_ID": loan_id,
        "Customer_ID": customer_id,
        "Loan_Type": loan_type,
        "Loan_Amount": loan_amount,
        "Interest_Rate": interest_rate,
        "Loan_Tenure_Months": tenure,
        "EMI_Amount": round(emi, 2),
        "Application_Date": application_date,
        "Loan_Status": loan_status,
        "Branch_ID": branch_id
    })

loan_df = pd.DataFrame(loans)

print("700 Loan Application Records Generated Successfully!")


# ==========================================
# STEP 4: GENERATE 3000 REPAYMENT RECORDS
# ==========================================

repayments = []

approved_loans = loan_df[
    loan_df["Loan_Status"] == "Approved"
].reset_index(drop=True)

# Fixed reporting date for reproducibility
reporting_date = datetime(2026, 12, 13).date()

for i in range(1, 3001):

    loan = approved_loans.iloc[
        (i - 1) % len(approved_loans)
    ]

    loan_id = loan["Loan_ID"]

    emi_amount = float(loan["EMI_Amount"])

    application_date = loan["Application_Date"]

    # Repayments begin after application
    month_number = (
        (i - 1) // len(approved_loans)
    ) + 1

    due_date = (
        pd.Timestamp(application_date)
        + pd.DateOffset(months=month_number)
    ).date()

    # Keep scheduled repayments before reporting date
    if due_date > reporting_date:
        due_date = reporting_date - timedelta(days=1)

    payment_status = random.choices(
        ["Paid", "Pending", "Overdue", "Partially Paid"],
        weights=[60, 10, 20, 10],
        k=1
    )[0]

    if payment_status == "Paid":

        delay = random.randint(0, 20)

        payment_date = due_date + timedelta(days=delay)

        # Avoid payments after reporting date
        if payment_date > reporting_date:
            payment_date = reporting_date

        amount_paid = emi_amount

    elif payment_status == "Pending":

        payment_date = None

        amount_paid = 0

    elif payment_status == "Overdue":

        payment_date = None

        amount_paid = 0

    else:

        delay = random.randint(0, 30)

        payment_date = due_date + timedelta(days=delay)

        if payment_date > reporting_date:
            payment_date = reporting_date

        amount_paid = round(
            emi_amount * random.uniform(0.2, 0.8), 2
        )

    repayments.append({
        "Repayment_ID": f"R{i:05d}",
        "Loan_ID": loan_id,
        "Due_Date": due_date,
        "Payment_Date": payment_date,
        "Amount_Due": emi_amount,
        "Amount_Paid": round(amount_paid, 2),
        "Payment_Status": payment_status
    })

repayment_df = pd.DataFrame(repayments)

print("3000 Repayment Records Generated Successfully!")


# ==========================================
# STEP 5: INTRODUCE DATA QUALITY ISSUES
# ==========================================

# Keep original generated dataframes intact
raw_customer_df = customer_df.copy()
raw_loan_df = loan_df.copy()
raw_repayment_df = repayment_df.copy()
raw_branch_df = branch_df.copy()

# 1. Missing monthly income
raw_customer_df.loc[
    [4, 14, 24, 34, 44],
    "Monthly_Income"
] = np.nan

# 2. Introduce duplicate customer records safely

# Copy two existing customer records
duplicate_customers = raw_customer_df.iloc[[99, 199]].copy()

# Replace two other records with these duplicates
# Keep the original customer IDs available for loan references
raw_customer_df = pd.concat(
    [raw_customer_df, duplicate_customers],
    ignore_index=True
)

# Remove two records that are not referenced by loans
used_customer_ids = set(raw_loan_df["Customer_ID"])

unused_indices = raw_customer_df[
    ~raw_customer_df["Customer_ID"].isin(used_customer_ids)
].index

if len(unused_indices) < 2:
    raise ValueError(
        "Not enough unreferenced customers to create duplicates safely."
    )

raw_customer_df = raw_customer_df.drop(
    unused_indices[:2]
).reset_index(drop=True)

# 3. Inconsistent city names
raw_customer_df.loc[10, "City"] = "hyderabad"
raw_customer_df.loc[20, "City"] = "HYDERABAD"
raw_customer_df.loc[30, "City"] = "chennai"

# 4. Invalid age values
raw_customer_df.loc[50, "Age"] = -5
raw_customer_df.loc[60, "Age"] = 150

# 5. Unusual income
raw_customer_df.loc[
    70, "Monthly_Income"
] = 99999999

# 6. Inconsistent loan statuses
raw_loan_df.loc[5, "Loan_Status"] = "approved"
raw_loan_df.loc[15, "Loan_Status"] = "APPROVED"
raw_loan_df.loc[25, "Loan_Status"] = "pending"

# 7. Inconsistent repayment statuses
raw_repayment_df.loc[
    10, "Payment_Status"
] = "paid"

raw_repayment_df.loc[
    20, "Payment_Status"
] = "OVERDUE"

# 8. Unusual repayment amount
raw_repayment_df.loc[
    30, "Amount_Paid"
] = -500

# 9. Inconsistent date formats
raw_loan_df["Application_Date"] = (
    raw_loan_df["Application_Date"].astype(str)
)

raw_loan_df.loc[
    40, "Application_Date"
] = pd.to_datetime(
    raw_loan_df.loc[40, "Application_Date"]
).strftime("%d/%m/%Y")

raw_loan_df.loc[
    41, "Application_Date"
] = pd.to_datetime(
    raw_loan_df.loc[41, "Application_Date"]
).strftime("%m/%d/%Y")

print("Intentional Data Quality Issues Added!")


# ==========================================
# STEP 6: VALIDATE RECORD COUNTS
# ==========================================

assert len(raw_customer_df) == 500
assert len(raw_loan_df) == 700
assert len(raw_repayment_df) == 3000
assert len(raw_branch_df) == 20

assert raw_loan_df["Loan_ID"].is_unique
assert raw_repayment_df["Repayment_ID"].is_unique
assert raw_branch_df["Branch_ID"].is_unique

# All customer references must exist
assert set(raw_loan_df["Customer_ID"]).issubset(
    set(raw_customer_df["Customer_ID"])
)

# All repayment references must exist
assert set(raw_repayment_df["Loan_ID"]).issubset(
    set(raw_loan_df["Loan_ID"])
)

print("Record Counts and Relationships Validated!")


# ==========================================
# STEP 7: EXPORT EXCEL WORKBOOK
# ==========================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    raw_customer_df.to_excel(
        writer,
        sheet_name="Customer_Details",
        index=False
    )

    raw_loan_df.to_excel(
        writer,
        sheet_name="Loan_Applications",
        index=False
    )

    raw_repayment_df.to_excel(
        writer,
        sheet_name="Repayment_History",
        index=False
    )

    raw_branch_df.to_excel(
        writer,
        sheet_name="Branch_Details",
        index=False
    )

print("\nExcel Workbook Created Successfully!")

print("\n====================================")
print("BANKING RISK ANALYTICS DATA SUMMARY")
print("====================================")

print("Customer Records:", len(raw_customer_df))
print("Loan Records:", len(raw_loan_df))
print("Repayment Records:", len(raw_repayment_df))
print("Branch Records:", len(raw_branch_df))

total_records = (
    len(raw_customer_df)
    + len(raw_loan_df)
    + len(raw_repayment_df)
    + len(raw_branch_df)
)

print("------------------------------------")
print("TOTAL RECORDS:", total_records)
print("------------------------------------")

print("\nExcel File Location:")
print(OUTPUT_FILE)

print("\nPROJECT PHASE 1 COMPLETED SUCCESSFULLY!")