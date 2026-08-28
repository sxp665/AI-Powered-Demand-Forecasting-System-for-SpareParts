import yaml
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from src.data_processor import DataProcessor
from src.feature_engineering import FeatureEngineer
from src.model_trainer import ModelTrainer
from src.forecaster import SalesForecaster, CategoryForecaster

def load_config(config_path: str = "config.yaml"):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def generate_demo_data():
    """Generate synthetic demo data for 8 hardware components"""
    np.random.seed(42)

    hardware_components = [
        'battery_unit', 'controller', 'controller_component', 'fan',
        'memory', 'network_card', 'psu', 'storage_drive'
    ]

    # Generate 24 months of daily data
    dates = pd.date_range(start='2016-09-01', end='2018-08-31', freq='D')
    data = []

    for date in dates:
        # Base demand with seasonality
        day_of_week = date.dayofweek
        month = date.month

        # Higher demand on weekdays
        weekday_factor = 1.2 if day_of_week < 5 else 0.8

        # Seasonality: peak in Dec, low in Jan
        seasonality = 0.7 + 0.6 * np.sin(2 * np.pi * (month - 1) / 12)

        for component in hardware_components:
            # Component-specific base demand
            base_demand = {
                'battery_unit': 28,
                'controller': 35,
                'controller_component': 18,
                'fan': 52,
                'memory': 68,
                'network_card': 32,
                'psu': 48,
                'storage_drive': 75
            }

            demand = base_demand[component] * seasonality * weekday_factor
            demand += np.random.normal(0, demand * 0.15)  # Add noise
            demand = max(1, int(demand))

            # Random price between 10-500
            price = np.random.uniform(10, 500)
            value = demand * price

            # Random order status
            order_status = np.random.choice(
                ['delivered', 'shipped', 'processing', 'invoiced', 'canceled', 'unavailable'],
                p=[0.6, 0.15, 0.1, 0.05, 0.05, 0.05]
            )

            data.append({
                'order_date': date,
                'order_id': f"ORD{date.strftime('%Y%m%d')}{len(data)}",
                'product_category': component,
                'order_status': order_status,
                'price': price,
                'value': value,
                'quantity': demand,
                'freight_value': price * 0.1
            })

    return pd.DataFrame(data)

