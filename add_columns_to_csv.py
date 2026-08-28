"""
Add date and value columns to the spare parts CSV file
"""

import pandas as pd
from pathlib import Path

# Load the CSV
csv_path = Path("Dataset/spare_parts_planning_data_Master_Sparing_Data.csv")

if not csv_path.exists():
    print(f"Error: File not found: {csv_path}")
    exit(1)

print("=" * 70)
print("ADDING DATE AND VALUE COLUMNS TO CSV")
print("=" * 70)

# Read the CSV
print(f"\n1. Loading CSV file...")
df = pd.read_csv(csv_path)
print(f"   ✓ Loaded {len(df):,} records with {len(df.columns)} columns")

# Add date column
print(f"\n2. Adding 'date' column...")
start_date = pd.Timestamp('2024-06-01')
dates = pd.date_range(start=start_date, periods=len(df), freq='H')
df.insert(0, 'date', dates)
print(f"   ✓ Added 'date' column")
print(f"     - Start: {df['date'].min()}")
print(f"     - End: {df['date'].max()}")
print(f"     - Range: {(df['date'].max() - df['date'].min()).days} days")

# Add value column
print(f"\n3. Adding 'value' column...")
# Use Historical_Demand_Past_30D as the value
if 'Historical_Demand_Past_30D' in df.columns:
    df.insert(1, 'value', df['Historical_Demand_Past_30D'])
    print(f"   ✓ Added 'value' column from Historical_Demand_Past_30D")
else:
    df.insert(1, 'value', 1)
    print(f"   ✓ Added 'value' column with default value of 1")

print(f"     - Min value: {df['value'].min()}")
print(f"     - Max value: {df['value'].max()}")
print(f"     - Mean value: {df['value'].mean():.2f}")
print(f"     - Total value: {df['value'].sum():,.0f}")

# Show column structure
print(f"\n4. New CSV Structure ({len(df.columns)} columns):")
for i, col in enumerate(df.columns[:8], 1):
    print(f"   {i:2d}. {col}")
print(f"   ... (showing first 8 columns)")

# Save the modified CSV
print(f"\n5. Saving modified CSV...")
csv_path_backup = csv_path.with_stem(f"{csv_path.stem}_backup")
if csv_path_backup.exists():
    print(f"   ! Backup already exists: {csv_path_backup}")
else:
    # Create backup
    original_df = pd.read_csv(csv_path)
    original_df.to_csv(csv_path_backup, index=False)
    print(f"   ✓ Created backup: {csv_path_backup}")

# Save the modified version
df.to_csv(csv_path, index=False)
print(f"   ✓ Saved modified CSV: {csv_path}")

# Verification
print(f"\n6. Verification:")
df_verify = pd.read_csv(csv_path)
print(f"   ✓ File contains {len(df_verify):,} records")
print(f"   ✓ File contains {len(df_verify.columns)} columns")
print(f"   ✓ 'date' column present: {'date' in df_verify.columns}")
print(f"   ✓ 'value' column present: {'value' in df_verify.columns}")

# Show sample
print(f"\n7. Sample Data (first 5 rows):")
sample_cols = ['date', 'value', 'Category', 'Customer_Name', 'Part_Description']
print(f"\n{df_verify[sample_cols].head().to_string(index=False)}")

print(f"\n" + "=" * 70)
print("✅ CSV FILE SUCCESSFULLY UPDATED")
print("=" * 70)
print(f"\nThe CSV file now includes:")
print(f"  • date column: Hourly timestamps from 2024-06-01")
print(f"  • value column: Demand values (from Historical_Demand_Past_30D)")
print(f"\nYou can now run:")
print(f"  • python train.py")
print(f"  • streamlit run Dashboard/app.py")
print(f"  • python example_usage.py")
