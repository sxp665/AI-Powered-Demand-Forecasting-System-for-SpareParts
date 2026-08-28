# System Architecture

## Overview
This document describes the technical architecture of the AI-Powered Demand Forecasting System.

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Data Input Layer                           │
│  CSV Files → Streaming Data → APIs → Real-time Data Feeds      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              Data Processing Pipeline                           │
│  ┌────────────┬────────────┬────────────┬─────────────────┐    │
│  │   Load     │  Merge     │  Filter    │  Aggregate      │    │
│  │            │            │            │                 │    │
│  │ • Orders   │ • Join     │ • Status   │ • Daily freq    │    │
│  │ • Items    │ • Products │ • Valid    │ • Holidays      │    │
│  │ • Products │ • Customers│ • Quality  │ • Categories    │    │
│  └────────────┴────────────┴────────────┴─────────────────┘    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│           Feature Engineering Module                            │
│  ┌──────────┬──────────┬──────────┬────────────────┐           │
│  │   AR     │    MA    │ Temporal │  Exogenous     │           │
│  │          │          │          │                │           │
│  │ • Lag-1  │ Rolling  │ • Day    │ • Holidays     │           │
│  │ • Lag-2  │ Mean (2) │ • Month  │ • Events       │           │
│  │ • Lag-n  │ • Trend  │ • Quarter│ • Promotions   │           │
│  └──────────┴──────────┴──────────┴────────────────┘           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│              Model Training Layer                               │
│  ┌──────────────────────────────────────────────────┐           │
│  │  XGBoost Regressor                              │           │
│  │  • Objective: Regression                        │           │
│  │  • Estimators: 100                              │           │
│  │  • Max Depth: 5                                 │           │
│  │  • Learning Rate: 0.1                           │           │
│  │  • Random State: 42                             │           │
│  └──────────────────────────────────────────────────┘           │
│              ↓                          ↓                       │
│  ┌──────────────────────┐  ┌───────────────────────┐           │
│  │ Sales Forecast Model │  │ Category Demand Model  │           │
│  │ (Single Output)      │  │ (Multi-Output, 56 cat)│           │
│  └──────────────────────┘  └───────────────────────┘           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│          Model Evaluation & Validation                          │
│  ┌────────────┬───────────┬──────────┬──────────┐              │
│  │   RMSE     │    MAE    │   R²     │   MAPE   │              │
│  │            │           │          │          │              │
│  │ Per-model  │ Per-model │ Per-model│ Per-cat  │              │
│  └────────────┴───────────┴──────────┴──────────┘              │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│           Forecasting & Prediction Engine                       │
│  ┌────────────────────────┐  ┌────────────────────────┐        │
│  │  Sales Forecaster      │  │ Category Forecaster     │        │
│  │  • Multi-step ahead    │  │ • Multi-output         │        │
│  │  • Recursive           │  │ • 56 categories        │        │
│  │  • 7+ day horizon      │  │ • Confidence intervals │        │
│  └────────────────────────┘  └────────────────────────┘        │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│         Output & Visualization Layer                            │
│  ┌─────────────┬──────────┬──────────┬──────────┐              │
│  │ CSV Export  │ Dashboard│ Metrics  │ Logs     │              │
│  │             │          │          │          │              │
│  │ • Forecasts │ Streamlit│ • JSON   │ • CSV    │              │
│  │ • Metrics   │ • Charts │ • YAML   │ • Events │              │
│  │ • Artifacts │ • Tables │ • Binary │ • Errors │              │
│  └─────────────┴──────────┴──────────┴──────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

## 📦 Module Structure

### Core Modules

#### 1. **DataProcessor** (`src/data_processor.py`)
```
Responsibilities:
- Load multiple CSV files
- Merge related datasets
- Filter invalid records
- Add temporal features
- Handle missing data
- Aggregate to daily frequency

Key Methods:
- load_data()           : Load CSV files
- preprocess_orders()   : Filter by status
- merge_data()          : Join tables
- add_holiday_indicator(): Add holiday flags
- prepare_daily_sales() : Aggregate sales
- prepare_category_demand(): Prepare demand
```

**Data Flow:**
```
Raw CSVs → Load → Merge → Filter → Clean → Feature Add → Resample → Time Series
```

#### 2. **FeatureEngineer** (`src/feature_engineering.py`)
```
Responsibilities:
- Create lag features (AR)
- Calculate rolling statistics (MA)
- Add temporal features
- Split train/test data

Key Methods:
- engineer_sales_features()    : Create features for sales
- engineer_category_features() : Create features for categories
- split_sales_data()           : Train/test split (sales)
- split_category_data()        : Train/test split (categories)

Feature Types:
- Autoregressive: Lag-1, Lag-2
- Moving Average: Rolling mean (window=2)
- Temporal: Day of week, Month, Weekend flag
- Exogenous: Holiday indicator
```

