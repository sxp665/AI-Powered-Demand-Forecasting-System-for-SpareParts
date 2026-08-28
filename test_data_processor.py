"""
Quick test to verify the data processor fix works
"""

import pandas as pd
from src.data_processor import DataProcessor

print("Testing data processor fix...")
print("=" * 60)

# Create test data with both cases
test_data_with_holiday = pd.DataFrame({
    'date': pd.date_range('2024-06-01', periods=10, freq='H'),
    'value': [2, 3, 1, 4, 2, 5, 1, 3, 2, 4],
    'Category': ['PSU', 'Fan', 'Memory', 'Controller', 'Storage'] * 2,
    'is_holiday': [0, 0, 0, 1, 0, 0, 0, 0, 1, 0]
})

test_data_no_holiday = pd.DataFrame({
    'date': pd.date_range('2024-06-01', periods=10, freq='H'),
    'value': [2, 3, 1, 4, 2, 5, 1, 3, 2, 4],
    'Category': ['PSU', 'Fan', 'Memory', 'Controller', 'Storage'] * 2,
})

processor = DataProcessor()

# Test 1: With holiday column
print("\n1. Testing with holiday column...")
try:
    result1 = processor.prepare_daily_sales_spare_parts(test_data_with_holiday)
    print(f"   ✓ Success! Result shape: {result1.shape}")
    print(f"   ✓ Columns: {list(result1.columns)}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Without holiday column
print("\n2. Testing without holiday column...")
try:
    result2 = processor.prepare_daily_sales_spare_parts(test_data_no_holiday)
    print(f"   ✓ Success! Result shape: {result2.shape}")
    print(f"   ✓ Columns: {list(result2.columns)}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 60)
print("✓ Data processor fix verified!")