def main():
    config = load_config()

    print("=" * 60)
    print("E-Commerce Demand Forecasting System - Training Pipeline")
    print("DEMO MODE - Using Synthetic Data")
    print("=" * 60)

    # Initialize components
    print("\n1. Generating demo data...")
    data_processor = DataProcessor(
        holiday_country=config['preprocessing']['holiday_country'],
        holiday_years=config['preprocessing']['holiday_years']
    )

    try:
        demo_df = generate_demo_data()
        print(f"✓ Generated {len(demo_df):,} demo records")
        print(f"✓ Data spans 24 months with 8 hardware components")
    except Exception as e:
        print(f"✗ Error generating demo data: {e}")
        return

    # Preprocess demo data
    print("\n2. Preprocessing demo data...")
    demo_df['order_status_original'] = demo_df['order_status']
    data_processor_temp = data_processor
    # Convert to format expected by merge
    orders_df = demo_df[['order_date', 'order_id', 'order_status']].drop_duplicates()
    orders_df = data_processor.preprocess_orders(orders_df)
    print(f"✓ Included all order statuses: {len(orders_df):,} records")

    # Process demo data
    print("\n3. Processing demo data...")
    data_df = demo_df[['order_date', 'product_category', 'value']].copy()
    data_df['order_date'] = pd.to_datetime(data_df['order_date'])
    data_df = data_processor.add_holiday_indicator(data_df.rename(columns={'order_date': 'order_date'}))
    # Manually add is_holiday column if not present
    if 'is_holiday' not in data_df.columns:
        data_df['is_holiday'] = 0
    print(f"✓ Demo data processed. Shape: {data_df.shape}")

    # Filter to hardware categories only
    print("\n3.5. Filtering to hardware categories...")
    data_df = data_processor.filter_categories(data_df)
    print(f"✓ Filtered to 8 hardware components. Shape: {data_df.shape}")

    # Prepare sales data
    print("\n4. Preparing sales forecasting data...")
    sales_df = data_processor.prepare_daily_sales(data_df)
    print(f"✓ Sales data shape: {sales_df.shape}")

    # Prepare category data
    print("\n5. Preparing category demand data...")
    category_df = data_processor.prepare_category_demand(data_df)
    print(f"✓ Category data shape: {category_df.shape}")

    # Feature engineering
    print("\n6. Engineering features...")
    feature_engineer = FeatureEngineer(
        p=config['feature_engineering']['p'],
        q=config['feature_engineering']['q']
    )

    sales_features = feature_engineer.engineer_sales_features(sales_df)
    print("✓ Sales features engineered")

    category_features = feature_engineer.engineer_category_features(category_df)
    print("✓ Category features engineered")

    # Split data
    print("\n7. Splitting data...")
    X_train_sales, X_test_sales, y_train_sales, y_test_sales = \
        feature_engineer.split_sales_data(sales_features, config['feature_engineering']['test_size'])

    print(f"✓ Sales train/test split: {X_train_sales.shape} / {X_test_sales.shape}")

    X_train_cat, X_test_cat, y_train_cat, y_test_cat = \
        feature_engineer.split_category_data(category_features, config['feature_engineering']['test_size'])
    print(f"✓ Category train/test split: {X_train_cat.shape} / {X_test_cat.shape}")

    # Train models
    print("\n8. Training models...")
    trainer = ModelTrainer({
        'objective': config['model']['objective'],
        'n_estimators': config['model']['n_estimators'],
        'max_depth': config['model']['max_depth'],
        'learning_rate': config['model']['learning_rate'],
        'random_state': config['model']['random_state']
    })

    sales_model = trainer.train_sales_model(X_train_sales, y_train_sales)
    print("✓ Sales forecasting model trained")

    category_model = trainer.train_category_model(X_train_cat, y_train_cat)
    print("✓ Category demand model trained")

    # Evaluate models
    print("\n9. Evaluating models...")
    sales_metrics = trainer.evaluate(sales_model, X_test_sales, y_test_sales, 'Sales Model')
    trainer.print_evaluation(sales_metrics, "Sales Forecasting Model")

    category_metrics = trainer.evaluate(category_model, X_test_cat, y_test_cat, 'Category Model')
    trainer.print_evaluation(category_metrics, "Category Demand Model")

    # Category-wise metrics
    category_rmse = trainer.get_category_rmse(category_model, X_test_cat, y_test_cat)
    print("\nCategory-wise RMSE (Top 10):")
    for cat, rmse in sorted(category_rmse.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {cat:35s}: {rmse:8.4f}")

    # Save models
    print("\n10. Saving models...")
    output_dir = Path(config['paths']['output_dir'])
    output_dir.mkdir(parents=True, exist_ok=True)

    sales_model_path = output_dir / "sales_forecast_model.pkl"
    trainer.save_model(sales_model, str(sales_model_path))
    print(f"✓ Sales model saved to {sales_model_path}")

    category_model_path = output_dir / "category_demand_model.pkl"
    trainer.save_model(category_model, str(category_model_path))
    print(f"✓ Category model saved to {category_model_path}")

    # Generate forecasts
    print("\n11. Generating forecasts...")
    sales_forecaster = SalesForecaster(sales_model)
    sales_forecast = sales_forecaster.forecast_future_sales(X_train_sales, config['forecasting']['forecast_days'])
    print(f"✓ Sales forecast:\n{sales_forecast.head()}")

    category_forecaster = CategoryForecaster(category_model)
    category_forecast = category_forecaster.forecast_future_demand(X_train_cat, y_train_cat, config['forecasting']['forecast_days'])
    print(f"\n✓ Category demand forecast:\n{category_forecast.head()}")

    # Save forecasts
    forecast_dir = output_dir / "forecasts"
    forecast_dir.mkdir(parents=True, exist_ok=True)

    sales_forecast.to_csv(forecast_dir / "sales_forecast.csv")
    category_forecast.to_csv(forecast_dir / "category_forecast.csv")
    print(f"✓ Forecasts saved to {forecast_dir}")

    print("\n" + "=" * 60)
    print("Training pipeline completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()
