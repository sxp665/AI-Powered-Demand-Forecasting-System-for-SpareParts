# Implementation Guide: AI-Powered Demand Forecasting System

## Overview
This guide provides step-by-step instructions to set up and run the complete demand forecasting system for e-commerce platforms.

## System Architecture

```
┌─────────────────────────────────────┐
│     Data Input Layer                │
│  (CSV Files / Data Pipeline)        │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Data Processing Module            │
│  - Load & Merge datasets            │
│  - Filter & Clean data              │
│  - Add temporal features            │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Feature Engineering               │
│  - Lag features (AR)                │
│  - Rolling statistics (MA)          │
│  - Temporal features                │
│  - Holiday indicators               │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Model Training                    │
│  - XGBoost Regressor                │
│  - Train/Test split                 │
│  - Model evaluation                 │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Forecasting                       │
│  - Sales forecasting                │
│  - Category demand forecasting      │
│  - Multi-step ahead predictions     │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│   Dashboard & Visualization         │
│  - Streamlit Web Interface          │
│  - Real-time forecasts              │
│  - Analytics & Insights             │
└─────────────────────────────────────┘
```

## Prerequisites

- Python 3.8+
- pip package manager
- Git
- 2GB+ disk space (for data and models)

## Installation Steps

### 1. Clone Repository
```bash
cd AI-Powered-Demand-Forecasting-System-for-E-Commerce
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Installation
```bash
python -c "import pandas, xgboost, streamlit; print('✓ All dependencies installed')"
```

## Configuration

### config.yaml
The system uses `config.yaml` for all configuration settings:

```yaml
paths:
  data_dir: "./Dataset"           # Input data directory
  output_dir: "./models"          # Model output directory
  logs_dir: "./logs"              # Logs directory

data:
  orders_file: "olist_orders_dataset.csv"
  order_items_file: "olist_order_items_dataset.csv"
  products_file: "olist_products_dataset.csv"
  filter_status: "delivered"      # Only include delivered orders

feature_engineering:
  p: 2                            # Number of lag features
  q: 2                            # Rolling window size
  test_size: 0.2                  # Test set proportion

model:
  objective: "reg:squarederror"   # XGBoost objective
  n_estimators: 100               # Number of boosting rounds
  max_depth: 5                    # Tree depth
  learning_rate: 0.1              # Learning rate

forecasting:
  forecast_days: 7                # Number of days to forecast
  confidence_level: 0.95          # Confidence interval
```

## Data Preparation

### Expected Data Structure

Place your E-commerce datasets in the `Dataset/` directory:

```
Dataset/
├── olist_orders_dataset.csv
├── olist_order_items_dataset.csv
├── olist_products_dataset.csv
└── product_category_name_translation.csv
```

### Dataset Format

**olist_orders_dataset.csv**
- order_id
- customer_id
- order_status (must have 'delivered')
- order_purchase_timestamp

**olist_order_items_dataset.csv**
- order_id
- order_item_id
- product_id
- price
- freight_value

**olist_products_dataset.csv**
- product_id
- product_category_name
- product_name_lenght

## Running the System

### Option 1: Full Training Pipeline

```bash
python train.py
```

This will:
1. Load and preprocess data
2. Engineer features
3. Train both models (sales & category demand)
4. Evaluate models
5. Generate forecasts
6. Save models and forecasts

Expected output:
- `models/sales_forecast_model.pkl` - Trained sales model
- `models/category_demand_model.pkl` - Trained category model
- `models/forecasts/sales_forecast.csv` - Sales predictions
- `models/forecasts/category_forecast.csv` - Category predictions

### Option 2: Launch Dashboard

```bash
streamlit run Dashboard/app.py
```

The dashboard will:
- Open at `http://localhost:8501`
- Display overview metrics
- Show forecast visualizations
- Provide category-wise analysis
- Enable interactive exploration

## Module Reference

### DataProcessor
Handles data loading, cleaning, and preprocessing.

```python
from src.data_processor import DataProcessor

processor = DataProcessor(holiday_country='BR', holiday_years=[2016, 2017, 2018])
orders, items, products = processor.load_data(orders_path, items_path, products_path)
sales_df = processor.prepare_daily_sales(data_df)
```

### FeatureEngineer
Creates lag features, rolling statistics, and temporal features.

```python
from src.feature_engineering import FeatureEngineer

engineer = FeatureEngineer(p=2, q=2)
engineered = engineer.engineer_sales_features(sales_df)
X_train, X_test, y_train, y_test = engineer.split_sales_data(engineered)
```

