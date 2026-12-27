# NZ Data Pipeline — ETL to Power BI (Synthetic Data Demo)

An end-to-end ETL demonstration: Python generates and cleans a dataset,
loads it into a PostgreSQL star schema, and Power BI reports on it with
DAX time-intelligence measures.

> **Data is synthetic.** Values are generated in Python with a fixed random
> seed (42) — they are not real regional revenue or economic statistics, and
> regional rankings are random noise. This project demonstrates pipeline
> mechanics, not economic findings.
>
> Built with AI assistance (Gemini), then audited and corrected. The fixed
> dashboard is the Power BI Project in `powerbi/NZ Data Pipeline Fixed/`;
> the root `.pbix` and screenshots are pre-fix until regenerated in
> Power BI Desktop.

## Question

Can a small Python → PostgreSQL → Power BI pipeline reliably turn raw
quarterly regional data into a dashboard whose time-intelligence measures
(QoQ change, category share) are actually correct?

## Answer

Yes — with the measures fixed. On the synthetic demo data (250 cells,
seed 42): total metric value **29,405,202**, mean per cell **117,620.81**,
and quarter-on-quarter movement of −8.89%, −7.69%, +12.45%, then
**−2.66%** in the latest quarter. The largest category, Regional, is
6,188,847 (**21.0%** of the total). The audit found the original QoQ card
reported +24.89% because it divided the latest quarter by all previous
quarters combined; the corrected measure compares consecutive quarters.

**So what:** the value is the verified mechanics — reproducible generation,
validation that fails loudly, a constrained star schema, and DAX that
survives filter context. The numbers themselves are synthetic and support
no conclusion about any real region.
## Pipeline

1. `generate_synthetic_data.py` — creates 250 rows: 10 NZ regions ×
   5 categories × 5 quarters, seed 42 for reproducibility.
2. Cleaning script — type coercion and validation; missing values stay
   missing (never filled with 0); grain uniqueness checked; failures exit
   non-zero.
3. PostgreSQL load — star schema (`fact` + region/category/date dimensions),
   NOT NULL and unique-grain constraints, credentials from environment
   variables, row-count reconciliation after load.
4. Power BI — DAX measures including quarter-on-quarter change with
   `OFFSET`/`WINDOW` and a calculation group.

## Corrected figures

- Total synthetic metric value: **29,405,202**; mean per cell **117,620.81**
- Quarter-on-quarter: −8.89%, −7.69%, **+12.45%**, **−2.66%** (latest).
  An earlier version reported +24.89% — that measure divided the latest
  quarter by all previous quarters combined in card context. Fixed.

## How to run the dashboard

1. Open `powerbi/NZ Data Pipeline Fixed/NZ Data Pipeline Fixed.pbip`
   in Power BI Desktop.
2. **Transform data → Manage parameters → CsvPath**: set the full path to
   the included CSV, **without quote marks**.
3. **Home → Refresh** and check the figures above (QoQ card: −2.7%).
4. **File → Save as → Power BI file (.pbix)**.




## Limitations

- Synthetic data: no real-world conclusion can be drawn from the values.
- 250 rows is a demonstration scale, not a production volume test.
- The PostgreSQL load path and the CSV path in the PBIP are two routes to
  the same demo data; the PBIP uses CSV so it refreshes anywhere.
