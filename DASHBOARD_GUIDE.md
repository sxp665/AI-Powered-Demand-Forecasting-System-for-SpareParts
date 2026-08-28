# Streamlit Dashboard Guide

## 🚀 Quick Start

### Launch the Dashboard
```bash
streamlit run Dashboard/app.py
```

The dashboard will open at `http://localhost:8501`

---

## 📊 Data Source Options

### Option 1: Real Data (Recommended)
The dashboard automatically detects and loads real data if CSV files are present:

```
Dataset/
├── olist_orders_dataset.csv
├── olist_order_items_dataset.csv
├── olist_products_dataset.csv
└── product_category_name_translation.csv
```

**Status**: ✅ Real Data displayed in sidebar

### Option 2: Demo Data (Default)
If CSV files are not found, the dashboard automatically generates synthetic demo data.

**Status**: 📌 Demo Data shown in sidebar

---

## 🎛️ Dashboard Features

### 1. **Sidebar Controls**

```
⚙️ Configuration
├── Data Source Indicator (Real/Demo)
├── Select Mode (Overview/Forecast/Analytics)
├── Forecast Period Slider (1-30 days)
├── Confidence Level Slider (50-99%)
└── Real Data Stats (when available)
```

**Real Data Stats** (appears when actual data is loaded):
- Total Orders: Count of delivered orders
- Date Range: First to last order date
- Average Daily Sales: Mean sales per day

### 2. **📊 Overview Mode**

**Top Metrics**
- Total Sales: Sum of all daily sales
- Average Daily Sales: Mean sales per day
- Peak Sales Day: Maximum daily sales
- Forecasted Growth: Expected growth rate

**Historical Sales Trend**
- Line chart showing actual daily sales
- Automatically scales based on data currency (R$ for real data, $ for demo)

**Product Category Performance**
- Bar chart showing total orders by category
- Color-coded by order volume (Viridis scale)
- Shows all available categories from data

**Sales Statistics**
- Mean, Standard Deviation, Min, Max
- Table format for easy comparison

**Category Insights**
- List of categories with total orders and average
- Sortable and comparable metrics

### 3. **🔮 Forecast Mode**

**Sales Forecast**
- 30-day historical trend (solid line)
- Configurable future forecast (dashed line)
- Interactive Plotly chart with hover details

**Forecast Summary**
- Forecast Start Date
- Forecast End Date
- Average Forecasted Sales
- Growth vs Historical (%)

**Category-wise Demand Forecast**
- Separate tabs for each product category (max 10 shown)
- Historical trend vs forecast for each category
- Category metrics:
  - Average Historical Demand
  - Average Forecasted Demand
  - Change Percentage

### 4. **📈 Analytics Mode**

**Seasonality Analysis**
- Bar chart showing average sales by day of week
- Identifies peak and off-peak days

**Sales Distribution**
- Histogram of daily sales
- Shows sales distribution pattern
- Helps identify outliers and trends

**Correlation Heatmap**
- Matrix showing correlations between product categories
- Color-coded (Red = negative, Blue = positive)
- Helps identify related categories

**Data Summary**
- Statistical summary of all numeric columns
- Includes count, mean, std, min, 25%, 50%, 75%, max

---

## 🔄 Data Flow

```
Dashboard App
    ↓
load_data()
    ├─ Check if CSV files exist
    │   ├─ YES → Load real data with DataProcessor
    │   │   ├─ Load orders, items, products
    │   │   ├─ Preprocess & merge
    │   │   ├─ Create daily aggregates
    │   │   └─ Return: display_data, sales_ts, raw_data, using_real_data=True
    │   │
    │   └─ NO → Generate demo data
    │       └─ Return: None, None, None, using_real_data=False
    │
    └─ Render appropriate visualizations
        ├─ Real Data: Uses actual dates, amounts, categories
        └─ Demo Data: Uses synthetic data with sample categories
```

---

## 🎨 Customization

### Change Forecast Days
1. Move "Forecast Period" slider in sidebar
2. Charts update automatically
3. All tabs recalculate with new horizon

### Adjust Confidence Level
1. Move "Confidence Level" slider
2. Used for forecast uncertainty bands (future enhancement)

### Switch Data Source
1. **To use real data**: Place CSV files in `Dataset/` folder and restart
2. **To revert to demo**: Remove CSV files and restart

