"""

Creates highly messy financial datasets to simulate real-world finance systems.

ISSUES:
- High duplicate rate (10%)
- Missing values across multiple fields
- Invalid loan amounts (negative, zero)
- Corrupted transaction amounts
- Broken / impossible dates
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker("en_AU")
random.seed(42)
np.random.seed(42)


NUM_LOANS = 2000

def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

def messy_date_format(dt):
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%d/%m"]
    return dt.strftime(random.choice(formats))

def maybe_corrupt_date(dt):
    if random.random() < 0.05:
        return "INVALID_DATE"
    return messy_date_format(dt)

# LOAN

loan_ids = [f"L{str(i).zfill(5)}" for i in range(1, NUM_LOANS + 1)]

loans = []

for loan_id in loan_ids:
    issue_date = random_date(datetime(2022,1,1), datetime(2024,6,30))
    term_months = random.choice([6, 12, 18, 24])
    due_date = issue_date + timedelta(days=term_months * 30)

    # Invalid loan amounts
    if random.random() < 0.03:
        loan_amount = random.choice([0, -5000])
    else:
        loan_amount = round(random.uniform(5_000, 250_000), 2)

    interest_rate = round(random.uniform(0.05, 0.25), 4)
    status = random.choices(
        ["active", "closed", "defaulted"],
        weights=[0.6, 0.3, 0.1]
    )[0]

    # Missing borrower name (~15%)
    borrower_name = fake.name() if random.random() > 0.15 else np.nan

    # Missing interest rate (~5%)
    if random.random() < 0.05:
        interest_rate = np.nan

    loans.append({
        "loan_id": loan_id,
        "borrower_name": borrower_name,
        "loan_amount": loan_amount,
        "issue_date": maybe_corrupt_date(issue_date),
        "due_date": maybe_corrupt_date(due_date),
        "term_months": term_months,
        "interest_rate": interest_rate,
        "status": status,
    })

loans_df = pd.DataFrame(loans)

print(f"[OK] Loans generated: {len(loans_df)}")


# TRANSACTIONS

transactions = []
counter = 1

for _, loan in loans_df.iterrows():
    loan_id = loan["loan_id"]

    try:
        issue_date = pd.to_datetime(loan["issue_date"], errors="coerce")
    except:
        issue_date = None

    if pd.isna(issue_date):
        continue

    loan_amount = loan["loan_amount"]

    if loan["status"] == "defaulted":
        num_payments = random.randint(0, 2)
    elif loan["status"] == "closed":
        num_payments = loan["term_months"]
    else:
        num_payments = random.randint(0, loan["term_months"])

    for m in range(1, num_payments + 1):
        payment_date = issue_date + timedelta(days=m * 30)

        if loan_amount <= 0:
            amount_paid = random.uniform(-1000, 1000)  # corrupted
        else:
            base = loan_amount / loan["term_months"]
            variance = random.uniform(-0.2, 0.2) * base
            amount_paid = round(base + variance, 2)

        # Inject missing amounts (~5%)
        if random.random() < 0.05:
            amount_paid = np.nan

        transactions.append({
            "transaction_id": f"T{str(counter).zfill(6)}",
            "loan_id": loan_id,
            "payment_date": maybe_corrupt_date(payment_date),
            "amount_paid": amount_paid,
        })
        counter += 1

transactions_df = pd.DataFrame(transactions)

print(f"[OK] Transactions generated: {len(transactions_df)}")


# DUPLICATES

num_dupes = int(len(transactions_df) * 0.10)
dupes = transactions_df.sample(n=num_dupes, random_state=42)

transactions_df = pd.concat([transactions_df, dupes], ignore_index=True)
transactions_df = transactions_df.sample(frac=1).reset_index(drop=True)

print(f"[OK] Duplicates injected: {num_dupes}")


# SAVE 

loans_df.to_csv("loans.csv", index=False)
transactions_df.to_csv("transactions.csv", index=False)

print("\nFiles saved: loans.csv, transactions.csv")