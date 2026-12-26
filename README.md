# Banking & Financial Risk Analytics

Synthetic banking dataset and risk-analysis workbook built with Python, Excel and Power BI. All data is generated (Faker, `en_IN` locale, fixed seed 42) — no real customer data is used.

## Dataset

`Python/generate_banking_data.py` generates:

- 500 customers across 10 Indian cities
- 700 loan applications (Personal, Home and Vehicle loans)
- 3,000 repayment records
- 20 branches

The generator deliberately injects data-quality issues (missing values, duplicates, outliers, inconsistent statuses and date formats) so the cleaning and validation steps have something real to catch, and it writes a validation report and issues log alongside the data.

## Project structure

```
├── Python/
│   └── generate_banking_data.py   # Synthetic data generator
├── Excel/
│   ├── Raw/                       # Generated raw workbook
│   └── Processed/                 # Cleaned / final workbooks
└── PowerBI/
    └── banking BI.pbix            # Power BI dashboard
```

## Regenerating the data

```bash
cd Python
pip install pandas numpy faker openpyxl
python generate_banking_data.py
```

The script writes an Excel workbook with `Customer_Details`, `Loan_Applications`, `Repayment_History`, `Branch_Details`, `Validation_Report` and `Data_Quality_Issues` sheets (output path is set by `OUTPUT_FILE` at the top of the script).

## Analysis

- `Excel/Raw/` holds the generated workbook as-is.
- `Excel/Processed/` holds the cleaned workbooks after handling the injected data-quality issues.
- `PowerBI/banking BI.pbix` is the dashboard built on the processed data.
