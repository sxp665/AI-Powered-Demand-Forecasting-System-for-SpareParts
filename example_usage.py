"""
Example usage of the spare parts demand forecasting system.

This script demonstrates how to use the individual modules to:
1. Load real spare parts data from CSV
2. Engineer features
3. Train models
4. Generate forecasts
"""

from pathlib import Path
import pandas as pd
import numpy as np
from src.data_processor import DataProcessor
from src.feature_engineering import FeatureEngineer
from src.model_trainer import ModelTrainer
from src.forecaster import SalesForecaster, CategoryForecaster
from src.utils import Logger, ForecastAnalyzer

def main():
    logger = Logger()

    # Configuration
    logger.info("Starting spare parts demand forecasting example...")

    # Initialize processor
    processor = DataProcessor(holiday_country='BR', holiday_years=[2016, 2017, 2018])

    # Load real data from CSV
    data_dir = Path("Dataset")
    spare_parts_file = data_dir / "spare_parts_planning_data_Master_Sparing_Data.csv"

    logger.info("=" * 60)
    logger.info("Step 1: Data Processing")
    logger.info("=" * 60)

    if not spare_parts_file.exists():
        logger.error(f"File not found: {spare_parts_file}")
        logger.info("Please place spare_parts_planning_data_Master_Sparing_Data.csv in Dataset/")
        return

    try:
        logger.info("\nLoading real spare parts data from CSV...")
        spare_parts_df = processor.load_spare_parts_data(str(spare_parts_file))
        logger.info(f"✓ Loaded {len(spare_parts_df):,} records from real data")
    except Exception as e:
        logger.error(f"Error loading real data: {e}")
        return

    # Preprocess
    logger.info("\nPreprocessing data...")
    data_df = processor.preprocess_spare_parts(spare_parts_df)
    logger.info(f"✓ Data shape: {data_df.shape}")

    # Prepare sales data
    logger.info("\nPreparing sales data...")
    try:
        sales_df = processor.prepare_daily_sales_spare_parts(data_df)
        logger.info(f"✓ Sales data shape: {sales_df.shape}")
    except Exception as e:
        logger.error(f"Error preparing sales data: {e}")
        return

    # Prepare category data
    logger.info("\nPreparing category demand data...")
    try:
        category_df = processor.prepare_category_demand_spare_parts(data_df)
        if category_df is not None:
            logger.info(f"✓ Category data shape: {category_df.shape}")
        else:
            logger.info("ℹ No category data available")
            category_df = None
    except Exception as e:
        logger.warning(f"Could not prepare category data: {e}")
        category_df = None

    # Feature engineering
    logger.info("\n" + "=" * 60)
    logger.info("Step 2: Feature Engineering")
    logger.info("=" * 60)

    engineer = FeatureEngineer(p=2, q=2)

    sales_features = engineer.engineer_sales_features(sales_df)
    logger.info("✓ Sales features engineered")

    category_features = None
    if category_df is not None:
        category_features = engineer.engineer_category_features(category_df)
        logger.info("✓ Category features engineered")

    # Split data
    logger.info("\nSplitting data (80/20)...")
    X_train_sales, X_test_sales, y_train_sales, y_test_sales = \
        engineer.split_sales_data(sales_features, test_size=0.2)
    logger.info(f"✓ Sales train: {X_train_sales.shape}, test: {X_test_sales.shape}")

    X_train_cat = X_test_cat = y_train_cat = y_test_cat = None
    if category_features is not None:
        X_train_cat, X_test_cat, y_train_cat, y_test_cat = \
            engineer.split_category_data(category_features, test_size=0.2)
        logger.info(f"✓ Category train: {X_train_cat.shape}, test: {X_test_cat.shape}")

    # Train models
    logger.info("\n" + "=" * 60)
    logger.info("Step 3: Model Training")
    logger.info("=" * 60)

    trainer = ModelTrainer()

    sales_model = trainer.train_sales_model(X_train_sales, y_train_sales)
    logger.info("✓ Sales forecasting model trained")

    category_model = None
    if X_train_cat is not None:
        category_model = trainer.train_category_model(X_train_cat, y_train_cat)
        logger.info("✓ Category demand model trained")

    # Evaluate models
    logger.info("\n" + "=" * 60)
    logger.info("Step 4: Model Evaluation")
    logger.info("=" * 60)

    sales_metrics = trainer.evaluate(sales_model, X_test_sales, y_test_sales, 'Sales')
    trainer.print_evaluation(sales_metrics, "Sales Forecasting Model")

    if category_model is not None:
        category_metrics = trainer.evaluate(category_model, X_test_cat, y_test_cat, 'Category')
        trainer.print_evaluation(category_metrics, "Category Demand Model")

    # Forecasting
    logger.info("\n" + "=" * 60)
    logger.info("Step 5: Generating Forecasts")
    logger.info("=" * 60)

    sales_forecaster = SalesForecaster(sales_model)
    sales_forecast = sales_forecaster.forecast_future_sales(X_train_sales, n_steps=7)
    logger.info(f"✓ Sales forecast generated for {len(sales_forecast)} days")
    logger.info("\nSales Forecast:")
    logger.info(str(sales_forecast))

    if category_model is not None:
        category_forecaster = CategoryForecaster(category_model)
        category_forecast = category_forecaster.forecast_future_demand(X_train_cat, y_train_cat, n_steps=7)
        logger.info(f"✓ Category forecast generated for {len(category_forecast)} days")
        logger.info("\nCategory Demand Forecast (first 5 columns):")
        logger.info(str(category_forecast.iloc[:, :5]))

    # Analysis
    logger.info("\n" + "=" * 60)
    logger.info("Step 6: Forecast Analysis")
    logger.info("=" * 60)

    analyzer = ForecastAnalyzer()
    forecast_summary = analyzer.get_forecast_summary(sales_forecast)
    logger.info(f"Sales forecast summary: {forecast_summary}")

    # Save results
    logger.info("\n" + "=" * 60)
    logger.info("Step 7: Saving Results")
    logger.info("=" * 60)

    output_dir = Path("models/forecasts")
    output_dir.mkdir(parents=True, exist_ok=True)

    trainer.save_model(sales_model, str(Path("models") / "sales_model.pkl"))
    logger.info("✓ Sales model saved")

    if category_model is not None:
        trainer.save_model(category_model, str(Path("models") / "category_model.pkl"))
        logger.info("✓ Category model saved")

    sales_forecast.to_csv(output_dir / "sales_forecast.csv")
    logger.info(f"✓ Forecasts saved to {output_dir}")

    if category_model is not None:
        category_forecast.to_csv(output_dir / "category_forecast.csv")

    logger.info("\n" + "=" * 60)
    logger.info("✓ Example completed successfully!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