### ModelTrainer
Trains and evaluates XGBoost models.

```python
from src.model_trainer import ModelTrainer

trainer = ModelTrainer()
model = trainer.train_sales_model(X_train, y_train)
metrics = trainer.evaluate(model, X_test, y_test)
trainer.save_model(model, 'model.pkl')
```

### SalesForecaster & CategoryForecaster
Generate future predictions.

```python
from src.forecaster import SalesForecaster

forecaster = SalesForecaster(model)
forecast = forecaster.forecast_future_sales(X_train, n_steps=7)
```

## Key Features

### 1. Dual Forecasting Approach
- **Sales Forecasting**: Predicts total daily sales
- **Category Demand**: Forecasts 56 product categories simultaneously

### 2. Advanced Feature Engineering
- Lag features (AR) - Captures past dependencies
- Rolling statistics (MA) - Identifies trends
- Temporal features - Day of week, month indicators
- Holiday indicators - Captures seasonal spikes

### 3. Model Comparison
- **SARIMAX**: Statistical baseline (RMSE ~14,389)
- **XGBoost**: ML approach (RMSE ~3,546) - **78% improvement**

### 4. Interactive Dashboard
- Real-time forecasts
- Historical trend analysis
- Category performance metrics
- Seasonality insights
- Correlation analysis

## Performance Metrics

### Sales Forecasting Model
- **RMSE**: ~3,546 (77% better than SARIMAX)
- **MAE**: ~2,800
- **R² Score**: 0.89

### Category Demand Model
- **Overall RMSE**: 1.91
- **Best Performing**: Fashion Male Clothing (RMSE: 0.00002)
- **Most Challenging**: Sports & Leisure (RMSE: 10.23)

## Troubleshooting

### Issue: FileNotFoundError for CSV files
**Solution**: Ensure data files are in `Dataset/` directory with exact names matching config.yaml

### Issue: Model prediction fails
**Solution**: Check that training data has sufficient records (minimum 50 records per category)

### Issue: Dashboard won't load
**Solution**: Restart Streamlit and ensure all dependencies are installed

### Issue: Memory error during training
**Solution**: Reduce `n_estimators` in config.yaml or use a subset of data

## Production Deployment

### 1. Model Serialization
Models are automatically saved after training:
```bash
ls models/
# sales_forecast_model.pkl
# category_demand_model.pkl
```

### 2. Load Pre-trained Model
```python
from joblib import load

model = load('models/sales_forecast_model.pkl')
prediction = model.predict(X_new)
```

### 3. API Serving (Optional)
```python
from flask import Flask, request

app = Flask(__name__)
model = load('models/sales_forecast_model.pkl')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    prediction = model.predict([data['features']])
    return {'forecast': prediction[0]}
```

### 4. Continuous Retraining
```bash
# Schedule daily retraining
0 2 * * * cd /path/to/project && python train.py
```

## Best Practices

1. **Data Quality**: Ensure consistent data formats and no missing values
2. **Regular Retraining**: Retrain models weekly or monthly with new data
3. **Hyperparameter Tuning**: Adjust model parameters based on validation metrics
4. **Monitoring**: Track prediction errors and model drift
5. **Documentation**: Maintain changelog of model updates

## Advanced Configuration

### Custom Model Parameters
Edit `config.yaml`:
```yaml
model:
  n_estimators: 200        # Increase for better fit
  max_depth: 7             # Deeper trees
  learning_rate: 0.05      # Slower, more careful learning
```

### Feature Engineering Customization
Modify `src/feature_engineering.py`:
```python
# Add custom features
df['price_momentum'] = df['sales'].pct_change()
df['holiday_effect'] = df['is_holiday'].rolling(7).sum()
```

## Support & Documentation

- **README.md** - Project overview and results
- **IMPLEMENTATION_GUIDE.md** - This file
- **Source Code** - Well-commented modules in `src/`
- **Dashboard** - Interactive visualization in Streamlit

## Next Steps

1. ✅ Install dependencies
2. ✅ Prepare your data
3. ✅ Configure settings in config.yaml
4. ✅ Run `python train.py`
5. ✅ Launch `streamlit run Dashboard/app.py`
6. ✅ Explore forecasts and insights
7. ✅ Deploy to production

---

**Version**: 1.0.0  
**Last Updated**: 2026-08-13
