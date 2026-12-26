"""Load the cleaned synthetic dataset into the PostgreSQL star schema.

Prerequisites: database exists and sql/schema.sql has been applied.
Credentials come from DB_USER / DB_PASSWORD / DB_HOST / DB_PORT / DB_NAME.
Full-refresh load in a single transaction: dimensions are inserted
idempotently (ON CONFLICT DO NOTHING), facts are truncated and reloaded.
Exits non-zero on failure.
"""
import os
import sys

import pandas as pd
from sqlalchemy import URL, create_engine, text


def load_data_to_postgres():
    cleaned_path = "data/cleaned_public_data.csv"
    if not os.path.exists(cleaned_path):
        print(f"Error: {cleaned_path} not found. Run the generator and cleaner first.")
        sys.exit(1)

    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    if not db_user or not db_password:
        print("Error: set DB_USER and DB_PASSWORD environment variables.")
        sys.exit(1)
    url = URL.create(
        "postgresql+psycopg2",
        username=db_user,
        password=db_password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "nz_pipeline_db"),
    )

    df = pd.read_csv(cleaned_path)
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            for r in df["Region"].unique():
                connection.execute(
                    text("INSERT INTO dim_region (region_name) VALUES (:name) "
                         "ON CONFLICT (region_name) DO NOTHING"), {"name": r})
            for c in df["Category"].unique():
                connection.execute(
                    text("INSERT INTO dim_category (category_name) VALUES (:name) "
                         "ON CONFLICT (category_name) DO NOTHING"), {"name": c})

            region_map = {row[1]: row[0] for row in connection.execute(
                text("SELECT region_id, region_name FROM dim_region")).fetchall()}
            category_map = {row[1]: row[0] for row in connection.execute(
                text("SELECT category_id, category_name FROM dim_category")).fetchall()}

            connection.execute(
                text("TRUNCATE TABLE fact_regional_metrics RESTART IDENTITY CASCADE"))
            fact_records = [
                {"region_id": region_map[row["Region"]],
                 "category_id": category_map[row["Category"]],
                 "year_quarter": row["Year_Quarter"],
                 "metric_value": row["Metric_Value"]}
                for _, row in df.iterrows()
            ]
            connection.execute(
                text("INSERT INTO fact_regional_metrics "
                     "(region_id, category_id, year_quarter, metric_value) "
                     "VALUES (:region_id, :category_id, :year_quarter, :metric_value)"),
                fact_records,
            )
            loaded = connection.execute(
                text("SELECT COUNT(*) FROM fact_regional_metrics")).scalar()
    except Exception as exc:
        print(f"Load failed (is PostgreSQL running, the database created, and "
              f"sql/schema.sql applied?): {exc}")
        sys.exit(1)

    print(f"Loaded {loaded} fact rows (source CSV rows: {len(df)}).")
    if loaded != len(df):
        print("Error: row-count reconciliation mismatch.")
        sys.exit(1)


if __name__ == "__main__":
    load_data_to_postgres()
