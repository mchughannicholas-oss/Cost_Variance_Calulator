# Financial Cost Variance Calculator

A Python and Streamlit application backed by SQLite for tracking budget standards, comparing actual costs against budgeted totals, and classifying cost variances as **FAVORABLE**, **UNFAVORABLE**, or **ON BUDGET**.

## Features

- **SQLite Persistence:** Stores budget standards and actual costs in `variance.db` with foreign keys enabled and idempotent upserts (`INSERT ... ON CONFLICT`).
- **Repository Layer:** Isolates SQL queries in `repository.py` away from UI rendering in `main.py`.
- **Period-Based Reporting:** Filter and review variance tables by accounting period (e.g., `2026-12`).
- **Variance Classification:** Evaluates $\text{Variance} = \text{Actual Cost} - \text{Budgeted Cost}$ via `core_analytics.py`.
---
Live link https://costvariancecalulator-iw6go5mk3isbtn97eg84rw.streamlit.app/
---
## Project Structure

```text
├── main.py            # Streamlit UI and report view
├── repository.py      # SQLite queries and upsert helpers
├── core_analytics.py  # Variance calculation and classification logic
├── schema.sql         # Database table definitions and constraints
├── seed.sql           # Sample period/standard/actual records
├── requirements.txt   # Python dependencies
├── .gitignore         # Ignores .venv/, __pycache__/, and *.db files
└── README.md          # Project documentation
```

## Setup & Run

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Initialize `variance.db` from `schema.sql` and `seed.sql` (since `*.db` is excluded from Git):
   ```bash
   sqlite3 variance.db < schema.sql
   sqlite3 variance.db < seed.sql
   ```
3. Start the app:
   ```bash
   streamlit run main.py
   ```
