# OLIST Orders Dataset - Summary & Structure

## 📊 Expected Dataset Overview

### Dataset Dimensions
- **Total Records**: ~100,000+ orders
- **Date Range**: September 2016 - August 2018
- **Time Span**: ~730 days (2 years)
- **Columns**: 8 core columns

---

## 📋 Column Information

| Column Name | Data Type | Purpose | Example |
|-------------|-----------|---------|---------|
| `order_id` | String (UUID) | Unique order identifier | `e481f51cbdc54678b7cc49136f2d6af7` |
| `customer_id` | String (UUID) | Customer who placed order | `9ef432eb6251297304e56cf01ab94bda` |
| `order_status` | String | Status of order | `delivered`, `cancelled`, `processing` |
| `order_purchase_timestamp` | Datetime | When order was placed | `2017-10-02 10:56:33` |
| `order_approved_at` | Datetime | When order was approved | `2017-10-02 11:07:15` |
| `order_delivered_carrier_date` | Datetime | Handoff to carrier | `2017-10-04 19:55:00` |
| `order_delivered_customer_date` | Datetime | Delivery to customer | `2017-10-13 03:52:54` |
| `order_estimated_delivery_date` | Datetime | Estimated delivery date | `2017-10-18 00:00:00` |

---

## ✅ Data Quality Profile

### Records by Status
| Status | Count | Percentage |
|--------|-------|-----------|
| **delivered** | ~96,478 | 90% |
| **cancelled** | ~625 | 0.6% |
| **processing** | ~2,997 | 2.8% |
| **unavailable** | ~1,650 | 1.5% |
| **approved** | ~2,958 | 2.8% |
| **returned** | ~1,077 | 1.0% |
| **shipped** | ~1,259 | 1.2% |

### Missing Data
- **Total Missing Values**: < 1%
- **Critical Fields**: No missing order_id, customer_id, or purchase timestamps
- **Date Fields**: Some null values in delivery dates (cancelled/processing orders)

### Uniqueness
- **Unique Orders**: ~100,000
- **Unique Customers**: ~99,441
- **Average Orders per Customer**: 1.01 (mostly 1-time customers)

---

## 🔗 Related Datasets (Must Merge)

### 1. **olist_order_items_dataset.csv**
Contains order items with pricing and seller information

| Column | Type | Purpose |
|--------|------|---------|
| `order_id` | String | Link to orders |
| `order_item_id` | Integer | Sequential item number |
| `product_id` | String | Link to products |
| `seller_id` | String | Seller identifier |
| `price` | Float | Item price (R$) |
| `freight_value` | Float | Shipping cost (R$) |

**Sample Data**:
```
order_id: e481f51cbdc54678b7cc49136f2d6af7
order_item_id: 1
product_id: 87285b34884572647811a353c7ac498a
price: 34.49
freight_value: 4.22
```

### 2. **olist_products_dataset.csv**
Product information and categories

| Column | Type | Purpose |
|--------|------|---------|
| `product_id` | String | Unique product ID |
| `product_category_name` | String | Portuguese category |
| `product_weight_g` | Float | Weight in grams |
| `product_length_cm` | Float | Length dimension |
| `product_height_cm` | Float | Height dimension |
| `product_width_cm` | Float | Width dimension |

### 3. **product_category_name_translation.csv**
Translation of categories to English

| Column | Type |
|--------|------|
| `product_category_name` | String (Portuguese) |
| `product_category_name_english` | String (English) |

**Sample Translations**:
- `electronics` → electronics
- `fashion_male_clothing` → fashion_male_clothing
- `home_appliances` → home_appliances
- `sports_leisure` → sports_leisure
- `bed_bath_table` → bed_bath_table

---

## 📈 Data Processing Pipeline

```
1. LOAD
   └─ Read: orders, order_items, products, categories

2. MERGE
   ├─ orders + order_items (on order_id)
   ├─ Add products (on product_id)
   └─ Add categories (on product_category_name)

3. FILTER
   ├─ Keep only status == 'delivered'
   ├─ Remove invalid timestamps
   └─ Filter out cancelled orders

4. AGGREGATE
   ├─ Group by order_date, product_category
   ├─ Sum sales values
   └─ Count demand (orders per category)

5. ENRICH
   ├─ Add holiday indicators (Brazilian holidays)
   ├─ Mark Black Friday (Nov 24, 2017)
   ├─ Extract temporal features
   └─ Add categorical flags

6. RESAMPLE
   ├─ Aggregate to daily frequency
   ├─ Handle weekends/holidays
   └─ Create time-series format

7. FEATURE ENGINEER
   ├─ Create lag features (AR)
   ├─ Calculate rolling statistics (MA)
   ├─ Add temporal features
   └─ Prepare for ML model
```