**Feature Creation:**
```
Time Series → Lag Features → Rolling Stats → Temporal → Exogenous → Feature Matrix
```

#### 3. **ModelTrainer** (`src/model_trainer.py`)
```
Responsibilities:
- Initialize XGBoost models
- Train on prepared data
- Evaluate on test set
- Calculate metrics
- Save/load models

Key Methods:
- train_sales_model()          : Train sales predictor
- train_category_model()       : Train demand predictor
- evaluate()                   : Calculate metrics
- get_category_rmse()          : Category-wise performance
- save_model()                 : Serialize model
- load_model()                 : Deserialize model

Models:
- Sales Model: Single output (daily sales)
- Category Model: Multi-output (56 categories)
```

**Training Process:**
```
Features → Initialize → Train → Validate → Evaluate → Optimize → Save
```

#### 4. **SalesForecaster** (`src/forecaster.py`)
```
Responsibilities:
- Generate multi-step forecasts
- Update features recursively
- Handle rolling predictions

Key Methods:
- forecast_future_sales(): Generate sales forecast

Forecast Method:
- Recursive: t+1 uses predicted t
- Rolling: Updates features with new predictions
- Iterative: Repeats for each future period
```

**Forecasting Pipeline:**
```
Recent Data → Predict t+1 → Update Features → Predict t+2 → ... → Forecast
```

#### 5. **CategoryForecaster** (`src/forecaster.py`)
```
Responsibilities:
- Forecast all categories simultaneously
- Multi-output predictions
- Maintain feature consistency

Key Methods:
- forecast_future_demand(): Generate demand for all categories
- get_category_forecasts(): Extract per-category predictions

Advantage:
- Single model vs 56 individual models
- Shared feature learning
- Reduced maintenance burden
```

## 🔄 Data Flow Diagram

```
┌─────────────┐
│ Raw Data    │  (CSV files)
│ • Orders    │
│ • Items     │
│ • Products  │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Data Loading        │  (DataProcessor.load_data)
│ • Read CSVs         │
│ • Type conversion   │
│ • Initial cleaning  │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Data Merging        │  (DataProcessor.merge_data)
│ • Join on IDs       │
│ • Select columns    │
│ • Handle duplicates │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Data Filtering      │  (DataProcessor.preprocess_orders)
│ • Status == 'delivered' │
│ • Remove nulls      │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Aggregation         │  (DataProcessor.prepare_*)
│ • Daily frequency   │
│ • Group by category │
│ • Sum values        │
└──────┬──────────────┘
       │
       ├─────────────┬──────────────┐
       │             │              │
       ▼             ▼              ▼
    Sales       Categories    Other Features
    Time Series  Time Series   (holidays, etc)
       │             │              │
       └─────────────┴──────────────┘
             │
             ▼
    ┌──────────────────────┐
    │ Feature Engineering  │ (FeatureEngineer)
    │ • Lag features       │
    │ • Rolling stats      │
    │ • Temporal features  │
    │ • Holiday indicator  │
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────────────┐
    │ Train/Test Split     │ (FeatureEngineer)
    │ • 80% train          │
    │ • 20% test           │
    └──┬─────────────────┬─┘
       │                 │
       ▼                 ▼
    X_train             X_test
    y_train             y_test
       │                 │
       │    ┌────────────┘
       │    │
       ▼    ▼
    ┌──────────────────────┐
    │ Model Training       │ (ModelTrainer)
    │ • XGBoost setup      │
    │ • Fit to train data  │
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────────────┐
    │ Model Evaluation     │ (ModelTrainer)
    │ • Predict on test    │
    │ • Calculate metrics  │
    │ • RMSE, MAE, R²      │
    └──────┬───────────────┘
           │
           ├─────────────────┐
           │                 │
           ▼                 ▼
      Model Saved      Forecasting
      (PKL file)       Generation
           │            (Forecaster)
           │                 │
           │                 ▼
           │          ┌─────────────┐
           │          │ Future      │
           │          │ Predictions │
           │          │ • 7 days    │
           │          │ • Confidence│
           │          └──────┬──────┘
           │                 │
           └────────────┬────┘
                        │
                        ▼
          ┌──────────────────────────┐
          │ Output & Visualization   │
          │ • CSV Export             │
          │ • Streamlit Dashboard    │
          │ • Metrics JSON           │
          └──────────────────────────┘
```

## 🎯 Model Architecture

