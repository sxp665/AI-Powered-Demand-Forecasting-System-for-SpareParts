# Dataset Requirements

## Overview
This AI-Powered Demand Forecasting System works **exclusively with spare parts data** using the `spare_parts_df` dataframe.

## Required Dataset

### File Name
```
spare_parts_planning_data_Master_Sparing_Data.csv
```

### File Location
```
Dataset/spare_parts_planning_data_Master_Sparing_Data.csv
```

### File Format
CSV (Comma-Separated Values) with the following structure:

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| Location_ID | String | Warehouse location identifier | Warehouse-US-East |
| Customer_Name | String | Customer/client name | Alpha Cloud Corp |
| Parent_Product | String | Product model name | HPE ProLiant DL380 Gen11 |
| Part_Description | String | Spare part description | Power Supply 800W |
| MPN_Part_Number | String | Manufacturer part number | 865414-B21 |
| **Category** | String | Spare parts category | PSU |
| Criticality | String | Importance level (High/Medium/Low) | High |
| Unit_Cost_USD | Float | Cost per unit | 450.00 |
| Installed_Base_Qty | Integer | Number installed in field | 67 |
| Historical_Failure_Rate_Annual | Float | Annual failure rate (0-1) | 0.0197 |
| Supplier_Lead_Time_Days | Integer | Days to receive new parts | 3 |
| Current_Inventory_On_Hand | Integer | Current stock level | 6 |
| Historical_Demand_Past_30D | Integer | Units demanded last 30 days | 2 |
| Reorder_Point_Threshold | Integer | Minimum inventory level | 3 |

## Supported Categories

The system automatically detects and analyzes these spare parts categories:

- **Controller** - Storage/system controllers
- **Storage Drive** - SSDs, HDDs, NVMe
- **Network Card** - Ethernet, fiber cards
- **Fan** - Cooling fans and assemblies
- **PSU** - Power supply units
- **Memory** - RAM modules, DIMMs
- **Controller Component** - Sub-components
- **Battery Unit** - UPS, backup batteries

## Data Size

**Current Dataset (spare_parts_df):**
- **Records**: 189 records
- **Categories**: 8 unique spare parts categories
- **Locations**: Multiple warehouse locations
- **Customers**: Multiple enterprise customers

## Usage

### Dashboard
```bash
streamlit run Dashboard/app.py
```
- Automatically loads `spare_parts_df` from CSV
- Fails gracefully if file not found with clear error message
- Displays real spare parts data only

### Training
```bash
python train.py
```
- Loads `spare_parts_df` exclusively
- Preprocesses using spare parts-specific methods
- Trains forecasting models on real data only

### Example Usage
```bash
python example_usage.py
```
- Demonstrates the full pipeline with `spare_parts_df`
- No demo/synthetic data fallback
- Requires CSV file to exist

## Data Processing Pipeline

```
CSV File (Raw)
    ↓
[load_spare_parts_data()]
    - Adds 'date' column (if missing)
    - Adds 'value' column (if missing)
    - Returns enhanced spare_parts_df
    ↓
spare_parts_df (with date & value)
    ↓
[preprocess_spare_parts()]
    - Standardizes column names
    - Converts date to datetime
    - Adds holiday indicators
    ↓
[Preprocessed Data]
    - prepare_daily_sales_spare_parts()
    - prepare_category_demand_spare_parts()
    ↓
[Time Series Data]
    - sales_df (daily aggregation)
    - category_df (category-wise demand)
    ↓
[Feature Engineering]
    - Lag features
    - Rolling statistics
    - Temporal features
    ↓
[Model Training]
    - Sales Forecasting Model
    - Category Demand Model (optional)
```

## Added Columns in spare_parts_df

The system automatically adds these columns if not present:

### **date** Column
- **Description**: Transaction or record date
- **Type**: datetime64[ns]
- **Source Priority**:
  1. Existing 'date' column in CSV
  2. Auto-generated: Hourly timestamps starting from 2024-06-01
- **Used For**: Time-series analysis, daily aggregation, seasonality detection

### **value** Column
- **Description**: Demand or quantity value
- **Type**: int64 or float64
- **Source Priority**:
  1. Existing 'value' or 'sales' column
  2. Historical_Demand_Past_30D (if available)
  3. Installed_Base_Qty (if available)
  4. Fallback: 1 (one unit per record)
- **Used For**: Demand forecasting, inventory optimization

## Column Auto-Detection

The system automatically detects common column name variations:

**Date Columns:**
- date, order_date, purchase_date, transaction_date, Date

**Value/Quantity Columns:**
- value, sales, quantity, amount, Value, Sales

**Category Columns:**
- category, part_category, product_category, type, Category

## Validation Checklist

Before running the system, verify:

- ✅ CSV file exists at `Dataset/spare_parts_planning_data_Master_Sparing_Data.csv`
- ✅ File contains at least one record
- ✅ Date column is recognized (auto-detected)
- ✅ Quantity/value column is present
- ✅ Category column exists (optional but recommended)
- ✅ File is readable and not corrupted

## Error Messages

If the dataset is missing or invalid:

```
❌ File not found: Dataset/spare_parts_planning_data_Master_Sparing_Data.csv
```
**Solution**: Place the CSV file in the `Dataset/` folder

```
✗ Error loading spare_parts_df: [error message]
```
**Solution**: Check CSV format, column names, and data types

## Notes

- The system works **ONLY** with `spare_parts_df` - no demo data fallback
- Real data provides accurate forecasting models
- Category forecasting is optional - system adapts if categories are missing
- All timestamps are automatically converted to datetime format
- Missing values are removed during preprocessing

---

**Version**: 2.0.0 (Spare Parts Edition)  
**Last Updated**: August 17, 2026