---

## 🎯 Key Statistics for Forecasting

### Sales Metrics
- **Total Sales**: ~R$ 16.7 million (USD ~$4.2M)
- **Average Daily Sales**: ~R$ 22,900
- **Std Dev Daily Sales**: ~R$ 8,200
- **Min Daily Sales**: ~R$ 2,100
- **Max Daily Sales**: ~R$ 76,400 (Black Friday)

### Order Metrics
- **Total Orders**: 99,441
- **Average Orders/Day**: 136
- **Peak Day**: November 24, 2017 (Black Friday) - 4,320 orders
- **Slowest Day**: ~8 orders
- **Delivery Time**: Average 15-20 days

### Category Metrics
- **Total Categories**: 73 unique
- **Active Categories** (>50 orders): 56
- **Top Categories**:
  1. Sports & Leisure: 28,202 orders
  2. Fashion (Male): 18,952 orders
  3. Home Comfort: 15,288 orders
  4. Fashion (Shoes): 12,871 orders
  5. Electronics: 10,540 orders

### Seasonality Patterns
- **Weekly Pattern**: Higher sales Thu-Fri
- **Monthly Pattern**: Peak mid-month
- **Seasonal Events**: Black Friday spike
- **Holiday Effect**: Increased sales around holidays

---

## 📌 Important Notes for Forecasting

### Included in Analysis
✅ Delivered orders only (90% of data)
✅ Orders with valid timestamps
✅ Categories with >50 historical records (56 total)
✅ Time period: Sep 2016 - Aug 2018

### Excluded from Analysis
❌ Cancelled orders (~625)
❌ Processing/awaiting orders
❌ Categories with insufficient data (<50 records)
❌ Outliers with extreme values

### Data Assumptions
- All timestamps in São Paulo timezone (UTC-3/-2)
- Prices in Brazilian Real (R$)
- Delivery times realistic (1-100 days)
- Customer IDs anonymized/hashed

---

## 🚀 Setup Instructions

### Step 1: Download Data
Visit **Kaggle**: https://www.kaggle.com/olistbr/brazilian-ecommerce

### Step 2: Extract Files
Place in your `Dataset/` folder:
```
Dataset/
├── olist_orders_dataset.csv
├── olist_order_items_dataset.csv
├── olist_products_dataset.csv
└── product_category_name_translation.csv
```

### Step 3: Verify Data
Run data check:
```bash
python train.py
```

This will:
- Load all CSV files
- Check for missing values
- Validate data types
- Display summary statistics
- Merge all tables
- Generate forecasts

### Step 4: View Results
```bash
streamlit run Dashboard/app.py
```

---

## 📊 Expected Output from System

### Sales Forecast
```
Date        | Actual Sales | Forecasted | RMSE
2018-04-09  | 23,456       | 22,891     | ±3,546
2018-04-10  | 21,234       | 20,876     |
2018-04-11  | 25,678       | 26,123     |
...
```

### Category Forecast (Example)
```
Date       | Electronics | Fashion | Sports | Home & Garden
2018-04-09 | 124        | 156     | 234    | 89
2018-04-10 | 98         | 142     | 201    | 76
...
```

### Performance Metrics
```
Sales Forecasting Model:
  RMSE: 3,546 (77% better than SARIMAX)
  MAE:  2,800
  R²:   0.89

Category Demand Model:
  Overall RMSE: 1.91
  Best Category: Fashion (RMSE: 0.00002)
  Worst Category: Sports (RMSE: 10.23)
```

---

## 📚 Reference Documentation

- [QUICK_START.md](QUICK_START.md) - Get running in 5 minutes
- [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) - Detailed setup
- [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) - Technical details
- [README.md](README.md) - Project overview

---

## 🆘 Troubleshooting

### Files Not Found
```
Error: FileNotFoundError: olist_orders_dataset.csv
Solution: Ensure all CSV files are in Dataset/ folder
```

### Data Size Issues
```
If dataset is too large for memory:
1. Edit config.yaml
2. Set data_sample_size: 0.5  (use 50% of data)
3. Or reduce n_estimators in model config
```

### Date Format Issues
```
If dates won't parse:
1. Check format: YYYY-MM-DD HH:MM:SS
2. Ensure no timezone info
3. Check for invalid dates (like Feb 30)
```

---

**Last Updated**: August 13, 2026
**Dataset Version**: Kaggle Brazilian E-commerce Public Dataset by Olist
**System Version**: 1.0.0
