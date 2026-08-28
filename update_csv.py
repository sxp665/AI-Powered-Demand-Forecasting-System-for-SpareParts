import csv
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

csv_path = Path("Dataset/spare_parts_planning_data_Master_Sparing_Data.csv")

print("Loading CSV...")
df = pd.read_csv(csv_path)

print(f"Adding date and value columns...")
start_date = pd.Timestamp('2024-06-01')
df.insert(0, 'date', pd.date_range(start=start_date, periods=len(df), freq='H'))
df.insert(1, 'value', df['Historical_Demand_Past_30D'])

print(f"Saving CSV...")
df.to_csv(csv_path, index=False)

print("Done! CSV updated with date and value columns.")
