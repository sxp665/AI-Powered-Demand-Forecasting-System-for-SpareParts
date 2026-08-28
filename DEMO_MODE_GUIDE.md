# Demo Mode Guide

## Overview
The system is now configured to use **synthetic demo data** by default. No CSV file is required to run the system.

## Demo Data Features

### Data Generation
- **189 synthetic spare parts records**
- **Hourly timestamps** (starting 2024-06-01)
- **Realistic categories**: PSU, Fan, Memory, Controller, Storage Drive, Network Card, etc.
- **Random demand values** (1-10 units)
- **Multiple warehouse locations**: US-East, US-West, EU-Central, APAC-SG
- **Multiple customers**: Alpha Cloud Corp, Beta Banking Group, Gamma Telco, Delta Retailers

### Generated Columns
```
date                     | datetime (hourly increments)
value                    | int (demand quantity 1-10)
Location_ID              | string (warehouse location)
Customer_Name            | string (enterprise customer)
Parent_Product           | string (equipment model)
Part_Description         | string (part name)
Category                 | string (spare parts type)
Unit_Cost_USD            | float (cost per unit)
Installed_Base_Qty       | int (installed units)
Historical_Failure_Rate  | float (annual failure rate)
Current_Inventory_On_Hand| int (current stock)
```

## Running with Demo Data

### Dashboard
```bash
streamlit run Dashboard/app.py
```
✅ No CSV required - generates demo data automatically  
✅ Shows 189 synthetic spare parts records  
✅ Interactive charts and visualizations  
✅ All three tabs work: Overview, Forecast, Analytics

### Training
```bash
python train.py
```
✅ Tries to load CSV if it exists  
✅ Falls back to demo data automatically  
✅ Generates forecasting models  
✅ Saves models to `models/` directory

### Example Usage
```bash
python example_usage.py
```
✅ Complete pipeline with demo data  
✅ Shows all 7 steps of the forecasting process  
✅ Generates forecasts and saves results

## Data Sources Priority

### 1. Dashboard (app.py)
Always uses demo data:
- Loads `generate_demo_spare_parts_data()`
- No CSV dependency
- Generates fresh demo data each session

### 2. Training (train.py)
Flexible loading:
1. Try to load from CSV if file exists
2. Fall back to demo data if CSV missing
3. Fall back to demo data if CSV load fails

### 3. Example Usage (example_usage.py)
Flexible loading:
1. Try to load from CSV if file exists
2. Fall back to demo data if CSV missing
3. Fall back to demo data if CSV load fails

## Demo Data Characteristics

### Time Series
- **Daily aggregation**: Records converted to daily time series
- **Date range**: Variable (generated hourly, aggregated to daily)
- **Frequency**: Daily sales data
- **No gaps**: Continuous time series

### Categories
Auto-detected from generated data:
- **PSU** - Power Supply Units
- **Fan** - Cooling systems
- **Memory** - RAM/DIMMs
- **Controller** - Storage/system controllers
- **Storage Drive** - SSDs, HDDs
- **Network Card** - Ethernet, fiber
- **Controller Component** - Sub-components
- **Battery Unit** - Backup batteries

### Value Distribution
- **Min**: 1 unit
- **Max**: 10 units  
- **Mean**: ~4 units
- **Distribution**: Poisson-like random demand

## Switching Back to Real Data

If you have the real CSV file and want to use it:

1. **Place CSV in correct location**:
   ```
   Dataset/spare_parts_planning_data_Master_Sparing_Data.csv
   ```

2. **System behavior**:
   - Dashboard: Still uses demo (by design)
   - Train.py: Loads real data if available
   - Example: Loads real data if available

3. **To force real data in Dashboard**:
   Edit `Dashboard/app.py`:
   ```python
   # Change from: load_demo_data()
   # To: load_real_data()
   ```

## Advantages of Demo Mode

✅ **No dependencies** - Works out of the box  
✅ **No setup** - No CSV file needed  
✅ **Fast testing** - Generates data instantly  
✅ **Realistic patterns** - Synthetic but believable  
✅ **Reproducible** - Same seed (42) for consistency  
✅ **Development** - Perfect for testing and development  

## Important Notes

### Dashboard Always Uses Demo
The Dashboard (app.py) is hardcoded to use demo data:
- More predictable for interactive visualization
- Works offline without CSV
- Same experience every time

### Train & Example Use Real if Available
Both `train.py` and `example_usage.py`:
- Check for real CSV first
- Automatically fall back to demo if missing
- No errors - smooth transitions

### Dataset Requirements
To use real data (optional):
```
Dataset/spare_parts_planning_data_Master_Sparing_Data.csv
```
- 189+ records required
- Must have `date` and `value` columns
- Categories auto-detected

## Quick Start

```bash
# No setup needed! Just run:

# 1. Launch interactive dashboard
streamlit run Dashboard/app.py

# 2. Train forecasting models
python train.py

# 3. See full example pipeline
python example_usage.py

# 4. Verify demo data structure
python verify_spare_parts_df.py
```

**Everything works immediately with demo data!** 🚀

---

**Version**: 2.0.0 (Demo Mode Edition)  
**Status**: Production Ready  
**Last Updated**: August 17, 2026