### Customize Categories
Edit `config.yaml` to control which categories appear:
```yaml
preprocessing:
  min_category_records: 50  # Minimum records to include category
```

---

## 📱 Responsive Design

- **Wide Layout**: Optimized for 1280px+ screens
- **Sidebar Toggle**: Click ☰ to collapse/expand
- **Responsive Columns**: Charts scale to available width
- **Mobile Support**: Touch-friendly interactive charts

---

## 🔧 Technical Details

### Data Processing (Real Data)
1. **Load**: Read CSV files with pandas
2. **Merge**: Join orders, items, and products
3. **Filter**: Keep only 'delivered' orders
4. **Clean**: Remove null values and invalid dates
5. **Aggregate**: Group by date and category
6. **Enrich**: Add holiday indicators
7. **Display**: Create DataFrames for visualization

### Caching Strategy
```python
@st.cache_data
def load_data():
    # Loaded once and cached
    # Refreshes only on file changes
```

This speeds up navigation between tabs and modes.

### Currency Handling
- **Real Data**: Displays "R$" (Brazilian Real)
- **Demo Data**: Displays "$" (USD)
- Automatic based on `using_real_data` flag

---

## 🚨 Troubleshooting

### "Could not load real data" Warning
**Problem**: CSV files not found or invalid format

**Solutions**:
1. Check file names exactly match:
   - `olist_orders_dataset.csv`
   - `olist_order_items_dataset.csv`
   - `olist_products_dataset.csv`
   - `product_category_name_translation.csv`

2. Verify files are in `Dataset/` folder, not subdirectories

3. Check file encoding is UTF-8

4. Clear Streamlit cache: `streamlit cache clear`

### Charts Not Displaying
**Problem**: Missing or invalid data columns

**Solutions**:
1. Ensure data has 'Date' and 'Sales' columns
2. Check dates are in valid datetime format
3. Verify numeric columns contain numbers, not strings

### Slow Performance
**Problem**: Dashboard loads slowly with large datasets

**Solutions**:
1. Reduce data size (adjust filters)
2. Reduce forecast days (faster calculations)
3. Clear Streamlit cache: `streamlit cache clear`
4. Run on dedicated machine (not shared server)

### Memory Issues
**Problem**: "ResourceExhaustedError" or "MemoryError"

**Solutions**:
1. Reduce dataset size
2. Process data offline with `train.py`
3. Use smaller time windows
4. Restart Streamlit app

---

## 📊 Data Requirements

### Real Data Format

**orders_dataset.csv**
```
order_id, customer_id, order_status, order_purchase_timestamp, ...
```

**order_items_dataset.csv**
```
order_id, product_id, price, freight_value, ...
```

**products_dataset.csv**
```
product_id, product_category_name, ...
```

**category_translation.csv**
```
product_category_name, product_category_name_english
```

### Minimum Data Requirements
- At least 30 days of historical data
- Categories with >50 records (for display)
- Valid datetime format (YYYY-MM-DD HH:MM:SS)

---

## 🔗 Integration with Training

The dashboard uses the same **DataProcessor** module as `train.py`:

```
train.py (Training)
    ↓
    Uses: DataProcessor + FeatureEngineer + ModelTrainer
    Produces: Trained models in models/
    
Dashboard/app.py (Visualization)
    ↓
    Uses: DataProcessor (same preprocessing)
    Displays: Real data from Dataset/
```

Both systems read the same data and follow identical preprocessing steps.

---

## 📚 Related Files

- **[README.md](README.md)** - Project overview
- **[QUICK_START.md](QUICK_START.md)** - Setup instructions
- **[IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)** - Detailed guide
- **[SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)** - Technical architecture
- **[DATA_SUMMARY.md](DATA_SUMMARY.md)** - Dataset documentation

---

## 🎯 Next Steps

1. **View Demo**: Run dashboard with default demo data
2. **Add Real Data**: Place CSV files in Dataset/
3. **Restart**: Reload dashboard to load real data
4. **Customize**: Adjust sliders and modes
5. **Train Models**: Run `python train.py` for forecasting
6. **Deploy**: Use Streamlit Cloud for production

---

**Version**: 1.0.0
**Last Updated**: August 13, 2026
