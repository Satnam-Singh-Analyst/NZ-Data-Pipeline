import os
import pandas as pd
import numpy as np

def generate_synthetic_data():
    print("Generating SYNTHETIC demo data (uniform random, seed 42). No API, no real regional revenue.")
    
    # Synthetic records only: every region/category drawn from the same uniform distribution
    regions = ["Auckland", "Wellington", "Canterbury", "Waikato", "Otago", "Hawke's Bay", "Bay of Plenty", "Manawatu-Wanganui", "Northland", "Southland"]
    quarters = ["2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4", "2025-Q1"]  # aligned with committed CSV/dashboard (250 rows)
    categories = ["Infrastructure", "Economic", "Logistics", "Trade", "Regional"]
    
    np.random.seed(42) # Ensures reproducible random metrics
    data_rows = []
    
    for region in regions:
        for quarter in quarters:
            for category in categories:
                data_rows.append({
                    "Region": region,
                    "Year_Quarter": quarter,
                    "Metric_Value": int(np.random.randint(45000, 180000)),
                    "Category": category
                })
    
    df = pd.DataFrame(data_rows)
    
    # Save raw data locally into the data folder
    os.makedirs("data", exist_ok=True)
    raw_path = "data/raw_public_data.csv"
    df.to_csv(raw_path, index=False)
    print(f"Synthetic data saved to {raw_path} with {len(df)} rows.")

if __name__ == "__main__":
    generate_synthetic_data()