# NZ Regional Metrics ETL & Power BI Pipeline (synthetic demo data)

An end-to-end BI pipeline demonstration: Python generates a **synthetic**
dataset, cleans it, loads it into a PostgreSQL star schema, and Power BI
visualises it with DAX measures.

> **How this was built:** with AI assistance (Gemini), then audited line by line against the code and data. Claims below describe what the current code actually does, including its limitations.

## Data provenance - read this first

**The data is synthetic.** `scripts/generate_synthetic_data.py` generates
uniform random integers (NumPy, seed 42, values 45,000-179,999) for every
region x quarter x category combination. There is no API call, no Stats NZ
source, and no real regional revenue. Category labels (Infrastructure,
Economic, Logistics, Trade, Regional) are undefined demo labels, and every
region is drawn from the same distribution, so regional rankings are random
noise (Otago ranking first is a random draw, not an economic finding).
No economic conclusion should be drawn from this dashboard. The project
demonstrates ETL, dimensional modelling and DAX; replacing the generator with
a real source (for example a defined Stats NZ regional series) is the next step.

Committed dataset: 250 rows = 10 regions x 5 quarters (2024-Q1 to 2025-Q1) x
5 categories, one row per region-quarter-category. `data/raw_public_data.csv`
and `data/cleaned_public_data.csv` are byte-identical because the generated
data has no missing values, duplicates or stray whitespace for the cleaner to
change (the filenames are historical; the data is not public data).

## Verified arithmetic on the committed synthetic data

- Total of all metric values: **29,405,202** (dashboard card "$29.41M" - these
  are synthetic units, not dollars of revenue).
- Mean per region-quarter-category cell: **117,620.81** (card "$117.62K").
- Quarterly totals: 2024-Q1 6,367,154; Q2 5,800,863; Q3 5,354,702;
  Q4 6,021,325; 2025-Q1 5,861,158.
- True quarter-on-quarter change: Q2 **-8.89%**, Q3 **-7.69%**, Q4 **+12.45%**,
  2025-Q1 **-2.66%**. The dashboard card previously showed **24.89%**, which is
  not QoQ growth: it is the latest quarter divided by the cumulative total of
  the previous four quarters, caused by evaluating an OFFSET-based measure in
  a card with no quarter context. See `docs/corrected-measures.dax`.

![Dashboard Preview](images/Dashboard_Preview.png)

The screenshot/PBIX still show the old card value and "revenue" wording: the
PBIX binary cannot be edited outside Power BI Desktop. Paste in the corrected
measures from `docs/corrected-measures.dax`, rename "Total Revenue" to
"Total Synthetic Metric Value" (and "Avg Revenue" likewise), retitle the page
to disclose synthetic data, and change the donut from Avg Revenue by region
(averages are not parts of a whole) to Total/Share by region.

## Architecture

```text
scripts/generate_synthetic_data.py  (seeded synthetic generator, 5 quarters)
  -> data/raw_public_data.csv
scripts/data_cleaner.py             (strip, validate, dedupe; missing stays missing)
  -> data/cleaned_public_data.csv
sql/schema.sql                      (apply manually - loader assumes it exists)
scripts/db_loader.py                (SQLAlchemy + psycopg2, one transaction)
  -> PostgreSQL star schema
NZ-Data-Pipeline.pbix               (Power BI report; see corrected measures)
```

Star schema: `fact_regional_metrics` (grain: region x quarter x category)
with `dim_region` (10 regions) and `dim_category` (5 categories). Known
limitations: no date dimension (quarter is text `YYYY-Qn`, which sorts
correctly only because of that format), dimension tables have no attributes,
and `dim_category` is modelled but not used in any visual. Any modern
PostgreSQL works; nothing requires PostgreSQL 18 specifically.

## DAX measures

Total, average-per-cell, regional share (`REMOVEFILTERS(dim_region)`),
running total (`WINDOW(1, ABS, 0, REL, ...)` over quarters) and the corrected
latest-quarter QoQ measure are in `docs/corrected-measures.dax`, with notes
on filter context. Exact DAX inside the PBIX is not plain-text in this repo,
so that file is the paste-in source of truth.

## How to run locally

Run from the repository root (scripts use relative `data/...` paths).

```bash
git clone https://github.com/Satnam-Singh-Analyst/NZ-Data-Pipeline.git
cd NZ-Data-Pipeline
pip install -r requirements.txt

# 1. Generate + clean the synthetic data (reproduces the committed CSVs)
python scripts/generate_synthetic_data.py
python scripts/data_cleaner.py

# 2. Create the database and schema
createdb nz_pipeline_db
psql -d nz_pipeline_db -f sql/schema.sql

# 3. Load (credentials via environment variables)
export DB_HOST=localhost DB_PORT=5432 DB_NAME=nz_pipeline_db
export DB_USER=<your-postgres-user> DB_PASSWORD=<your-postgres-password>
python scripts/db_loader.py

# 4. Open NZ-Data-Pipeline.pbix in Power BI Desktop, refresh, and apply
#    docs/corrected-measures.dax before quoting any number.
```

## Repository structure

```text
scripts/generate_synthetic_data.py
scripts/data_cleaner.py
scripts/db_loader.py
sql/schema.sql
data/raw_public_data.csv
data/cleaned_public_data.csv
docs/corrected-measures.dax
images/Dashboard_Preview.png
NZ-Data-Pipeline.pbix
requirements.txt
.gitignore
README.md
```
