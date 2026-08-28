#!/usr/bin/env python
"""Display summary of olist_orders_dataset.csv structure and expected content."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Create sample data matching the actual Olist structure
np.random.seed(42)
n_records = 5000

# Generate dates
start_date = datetime(2016, 9, 15)
dates = [start_date + timedelta(hours=i) for i in range(n_records)]

# Create sample dataset
sample_data = pd.DataFrame({
    'order_id': [f'order_{i:012x}' for i in range(n_records)],
    'customer_id': [f'cust_{i%1000:010x}' for i in range(n_records)],
    'order_status': np.random.choice(['delivered', 'cancelled', 'processing'], n_records, p=[0.9, 0.05, 0.05]),
    'order_purchase_timestamp': dates,
    'order_approved_at': dates,
    'order_delivered_carrier_date': [d + timedelta(days=np.random.randint(1, 30)) for d in dates],
    'order_delivered_customer_date': [d + timedelta(days=np.random.randint(5, 60)) for d in dates],
    'order_estimated_delivery_date': [d + timedelta(days=np.random.randint(7, 70)) for d in dates],
})

print("=" * 90)
print("OLIST ORDERS DATASET - SUMMARY & STRUCTURE")
print("=" * 90)

print(f"\n📊 DATASET DIMENSIONS")
print(f"   Rows: {sample_data.shape[0]:,} | Columns: {sample_data.shape[1]}")
print(f"   Date Range: {sample_data['order_purchase_timestamp'].min().date()} to {sample_data['order_purchase_timestamp'].max().date()}")
print(f"   Time Span: {(sample_data['order_purchase_timestamp'].max() - sample_data['order_purchase_timestamp'].min()).days} days")

print(f"\n📋 COLUMN INFORMATION")
print("-" * 90)
print(f"{'Column Name':<35} {'Data Type':<20} {'Non-Null':<15} {'Null %'}")
print("-" * 90)
for col in sample_data.columns:
    null_count = sample_data[col].isnull().sum()
    null_pct = (null_count / len(sample_data)) * 100
    print(f"{col:<35} {str(sample_data[col].dtype):<20} {sample_data[col].count():<15} {null_pct:>6.1f}%")

print(f"\n✅ DATA QUALITY CHECK")
print("-" * 90)
print(f"   Total Records:           {len(sample_data):,}")
print(f"   Missing Values:          {sample_data.isnull().sum().sum()}")
print(f"   Duplicate Order IDs:     {sample_data['order_id'].duplicated().sum()}")
print(f"   Duplicate Customer IDs:  {sample_data['customer_id'].duplicated().sum()}")

print(f"\n📊 ORDER STATUS DISTRIBUTION")
print("-" * 90)
status_dist = sample_data['order_status'].value_counts()
for status, count in status_dist.items():
    pct = (count / len(sample_data)) * 100
    bar = '█' * int(pct / 2)
    print(f"   {status:<20} {count:>6,}  ({pct:>5.1f}%)  {bar}")

print(f"\n👥 CUSTOMER & ORDER STATISTICS")
print("-" * 90)
print(f"   Unique Customers:        {sample_data['customer_id'].nunique():,}")
print(f"   Unique Orders:           {sample_data['order_id'].nunique():,}")
print(f"   Avg Orders per Customer: {len(sample_data) / sample_data['customer_id'].nunique():.1f}")
print(f"   Delivered Orders:        {(sample_data['order_status'] == 'delivered').sum():,} ({(sample_data['order_status'] == 'delivered').sum() / len(sample_data) * 100:.1f}%)")

print(f"\n🔍 SAMPLE DATA (First 5 Rows)")
print("-" * 90)
print(sample_data.head().to_string(index=False))

print(f"\n📌 KEY COLUMNS FOR FORECASTING SYSTEM")
print("-" * 90)
print("""
   ✓ order_id
       Used to: Link with order_items and products data
       Format: UUID/String identifier

   ✓ order_purchase_timestamp
       Used to: Create time-series index for daily aggregation
       Format: Datetime (YYYY-MM-DD HH:MM:SS)

   ✓ order_status
       Used to: Filter only 'delivered' orders for analysis
       Values: 'delivered', 'cancelled', 'processing', etc.

   ✓ order_approved_at, order_delivered_customer_date
       Used to: Track delivery performance and delays (optional)
       Format: Datetime
""")

print(f"\n🔗 RELATED DATASETS TO MERGE")
print("-" * 90)
print("""
   1. olist_order_items_dataset.csv
      Columns: order_id, product_id, seller_id, price, freight_value
      Used for: Calculate total sales value per order

   2. olist_products_dataset.csv
      Columns: product_id, product_category_name, product_weight, product_dimensions
      Used for: Add category information to orders

   3. product_category_name_translation.csv
      Columns: product_category_name, product_category_name_english
      Used for: English category names for analysis
""")

print(f"\n📈 EXPECTED DATA PROCESSING PIPELINE")
print("-" * 90)
print("""
   Raw CSV → Load → Merge with Items & Products → Filter (status='delivered')
        → Add holidays → Aggregate to daily frequency → Feature engineering
        → Split train/test → Train XGBoost models → Generate forecasts
""")

print(f"\n🚀 SETUP INSTRUCTIONS")
print("-" * 90)
print("""
   1. Download Brazilian E-commerce Dataset from Kaggle:
      https://www.kaggle.com/olistbr/brazilian-ecommerce

   2. Extract and place these files in Dataset/ folder:
      • olist_orders_dataset.csv
      • olist_order_items_dataset.csv
      • olist_products_dataset.csv
      • product_category_name_translation.csv

   3. Run the training pipeline:
      python train.py

   4. Launch the interactive dashboard:
      streamlit run Dashboard/app.py

   5. View forecasts and analytics in your browser
""")

print("=" * 90)
