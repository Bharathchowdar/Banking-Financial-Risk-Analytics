import pandas as pd
import numpy as np
import random
from faker import Faker
from datetime import timedelta

fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)

# =====================================================
# CONFIG
# =====================================================

NUM_CUSTOMERS = 500
NUM_LOANS = 700
NUM_REPAYMENTS = 3000
NUM_BRANCHES = 20

OUTPUT_FILE = r"../Excel/Banking_Risk_Analysis_Raw.xlsx"

cities = [
    "Hyderabad",
    "Mumbai",
    "Delhi",
    "Bangalore",
    "Chennai",
    "Pune",
    "Kolkata",
    "Ahmedabad",
    "Jaipur",
    "Lucknow",
]

regions = ["North", "South", "East", "West", "Central"]

employment_types = [
    "Salaried",
    "Self-Employed",
    "Business",
    "Retired"
]

loan_types = [
    "Personal Loan",
    "Home Loan",
    "Vehicle Loan"
]

loan_statuses = [
    "Approved",
    "Rejected",
    "Pending"
]

payment_statuses = [
    "Paid",
    "Partial",
    "Missed",
    "Late"
]

# =====================================================
# BRANCH DATA
# =====================================================

branches = []

for i in range(1, NUM_BRANCHES + 1):
    branches.append({
        "Branch_ID": f"BR{i:03d}",
        "Branch_Name": f"FinTrust Branch {i}",
        "City": random.choice(cities),
        "Region": random.choice(regions)
    })

branch_df = pd.DataFrame(branches)

# =====================================================
# CUSTOMER DATA
# =====================================================

customers = []

for i in range(1, NUM_CUSTOMERS + 1):
    customers.append({
        "Customer_ID": f"CUST{i:04d}",
        "Customer_Name": fake.name(),
        "Age": random.randint(21, 65),
        "Employment_Type": random.choice(employment_types),
        "Monthly_Income": random.randint(25000, 200000),
        "City": random.choice(cities),
        "Branch_ID": random.choice(branch_df["Branch_ID"].tolist())
    })

customer_df = pd.DataFrame(customers)

# =====================================================
# LOANS
# =====================================================

loans = []

for i in range(1, NUM_LOANS + 1):

    customer_id = random.choice(
        customer_df["Customer_ID"].tolist()
    )

    loan_amount = random.randint(50000, 2000000)

    interest = round(
        random.uniform(7.0, 15.0),
        2
    )

    tenure = random.choice(
        [12, 24, 36, 48, 60, 84, 120]
    )

    emi = round(
        loan_amount / tenure,
        2
    )

    app_date = fake.date_between(
        start_date="-4y",
        end_date="today"
    )

    branch = customer_df.loc[
        customer_df["Customer_ID"] == customer_id,
        "Branch_ID"
    ].values[0]

    loans.append({
        "Loan_ID": f"LOAN{i:04d}",
        "Customer_ID": customer_id,
        "Loan_Type": random.choice(loan_types),
        "Loan_Amount": loan_amount,
        "Interest_Rate": interest,
        "Loan_Tenure_Months": tenure,
        "EMI_Amount": emi,
        "Application_Date": app_date,
        "Loan_Status": random.choice(loan_statuses),
        "Branch_ID": branch
    })

loan_df = pd.DataFrame(loans)

# =====================================================
# REPAYMENTS
# =====================================================

repayments = []

for i in range(1, NUM_REPAYMENTS + 1):

    loan = loan_df.sample(1).iloc[0]

    due_date = fake.date_between(
        start_date="-2y",
        end_date="today"
    )

    status = random.choice(payment_statuses)

    amount_due = loan["EMI_Amount"]

    if status == "Paid":
        amount_paid = amount_due
        payment_date = due_date

    elif status == "Late":
        amount_paid = amount_due
        payment_date = due_date + timedelta(
            days=random.randint(1, 45)
        )

    elif status == "Partial":
        amount_paid = round(
            amount_due * random.uniform(0.2, 0.9),
            2
        )
        payment_date = due_date + timedelta(
            days=random.randint(1, 20)
        )

    else:
        amount_paid = 0
        payment_date = pd.NaT

    repayments.append({
        "Repayment_ID": f"REP{i:06d}",
        "Loan_ID": loan["Loan_ID"],
        "Due_Date": due_date,
        "Payment_Date": payment_date,
        "Amount_Due": amount_due,
        "Amount_Paid": amount_paid,
        "Payment_Status": status
    })

