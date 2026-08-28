import numpy as np
import joblib
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


class ModelTrainer:
    def __init__(self, params=None):
        self.params = params or {
            'objective': 'reg:squarederror',
            'n_estimators': 100,
            'max_depth': 5,
            'learning_rate': 0.1,
            'random_state': 42
        }

    def train_sales_model(self, X_train, y_train):
        model = XGBRegressor(**self.params)
        model.fit(X_train, y_train)
        return model

    def train_category_model(self, X_train, y_train):
        model = XGBRegressor(**self.params)
        model.fit(X_train, y_train)
        return model

    def evaluate(self, model, X_test, y_test, model_name='Model'):
        y_pred = model.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        return {'rmse': rmse, 'mae': mae, 'r2': r2}

    def print_evaluation(self, metrics, title=''):
        if title:
            print(f"\n{title}")
            print("-" * 50)
        print(f"RMSE: {metrics['rmse']:.4f}")
        print(f"MAE:  {metrics['mae']:.4f}")
        print(f"R²:   {metrics['r2']:.4f}")

    def get_category_rmse(self, model, X_test, y_test):
        y_pred = model.predict(X_test)
        if len(y_test.shape) > 1:
            return {f'Cat_{i}': np.sqrt(mean_squared_error(y_test[:, i], y_pred[:, i]))
                    for i in range(y_test.shape[1])}
        return {'Sales': np.sqrt(mean_squared_error(y_test, y_pred))}

    def save_model(self, model, filepath):
        joblib.dump(model, filepath)

    def load_model(self, filepath):
        return joblib.load(filepath)
