import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error


class Logger:
    def info(self, msg):
        print(msg)

    def warning(self, msg):
        print(f"⚠ {msg}")

    def error(self, msg):
        print(f"✗ {msg}")


class MetricsCalculator:
    @staticmethod
    def rmse(y_true, y_pred):
        return np.sqrt(mean_squared_error(y_true, y_pred))

    @staticmethod
    def mae(y_true, y_pred):
        return mean_absolute_error(y_true, y_pred)

    @staticmethod
    def mape(y_true, y_pred):
        return np.mean(np.abs((y_true - y_pred) / y_true)) * 100


class ForecastAnalyzer:
    def get_forecast_summary(self, forecast_df):
        if isinstance(forecast_df, pd.DataFrame):
            return {
                'mean': forecast_df.iloc[:, 0].mean(),
                'std': forecast_df.iloc[:, 0].std(),
                'min': forecast_df.iloc[:, 0].min(),
                'max': forecast_df.iloc[:, 0].max()
            }
        return {}


class DataQualityChecker:
    @staticmethod
    def check_missing_values(df):
        return df.isnull().sum()

    @staticmethod
    def check_duplicates(df):
        return df.duplicated().sum()


def save_forecast_results(forecasts, filepath):
    forecasts.to_csv(filepath)
