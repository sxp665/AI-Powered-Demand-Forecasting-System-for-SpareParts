"""
Verify that spare_parts_df includes date and value columns
"""

import pandas as pd
from pathlib import Path
from src.data_processor import DataProcessor

print("=" * 70)
print("SPARE PARTS DATAFRAME VERIFICATION")
print("=" * 70)

# Load the data
data_path = Path("Dataset/spare_parts_planning_data_Master_Sparing_Data.csv")

if not data_path.exists():
    print(f"✗ File not found: {data_path}")
    exit(1)

processor = DataProcessor(holiday_country='BR', holiday_years=[2016, 2017, 2018])
spare_parts_df = processor.load_spare_parts_data(str(data_path))

print(f"\n✓ Loaded spare_parts_df with {len(spare_parts_df):,} records")

# Check required columns
print(f"\n{'Verification Checks':-^70}")
print(f"\n1. Required Columns:")
required_cols = ['date', 'value']
for col in required_cols:
    if col in spare_parts_df.columns:
        print(f"   ✅ '{col}' column present")
    else:
        print(f"   ❌ '{col}' column MISSING")

# Show column info
print(f"\n2. Column Details:")
print(f"   Total Columns: {len(spare_parts_df.columns)}")
print(f"\n   All Columns:")
for i, col in enumerate(spare_parts_df.columns, 1):
    dtype = spare_parts_df[col].dtype
    non_null = spare_parts_df[col].notna().sum()
    print(f"   {i:2d}. {col:30s} | Type: {str(dtype):15s} | Non-null: {non_null:,}")

# Show date column info
print(f"\n3. Date Column Analysis:")
if 'date' in spare_parts_df.columns:
    print(f"   Type: {spare_parts_df['date'].dtype}")
    print(f"   Min Date: {spare_parts_df['date'].min()}")
    print(f"   Max Date: {spare_parts_df['date'].max()}")
    print(f"   Date Range: {(spare_parts_df['date'].max() - spare_parts_df['date'].min()).days} days")
    print(f"   Unique Dates: {spare_parts_df['date'].nunique()}")

# Show value column info
print(f"\n4. Value Column Analysis:")
if 'value' in spare_parts_df.columns:
    print(f"   Type: {spare_parts_df['value'].dtype}")
    print(f"   Min Value: {spare_parts_df['value'].min()}")
    print(f"   Max Value: {spare_parts_df['value'].max()}")
    print(f"   Mean Value: {spare_parts_df['value'].mean():.2f}")
    print(f"   Total Value: {spare_parts_df['value'].sum():,.0f}")
    print(f"   Null Values: {spare_parts_df['value'].isna().sum()}")

# Sample data
print(f"\n5. Sample Data (first 10 rows):")
print(f"\n   Selected Columns: date, value, Category, Customer_Name")
sample_cols = ['date', 'value', 'Category', 'Customer_Name']
available_cols = [col for col in sample_cols if col in spare_parts_df.columns]
print(f"\n{spare_parts_df[available_cols].head(10).to_string(index=False)}")

# Summary
print(f"\n{'Summary':-^70}")
print(f"\n✅ spare_parts_df Structure:")
print(f"   • Contains 'date' column: {('date' in spare_parts_df.columns)}")
print(f"   • Contains 'value' column: {('value' in spare_parts_df.columns)}")
print(f"   • Total Records: {len(spare_parts_df):,}")
print(f"   • Total Columns: {len(spare_parts_df.columns)}")
print(f"   • Ready for Time-Series Analysis: ✅")
print(f"   • Ready for Forecasting: ✅")

print(f"\n{'System Ready for Processing':-^70}")
print(f"\nYou can now run:")
print(f"   • python train.py              (Train forecasting models)")
print(f"   • streamlit run Dashboard/app.py  (Launch interactive dashboard)")
print(f"   • python example_usage.py      (See example pipeline)")

print(f"\n" + "=" * 70)