### XGBoost Configuration
```
XGBRegressor
├── Objective: reg:squarederror
├── N Estimators: 100 boosting rounds
├── Max Depth: 5 levels per tree
├── Learning Rate: 0.1 (10% shrinkage)
├── Subsample: 1.0 (100% of data)
├── Colsample bytree: 1.0 (100% of features)
└── Random State: 42 (reproducibility)
```

### Feature Engineering Pipeline
```
Input: Time Series {y_t, y_{t-1}, ..., y_{t-n}}

Features Created:
1. AR (Autoregressive):
   - lag_1: y_{t-1}
   - lag_2: y_{t-2}
   
2. MA (Moving Average):
   - rolling_mean_2: mean(y_{t-1}, y_{t-2})
   
3. Temporal:
   - day_of_week: [0-6]
   - month: [1-12]
   - is_weekend: [0, 1]
   
4. Exogenous:
   - is_holiday: [0, 1]

Output: Feature Vector X_t ∈ R^n
Target: y_t ∈ R
```

## 📊 Prediction Pipeline

### Sales Forecasting
```
For t = T+1 to T+H (H-step ahead):
    1. Use X_train.tail(1) as X_{t-1}
    2. Predict: ŷ_t = model.predict(X_{t-1})
    3. Update X_t:
       - lag_1 = ŷ_t (new prediction)
       - lag_2 = previous lag_1
       - rolling_mean_2 = mean(lag_1, lag_2)
       - temporal features = from date
    4. Append to recent_data
    5. Repeat for next step
```

### Category Forecasting
```
For t = T+1 to T+H (H-step ahead):
    1. Use X_train.tail(1) as X_{t-1}
    2. Predict all 56 categories: ŷ_t = model.predict(X_{t-1})
    3. Update X_t for each category:
       - cat_lag_1 = ŷ_cat_t
       - cat_lag_2 = previous cat_lag_1
       - cat_rolling_mean = mean(lag_1, lag_2)
    4. Append to recent_data
    5. Repeat for next step
```

## 💾 Model Persistence

### Serialization Format
```
Models saved using joblib:
- sales_forecast_model.pkl
- category_demand_model.pkl

Can be loaded with:
from joblib import load
model = load('path/to/model.pkl')
prediction = model.predict(X_new)
```

## 🚀 Deployment Architecture

### Production Pipeline
```
┌─────────────┐
│ Data Source │ (Real-time data stream)
└──────┬──────┘
       │
       ▼
┌──────────────────────┐
│ Data Collection      │ (Pipeline)
│ • API/Database       │
│ • ETL process        │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Preprocessing        │ (DataProcessor)
│ • Clean & validate   │
│ • Feature creation   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Model Inference      │ (Forecaster)
│ • Load pre-trained   │
│ • Generate forecast  │
└──────┬───────────────┘
       │
       ├──────────────┬─────────────┐
       │              │             │
       ▼              ▼             ▼
     REST API    Database    Message Queue
     (Flask)   (PostgreSQL) (RabbitMQ/Kafka)
       │              │             │
       │              └──────┬──────┘
       │                     │
       ▼                     ▼
   Consumers          Analytics Platform
   • Mobile apps      • BI Tools
   • Web UI            • Data Warehouse
   • Third-party APIs  • Dashboards
```

## 📈 Performance Characteristics

### Training
- Data Loading: ~1-2s (depends on file size)
- Feature Engineering: ~2-5s
- Model Training: ~10-30s
- Evaluation: ~1-2s
- **Total**: ~15-40s

### Inference
- Per prediction: ~10-50ms
- Batch (1000): ~100-500ms
- **Latency**: Sub-second for real-time applications

### Memory Usage
- Models: ~10-50MB each
- Feature cache: ~50-100MB
- Dashboard: ~100-200MB
- **Total**: ~300-500MB

## 🔐 Error Handling

```
Exception Handling Chain:
1. Data Validation
   ├─ Check for missing values
   ├─ Verify data types
   └─ Validate ranges

2. Feature Engineering
   ├─ Handle NaN in features
   ├─ Check feature dimension
   └─ Validate scaling

3. Model Inference
   ├─ Check input shape
   ├─ Verify feature names
   └─ Handle prediction errors

4. Logging & Monitoring
   ├─ Log all errors
   ├─ Track metrics
   └─ Alert on anomalies
```

## 📚 References

- **Config**: `config.yaml`
- **Source Code**: `src/` directory
- **Examples**: `example_usage.py`
- **Notebook**: `Model_Training/ecommerce.ipynb`

---

**Version**: 1.0.0
**Last Updated**: August 13, 2026