repayment_df = pd.DataFrame(repayments)

# =====================================================
# INSERT DATA QUALITY ISSUES
# =====================================================

# Missing values

for idx in random.sample(
    list(customer_df.index),
    10
):
    customer_df.loc[idx, "City"] = np.nan

for idx in random.sample(
    list(customer_df.index),
    10
):
    customer_df.loc[idx, "Employment_Type"] = np.nan

# Invalid ages

customer_df.loc[0, "Age"] = 15
customer_df.loc[1, "Age"] = 90

# Unusual income values

customer_df.loc[2, "Monthly_Income"] = -5000
customer_df.loc[3, "Monthly_Income"] = 9999999

# Duplicate customers

duplicates = customer_df.sample(
    5,
    random_state=42
)

customer_df = pd.concat(
    [customer_df, duplicates],
    ignore_index=True
)

# Inconsistent Loan Status Labels

loan_df.loc[0, "Loan_Status"] = "approved"
loan_df.loc[1, "Loan_Status"] = "APPROVED"
loan_df.loc[2, "Loan_Status"] = "pending"

# Inconsistent Date Formats

loan_df.loc[0, "Application_Date"] = "01-02-2024"
loan_df.loc[1, "Application_Date"] = "2024/02/01"
loan_df.loc[2, "Application_Date"] = "Feb 01 2024"

# Invalid numeric value

repayment_df.loc[0, "Amount_Due"] = -1000

# =====================================================
# VALIDATION REPORT
# =====================================================

validation = []

validation.append([
    "Customer Count",
    len(customer_df)
])

validation.append([
    "Loan Count",
    len(loan_df)
])

validation.append([
    "Repayment Count",
    len(repayment_df)
])

validation.append([
    "Branch Count",
    len(branch_df)
])

validation.append([
    "Duplicate Customers",
    customer_df.duplicated(
        subset=["Customer_ID"]
    ).sum()
])

validation.append([
    "Missing Cities",
    customer_df["City"].isna().sum()
])

validation.append([
    "Missing Employment",
    customer_df["Employment_Type"].isna().sum()
])

validation_df = pd.DataFrame(
    validation,
    columns=["Metric", "Value"]
)

# =====================================================
# ISSUES LOG
# =====================================================

issues_log = pd.DataFrame({
    "Issue": [
        "Missing City",
        "Missing Employment Type",
        "Duplicate Customer Records",
        "Invalid Age",
        "Unusual Income",
        "Inconsistent Status",
        "Date Format Issue",
        "Invalid Amount_Due"
    ],
    "Reason": [
        "Missing values",
        "Missing values",
        "Testing duplicate removal",
        "Validation testing",
        "Outlier handling",
        "Data standardization",
        "Date cleaning",
        "Numeric validation"
    ]
})

# =====================================================
# EXPORT EXCEL
# =====================================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    customer_df.to_excel(
        writer,
        sheet_name="Customer_Details",
        index=False
    )

    loan_df.to_excel(
        writer,
        sheet_name="Loan_Applications",
        index=False
    )

    repayment_df.to_excel(
        writer,
        sheet_name="Repayment_History",
        index=False
    )

    branch_df.to_excel(
        writer,
        sheet_name="Branch_Details",
        index=False
    )

    validation_df.to_excel(
        writer,
        sheet_name="Validation_Report",
        index=False
    )

    issues_log.to_excel(
        writer,
        sheet_name="Data_Quality_Issues",
        index=False
    )

print("=" * 60)
print("Workbook Generated Successfully")
print(OUTPUT_FILE)
print("=" * 60)