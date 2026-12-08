# 📚 BookNook Books: ETL Pipeline, SQL Analysis & Sales Dashboard

**🔗 [Live dashboard](https://booknook-nouman.streamlit.app/)**

An end-to-end data analytics project for a fictional Pakistani online bookstore. A Python ETL pipeline cleans a messy order export and loads it into PostgreSQL, SQL queries answer the owner's business questions, a Jupyter notebook visualizes the results (including an interactive city map), and a Streamlit dashboard lets you explore the data with filters.

> **Note on the data:** all data is **synthetic**. It was generated for this project with `scripts/generate_data.py` (fixed random seed, so it is reproducible). Patterns such as the August back-to-school spike were built into the generator, so the findings below illustrate the analysis and are not real-world discoveries.

![BookNook dashboard](screenshot.png)

## What the project does

| Stage | What happens | Where |
|---|---|---|
| 1. Generate | Creates 1,000 customers, 150 books and a deliberately messy raw order export (April to September 2026, prices in PKR) | `scripts/generate_data.py` |
| 2. ETL | Cleans the raw export and loads 4 PostgreSQL tables in a single transaction | `etl/pipeline.py`, `etl/models.py` |
| 3. SQL | Answers business questions with joins, CTEs and window functions | `sql/queries.sql` |
| 4. Analysis | Charts, an interactive Folium map and written findings | `notebooks/01_analysis.ipynb` |
| 5. Dashboard | Interactive Streamlit app with filters and KPIs | `app.py` |

## ETL results

The raw file (`data/raw_orders.csv`) has one row per order line and these problems:

| Problem | How the pipeline handles it |
|---|---|
| 60 exact duplicate rows | Removed |
| Dates in 3 formats (`2026-05-01`, `01/05/2026`, `01-May-2026`) and some missing | Parsed with a fallback loop; 51 rows with a missing date rejected |
| Emails in upper case or with stray spaces | Trimmed and lower-cased |
| 85 rows with emails not in the customer list | Rejected |
| Status spellings such as `COMPLETED` and `Canceled` | Normalized |
| 71 missing unit prices | Recovered from the product catalogue |
| 38 rows with missing or zero/negative quantity | Rejected |

**Outcome:** 5,076 raw rows → 4,842 clean rows loaded (2,914 orders, 4,842 order items). Every rejected row, with its reason, is saved in `reports/rejected_rows.csv`, and a run summary is in `reports/etl_run_summary.json`. The load runs inside one transaction and verifies row counts before committing.

## Key findings

Revenue below counts **completed orders only**, in PKR.

- **Overview:** 2,914 orders, of which 2,620 were completed: **PKR 6,644,850** revenue and about PKR 2,536 per order. 5.6% of orders were cancelled and 4.2% returned.
- **Growth:** monthly revenue rose from PKR 614,900 in April to PKR 1,832,250 in September, with one dip in June and the sharpest jump in August (+55.9%).
- **Genres:** Non-Fiction (22.0%), Fiction (17.5%) and Sci-Fi (14.0%) earn the most. Children's books sell the most units but rank 4th in revenue because they are the cheapest.
- **Cities:** Karachi, Lahore and Islamabad lead on revenue. Quetta has the highest revenue per customer but only 21 buying customers, so it is a small sample.
- **Loyalty:** 66.6% of buyers are repeat customers and generate 90.7% of revenue. One-time buyers are a third of customers but only 9.3% of revenue.
- **Seasonality:** from July to August, Children's books grew 159% and Non-Fiction 106% (a back-to-school effect that was built into the synthetic data).

## Tech stack

Python · pandas · NumPy · SQLAlchemy · PostgreSQL · SQL (CTEs, window functions) · Matplotlib · Seaborn · Folium · Streamlit · Jupyter · Git/GitHub

## Project structure

```
booknook/
├── app.py                      # Streamlit dashboard
├── config.py                   # settings (database URL from environment)
├── requirements.txt
├── data/
│   ├── raw_orders.csv          # messy raw export (synthetic)
│   ├── customers.csv
│   ├── products.csv
│   └── processed/
│       └── sales_lines.csv     # joined data used by the dashboard
├── etl/
│   ├── models.py               # table definitions
│   └── pipeline.py             # extract, transform, load
├── notebooks/
│   └── 01_analysis.ipynb       # charts, map and findings
├── reports/                    # rejected rows, run summary, customer map
├── scripts/
│   └── generate_data.py        # synthetic data generator
└── sql/
    ├── schema.sql              # PostgreSQL tables
    └── queries.sql             # business questions
```

## How to run

**Dashboard only** (no database needed):

```
pip install -r requirements.txt
streamlit run app.py
```

**Full pipeline** (requires PostgreSQL):

1. Create an empty database: `CREATE DATABASE booknook;`
2. Set the connection (replace the password):
   ```
   $env:DATABASE_URL = "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/booknook"
   ```
3. Generate the data and run the pipeline:
   ```
   python scripts/generate_data.py
   python -m etl.pipeline --reset
   ```
4. Run the queries in `sql/queries.sql`, or open `notebooks/01_analysis.ipynb` and run all cells (it asks for your database password; nothing is stored).

## Author

**Nouman**: [GitHub](https://github.com/nouman1524)
