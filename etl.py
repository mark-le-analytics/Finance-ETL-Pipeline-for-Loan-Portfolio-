"""
etl.py
======
Finance ETL pipeline with:
- Data cleaning
- Validation logging
- Row-level reconciliation checks
- Clean Excel reporting
"""

import pandas as pd
from datetime import datetime

# Step 1 - Extract
print("Step 1 - Loading data...")

loans_raw = pd.read_csv("loans.csv")
transactions_raw = pd.read_csv("transactions.csv")

validation_log = []

# Step 2 - Clean
print("\nStep 2 - Cleaning data...")

loans = loans_raw.copy()
transactions = transactions_raw.copy()

# Fix dates
loans["issue_date"] = pd.to_datetime(loans["issue_date"], format="mixed", dayfirst=True, errors="coerce")
loans["due_date"] = pd.to_datetime(loans["due_date"], format="mixed", dayfirst=True, errors="coerce")
transactions["payment_date"] = pd.to_datetime(transactions["payment_date"], format="mixed", dayfirst=True, errors="coerce")

validation_log.append(f"Invalid loan dates: {loans['issue_date'].isna().sum()}")
validation_log.append(f"Invalid transaction dates: {transactions['payment_date'].isna().sum()}")

# Remove duplicate transactions
before = len(transactions)
transactions = transactions.drop_duplicates(subset="transaction_id")
validation_log.append(f"Duplicate transactions removed: {before - len(transactions)}")

# Handle missing borrower names
missing_names = loans["borrower_name"].isna().sum()
loans["borrower_name"] = loans["borrower_name"].fillna("Unknown")
validation_log.append(f"Missing borrower names filled: {missing_names}")

# Remove invalid loan amounts
invalid_loans = loans[loans["loan_amount"] <= 0]
validation_log.append(f"Invalid loan amounts removed: {len(invalid_loans)}")
loans = loans[loans["loan_amount"] > 0]

# Step 3 - Transform
print("\nStep 3 - Calculating metrics...")

repayments = (
    transactions
    .groupby("loan_id")["amount_paid"]
    .sum()
    .reset_index()
    .rename(columns={"amount_paid": "total_repaid"})
)

summary = loans.merge(repayments, on="loan_id", how="left")
summary["total_repaid"] = summary["total_repaid"].fillna(0)

today = pd.Timestamp(datetime.today().date())

summary["outstanding_balance"] = (summary["loan_amount"] - summary["total_repaid"]).clip(lower=0)

summary["repayment_rate_pct"] = (
    (summary["total_repaid"] / summary["loan_amount"]) * 100
).round(2)

summary["days_overdue"] = (today - summary["due_date"]).dt.days.clip(lower=0)

summary["in_arrears"] = (
    (summary["days_overdue"] > 0) & (summary["outstanding_balance"] > 0)
)

# Step 4 - Validation & reconciliation
print("\nStep 4 - Running validation checks...")

tolerance = 1

summary["overpaid_flag"] = summary["total_repaid"] > (summary["loan_amount"] + tolerance)
validation_log.append(f"Loans overpaid: {summary['overpaid_flag'].sum()}")

missing_interest = summary["interest_rate"].isna()
validation_log.append(f"Missing interest rates: {missing_interest.sum()}")

no_repayments = summary["total_repaid"] == 0
validation_log.append(f"Loans with no repayments: {no_repayments.sum()}")

high_repayment = summary["repayment_rate_pct"] > 150
validation_log.append(f"Unrealistic repayment rates (>150%): {high_repayment.sum()}")

negative_balances = summary[summary["outstanding_balance"] < 0]
validation_log.append(f"Negative balances: {len(negative_balances)}")

total_lent = summary["loan_amount"].sum()
total_repaid = summary["total_repaid"].sum()
total_outstanding = summary["outstanding_balance"].sum()

validation_log.append(f"Total lent: {round(total_lent,2)}")
validation_log.append(f"Total repaid: {round(total_repaid,2)}")
validation_log.append(f"Total outstanding: {round(total_outstanding,2)}")

if total_repaid > total_lent:
    validation_log.append("Warning: total repaid exceeds total lent")

# Step 5 - Reporting (clean export layer)
print("\nStep 5 - Preparing reports...")

export_df = summary.copy()

# Format dates 
export_df["issue_date"] = export_df["issue_date"].dt.strftime("%Y-%m-%d")
export_df["due_date"] = export_df["due_date"].dt.strftime("%Y-%m-%d")

# Round values
export_df = export_df.round({
    "loan_amount": 2,
    "total_repaid": 2,
    "outstanding_balance": 2
})

loan_summary = export_df[[
    "loan_id",
    "borrower_name",
    "loan_amount",
    "total_repaid",
    "outstanding_balance",
    "repayment_rate_pct",
    "issue_date",
    "due_date",
    "days_overdue",
    "in_arrears",
    "overpaid_flag",
    "status",
    "interest_rate",
    "term_months",
]]

# Validation dataset 
validation_issues = export_df[
    (export_df["overpaid_flag"]) |
    (export_df["interest_rate"].isna()) |
    (export_df["total_repaid"] == 0) |
    (export_df["repayment_rate_pct"] > 150)
]

portfolio_overview = pd.DataFrame([{
    "Total Loans": len(loan_summary),
    "Total Lent ($)": round(total_lent, 2),
    "Total Repaid ($)": round(total_repaid, 2),
    "Total Outstanding ($)": round(total_outstanding, 2),
    "Loans in Arrears": int(loan_summary["in_arrears"].sum()),
    "Arrears Rate (%)": round((loan_summary["in_arrears"].mean() * 100), 2),
    "Avg Repayment Rate (%)": round(loan_summary["repayment_rate_pct"].mean(), 2)
}])

# Step 6 - Export
print("\nStep 6 - Exporting...")

with pd.ExcelWriter("loan_report.xlsx", engine="openpyxl") as writer:
    loan_summary.to_excel(writer, sheet_name="Loan Summary", index=False)
    portfolio_overview.to_excel(writer, sheet_name="Portfolio Overview", index=False)
    validation_issues.to_excel(writer, sheet_name="Validation Issues", index=False)

# Save validation log
with open("validation_report.txt", "w") as f:
    for line in validation_log:
        f.write(line + "\n")

print("Done")