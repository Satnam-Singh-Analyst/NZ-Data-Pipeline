"""Clean/validate the synthetic demo dataset.

Missing numeric values are kept missing (missing != 0) and reported; rows
with a missing metric are dropped with a count, never silently zero-filled.
Exits non-zero on failure so automation can detect it.
"""
import os
import sys

import pandas as pd


def clean_data():
    raw_path = "data/raw_public_data.csv"
    if not os.path.exists(raw_path):
        print(f"Error: {raw_path} not found. Run scripts/generate_synthetic_data.py first.")
        sys.exit(1)

    df = pd.read_csv(raw_path)
    expected = ["Region", "Year_Quarter", "Metric_Value", "Category"]
    missing_cols = [c for c in expected if c not in df.columns]
    if missing_cols:
        print(f"Error: missing columns {missing_cols}")
        sys.exit(1)

    # Strip text columns while preserving genuine missing values.
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype("string").str.strip()

    df["Metric_Value"] = pd.to_numeric(df["Metric_Value"], errors="coerce")
    n_missing = int(df["Metric_Value"].isna().sum())
    if n_missing:
        print(f"Dropping {n_missing} rows with missing Metric_Value (not zero-filled).")
        df = df.dropna(subset=["Metric_Value"])

    # Grain check: one row per region x quarter x category.
    grain = ["Region", "Year_Quarter", "Category"]
    n_grain_dupes = int(df.duplicated(subset=grain).sum())
    if n_grain_dupes:
        print(f"Error: {n_grain_dupes} duplicate grain rows {grain}.")
        sys.exit(1)
    if (df["Metric_Value"] < 0).any():
        print("Error: negative Metric_Value found.")
        sys.exit(1)

    initial_count = len(df)
    df = df.drop_duplicates()
    print(f"Removed {initial_count - len(df)} exact duplicate rows.")

    os.makedirs("data", exist_ok=True)
    cleaned_path = "data/cleaned_public_data.csv"
    df.to_csv(cleaned_path, index=False)
    print(f"Cleaned dataset saved to {cleaned_path} with {len(df)} rows.")


if __name__ == "__main__":
    clean_data()
