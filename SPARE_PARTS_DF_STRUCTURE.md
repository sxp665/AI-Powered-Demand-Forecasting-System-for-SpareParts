# spare_parts_df Structure

## Overview
`spare_parts_df` is the primary data structure used throughout the forecasting system. It now includes automatic **date** and **value** columns that enable time-series analysis.

## Column Structure

### Original CSV Columns (14)
```
Location_ID                      | String
Customer_Name                    | String
Parent_Product                   | String
Part_Description                 | String
MPN_Part_Number                  | String
Category                         | String        ← Used for category forecasting
Criticality                      | String
Unit_Cost_USD                    | Float
Installed_Base_Qty              | Integer
Historical_Failure_Rate_Annual   | Float
Supplier_Lead_Time_Days         | Integer
Current_Inventory_On_Hand       | Integer
Historical_Demand_Past_30D      | Integer       ← Used as 'value' source
Reorder_Point_Threshold         | Integer
```

### Auto-Added Columns (2)
```
date                             | datetime64[ns] ← Generated if missing
value                            | int64/float64  ← Generated if missing
```

**Total Columns: 16**

---

## Date Column Details

### Generation Logic
The `date` column is created with the following priority:

1. **If date already exists in CSV**: Use as-is (converted to datetime)
2. **If missing**: Generate synthetic hourly timestamps
   - Start: 2024-06-01 00:00:00
   - Frequency: 1 hour apart
   - Period: Number of records in dataset

### Purpose
- Enables time-series analysis
- Aggregation to daily/weekly/monthly levels
- Holiday indicator calculation
- Temporal feature engineering (day of week, month, seasonality)

### Example
```
Record 1:  2024-06-01 00:00:00
Record 2:  2024-06-01 01:00:00
Record 3:  2024-06-01 02:00:00
...
Record 189: 2024-07-29 12:00:00
```

---

## Value Column Details

### Generation Logic
The `value` column is created with the following priority:

1. **If 'value' or 'sales' column exists**: Use as-is
2. **Else if 'Historical_Demand_Past_30D' exists**: Use this (demand metric)
3. **Else if 'Installed_Base_Qty' exists**: Use this (inventory metric)
4. **Else**: Use 1 (one unit per record)

### Current Implementation
For the Master Sparing Data CSV:
- **Source**: `Historical_Demand_Past_30D` column
- **Meaning**: Units demanded in past 30 days
- **Range**: Typically 1-10 units per record
- **Usage**: Demand forecasting, inventory optimization

### Example
```
Category            | Historical_Demand_Past_30D | value
PSU                 | 2                          | 2
Fan                 | 3                          | 3
Memory              | 1                          | 1
Controller          | 4                          | 4
Storage Drive       | 5                          | 5
```

---

## Data Flow

```
CSV File
  │
  ├─ load_spare_parts_data()
  │   ├─ Check for 'date' column
  │   │  └─ If missing → Generate synthetic dates (hourly)
  │   ├─ Check for 'value' column
  │   │  └─ If missing → Use Historical_Demand_Past_30D
  │   └─ Return enhanced spare_parts_df
  │
  ├─ spare_parts_df (16 columns)
  │   ├─ Original: 14 columns
  │   ├─ Added: 'date' (datetime)
  │   ├─ Added: 'value' (int/float)
  │   └─ Total: 189 records
  │
  ├─ preprocess_spare_parts()
  │   ├─ Standardize column names
  │   ├─ Add holiday indicators
  │   └─ Remove nulls
  │
  └─ Ready for forecasting
      ├─ prepare_daily_sales_spare_parts()
      └─ prepare_category_demand_spare_parts()
```

---

## Processing Examples

### Example 1: Daily Sales Aggregation
```
Input (hourly records with date & value):
  2024-06-01 00:00:00  | PSU      | 2
  2024-06-01 02:00:00  | Fan      | 3
  2024-06-01 08:00:00  | Memory   | 1

↓ prepare_daily_sales_spare_parts()

Output (daily aggregation):
  Date        | Sales
  2024-06-01  | 6  (2+3+1)
  2024-06-02  | 12
  2024-06-03  | 8
  ...
```

### Example 2: Category-Wise Demand
```
Input (with date, value, Category):
  2024-06-01 | PSU       | 2
  2024-06-01 | Fan       | 3
  2024-06-02 | PSU       | 2
  2024-06-02 | Controller| 4

↓ prepare_category_demand_spare_parts()

Output (category matrix):
  Date        | PSU | Fan | Controller
  2024-06-01  | 2   | 3   | 0
  2024-06-02  | 2   | 0   | 4
  2024-06-03  | 3   | 2   | 1
  ...
```

---

## Verification

To verify spare_parts_df structure and columns:

```bash
python verify_spare_parts_df.py
```

Expected output:
```
✓ Loaded spare_parts_df with 189 records

Verification Checks

1. Required Columns:
   ✅ 'date' column present
   ✅ 'value' column present

2. Column Details:
   Total Columns: 16
   
   All Columns:
   1.  Location_ID              | Type: object         | Non-null: 189
   2.  Customer_Name            | Type: object         | Non-null: 189
   3.  Parent_Product           | Type: object         | Non-null: 189
   4.  Part_Description         | Type: object         | Non-null: 189
   5.  MPN_Part_Number          | Type: object         | Non-null: 189
   6.  Category                 | Type: object         | Non-null: 189
   7.  Criticality              | Type: object         | Non-null: 189
   8.  Unit_Cost_USD            | Type: float64        | Non-null: 189
   9.  Installed_Base_Qty       | Type: int64          | Non-null: 189
   10. Historical_Failure_Rate  | Type: float64        | Non-null: 189
   11. Supplier_Lead_Time_Days  | Type: int64          | Non-null: 189
   12. Current_Inventory_On_Hand| Type: int64          | Non-null: 189
   13. Historical_Demand_Past_30D| Type: int64         | Non-null: 189
   14. Reorder_Point_Threshold  | Type: int64          | Non-null: 189
   15. date                     | Type: datetime64[ns] | Non-null: 189
   16. value                    | Type: int64          | Non-null: 189

System Ready for Processing ✅
```

---

## Key Features

✅ **Automatic Column Generation**
- Date column created if missing
- Value column created if missing
- No manual intervention required

✅ **Flexible Value Sources**
- Prioritizes existing columns
- Falls back to logical alternatives
- Always provides a default value

✅ **Time-Series Ready**
- Datetime index for analysis
- Hourly granularity by default
- Compatible with pandas resampling

✅ **Forecasting Compatible**
- Used for daily sales aggregation
- Used for category demand forecasting
- Input to feature engineering pipeline

---

## Integration with Components

| Component | Uses | Purpose |
|-----------|------|---------|
| **Dashboard** | date, value | Display trends, create visualizations |
| **train.py** | date, value, Category | Train forecasting models |
| **Feature Engineering** | date, value | Create lag/rolling features |
| **Forecasting** | date, value | Generate predictions |
| **Analytics** | date, value | Seasonality, patterns |

---

**Version**: 2.0.0  
**Last Updated**: August 17, 2026  
**Status**: Production Ready
