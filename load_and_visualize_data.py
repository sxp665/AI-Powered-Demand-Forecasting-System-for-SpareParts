"""
Load spare parts data from CSV and create visualizations
"""

import pandas as pd
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data_processor import DataProcessor

def main():
    print("=" * 60)
    print("Loading Real Spare Parts Data")
    print("=" * 60)

    # Initialize processor
    processor = DataProcessor(holiday_country='BR', holiday_years=[2016, 2017, 2018])

    # Load data
    data_path = Path("Dataset/spare_parts_planning_data_Master_Sparing_Data.csv")

    if not data_path.exists():
        print(f"✗ File not found: {data_path}")
        return

    print(f"\n1. Loading {data_path.name}...")
    spare_parts_df = processor.load_spare_parts_data(str(data_path))
    print(f"✓ Loaded {len(spare_parts_df):,} records")

    # Show basic info
    print(f"\nDataset Shape: {spare_parts_df.shape}")
    print(f"\nColumns: {list(spare_parts_df.columns)}")
    print(f"\nFirst few rows:")
    print(spare_parts_df.head(10))

    # Preprocess
    print("\n2. Preprocessing data...")
    data_df = processor.preprocess_spare_parts(spare_parts_df)
    print(f"✓ Preprocessed data shape: {data_df.shape}")

    # Prepare sales data
    print("\n3. Preparing sales data...")
    sales_df = processor.prepare_daily_sales_spare_parts(data_df)
    print(f"✓ Daily sales data shape: {sales_df.shape}")
    print(f"✓ Date range: {sales_df.index.min()} to {sales_df.index.max()}")
    print(f"✓ Total units: {sales_df['sales'].sum():,.0f}")

    # Prepare category data
    print("\n4. Preparing category demand data...")
    category_df = processor.prepare_category_demand_spare_parts(data_df)

    if category_df is not None and not category_df.empty:
        print(f"✓ Category data shape: {category_df.shape}")
        print(f"\nCategories found:")
        category_totals = category_df.sum().sort_values(ascending=False)
        for category, total in category_totals.head(10).items():
            print(f"  • {category}: {total:,.0f} units")

        print("\n" + "=" * 60)
        print("SUMMARY STATISTICS")
        print("=" * 60)
        print(f"\nTotal Categories: {len(category_totals)}")
        print(f"Total Units (all categories): {category_totals.sum():,.0f}")
        print(f"\nTop 5 Categories:")
        for i, (category, total) in enumerate(category_totals.head(5).items(), 1):
            pct = (total / category_totals.sum()) * 100
            print(f"  {i}. {category:30s}: {total:8,.0f} units ({pct:5.1f}%)")

    else:
        print("✗ No category data available")
        print("System will use total sales forecasting only")

    print("\n" + "=" * 60)
    print("✓ Data loaded and analyzed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()
