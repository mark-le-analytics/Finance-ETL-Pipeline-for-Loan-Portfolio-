# Loan Portfolio Analytics Pipeline

A Python-based ETL pipeline that automates financial reporting for a lending portfolio.
Built to demonstrate practical data analytics skills relevant to a finance team environment.

---

## Project Overview

This project simulates the kind of work a junior data analyst would do inside a fintech
lending company — ingesting raw loan and transaction data, cleaning it, calculating key
financial metrics, and producing a formatted Excel report ready for the finance team.

---

## Project Structure

```
bizcap_project/
    generate_data.py      Generates realistic fake loans and transactions with intentional data quality issues
    etl.py                Cleans, transforms, validates and exports the data
    format_report.py      Applies professional formatting to the Excel output
    loan_report.xlsx      Final output report (generated, not committed to repo)
    validation_report.txt Data quality log produced each run (generated, not committed to repo)
    requirements.txt      Python dependencies
    README.md             This file
```

---

## What the Pipeline Does

### Step 1 - Extract
Loads `loans.csv` and `transactions.csv` into pandas DataFrames.

### Step 2 - Clean
- Standardises mixed date formats (e.g. `2024-01-15`, `15/01/2024`, `15-01-2024`)
- Removes duplicate transactions (~10% injected)
- Fills missing borrower names
- Removes loans with zero or negative amounts
- Coerces corrupted date strings to null

### Step 3 - Transform
- Aggregates transactions to get total repaid per loan
- Joins loans and repayments on `loan_id`
- Calculates key financial metrics:

| Metric | Description |
|---|---|
| Outstanding Balance | Loan amount minus total repaid |
| Repayment Rate % | Percentage of loan repaid to date |
| Days Overdue | Days past due date with balance remaining |
| In Arrears Flag | True if overdue and balance > 0 |
| Overpaid Flag | True if repaid exceeds loan amount |

### Step 4 - Validate
Runs reconciliation checks and logs results to `validation_report.txt`:
- Invalid or unparseable dates
- Missing interest rates
- Loans with no repayments
- Unrealistic repayment rates (>150%)
- Overpaid loans
- Portfolio-level totals (lent vs repaid vs outstanding)

### Step 5 - Export
Produces `loan_report.xlsx` with three sheets:
- **Loan Summary** — one row per loan with all calculated metrics
- **Portfolio Overview** — headline numbers across the full portfolio
- **Validation Issues** — rows flagged during the validation step

### Step 6 - Format
`format_report.py` applies Excel formatting:
- Dark navy header row with white bold text
- Red highlighted rows for loans in arrears
- Currency formatting on dollar columns
- Percentage formatting on rate columns
- Auto-fitted column widths
- Frozen header row

---

## Sample Output

### Validation Report
```
Invalid loan dates: 112
Invalid transaction dates: 800
Duplicate transactions removed: 1454
Missing borrower names filled: 300
Invalid loan amounts removed: 65
Loans overpaid: 132
Missing interest rates: 89
Loans with no repayments: 534
Total lent: $243,022,655.61
Total repaid: $109,510,447.01
Total outstanding: $133,965,109.90
```

---

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate fake data
```bash
python generate_data.py
```

### 3. Run the ETL pipeline
```bash
python etl.py
```

### 4. Apply Excel formatting
```bash
python format_report.py
```

---

## Requirements

- Python 3.10+
- pandas
- numpy
- faker
- openpyxl

---

## Skills Demonstrated

- Python data manipulation with pandas
- ETL pipeline design and structure
- Data cleaning and validation logic
- Financial metrics calculation
- Automated Excel reporting with openpyxl
- Data quality logging and reconciliation
