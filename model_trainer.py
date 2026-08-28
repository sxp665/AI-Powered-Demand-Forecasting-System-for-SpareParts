import numpy as np
import pandas as pd
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from joblib import dump, load
from pathlib import Path
from typing import Dict, Tuple, Any

class ModelTrainer:
    def __init__(self, model_params: Dict[str, Any] = None):
        self.model_params = model_params or {
            'objective': 'reg:squarederror',
            'n_estimators': 100,
            'max_depth': 5,
            'learning_rate': 0.1,
            'random_state': 42
        }
        self.models = {}
        self.metrics = {}

    def train_sales_model(self, X_train, y_train) -> XGBRegressor:
        model = XGBRegressor(**self.model_params)
        model.fit(X_train, y_train)
        self.models['sales'] = model
        return model

    def train_category_model(self, X_train, y_train) -> XGBRegressor:
        model_params = self.model_params.copy()
        model = XGBRegressor(**model_params)
        model.fit(X_train, y_train)
        self.models['category'] = model
        return model

    def evaluate(self, model: XGBRegressor, X_test, y_test, model_name: str = 'model') -> Dict:
        y_pred = model.predict(X_test)

        if isinstance(y_test, pd.Series):
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            metrics = {
                'mse': mse,
                'rmse': rmse,
                'mae': mae,
                'r2': r2
            }
        else:
            # Multi-output case
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            metrics = {
                'mse': mse,
                'rmse': rmse,
                'mae': mae,
                'r2': r2
            }

        self.metrics[model_name] = metrics
        return metrics

    def get_category_rmse(self, model: XGBRegressor, X_test, y_test) -> Dict[str, float]:
        y_pred = model.predict(X_test)
        category_rmse = {}

        for i, col in enumerate(y_test.columns):
            rmse = np.sqrt(mean_squared_error(y_test.iloc[:, i], y_pred[:, i]))
            category_rmse[col] = rmse

        return category_rmse

    def save_model(self, model: XGBRegressor, filepath: str):
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        dump(model, filepath)

    def load_model(self, filepath: str) -> XGBRegressor:
        return load(filepath)

    def print_evaluation(self, metrics: Dict, model_name: str = 'Model'):
        print(f"\n{'='*50}")
        print(f"{model_name} Performance Metrics")
        print(f"{'='*50}")
        for metric, value in metrics.items():
            print(f"{metric.upper():12s}: {value:12.4f}")
        print(f"{'='*50}\n")
