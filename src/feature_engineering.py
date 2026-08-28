import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from typing import Tuple

class FeatureEngineer:
    def __init__(self, p: int = 2, q: int = 2):
        self.p = p
        self.q = q

    def engineer_sales_features(self, sales_df: pd.DataFrame) -> pd.DataFrame:
        df = sales_df.copy()
        df.index = pd.to_datetime(df.index)

        # Lag features (AR part)
        for lag in range(1, self.p + 1):
            df[f'lag_{lag}'] = df['sales'].shift(lag)

        # Rolling statistics (MA part)
        df[f'rolling_mean_{self.q}'] = df['sales'].rolling(window=self.q).mean()

        # Temporal features
        df['day_of_week'] = df.index.dayofweek
        df['month'] = df.index.month
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)

        df.dropna(inplace=True)
        return df

    def engineer_category_features(self, category_df: pd.DataFrame) -> pd.DataFrame:
        df = category_df.copy()
        df.index = pd.to_datetime(df.index)
        product_categories = [col for col in df.columns if col != 'is_holiday']

        # Temporal features
        df['day_of_week'] = df.index.dayofweek
        df['month'] = df.index.month
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)

        # Lag and rolling features for each category
        for cat in product_categories:
            for lag in range(1, self.p + 1):
                df[f'{cat}_lag_{lag}'] = df[cat].shift(lag)
            df[f'{cat}_rolling_mean_{self.q}'] = df[cat].rolling(window=self.q).mean()

        df.dropna(inplace=True)
        return df

    def split_sales_data(self, engineered_df: pd.DataFrame, test_size: float = 0.2):
        X = engineered_df[['lag_1', 'lag_2', 'rolling_mean_2', 'day_of_week', 'month', 'is_holiday']]
        y = engineered_df['sales']

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, shuffle=False)
        return X_train, X_test, y_train, y_test

    def split_category_data(self, engineered_df: pd.DataFrame, test_size: float = 0.2):
        product_categories = [col for col in engineered_df.columns
                             if not any(x in col for x in ['lag_', 'rolling_', 'day_', 'month', 'weekend', 'holiday'])]

        feature_cols = [col for col in engineered_df.columns if col not in product_categories]
        X = engineered_df[feature_cols]
        y = engineered_df[product_categories]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, shuffle=False)
        return X_train, X_test, y_train, y_test
