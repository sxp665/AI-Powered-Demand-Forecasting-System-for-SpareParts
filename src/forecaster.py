import pandas as pd
import numpy as np


class SalesForecaster:
    def __init__(self, model):
        self.model = model

    def forecast_future_sales(self, X_train, n_steps=7):
        last_features = X_train.iloc[-1:].copy()
        forecasts = []

        for _ in range(n_steps):
            pred = self.model.predict(last_features)[0]
            forecasts.append(pred)
            last_features.iloc[0] = np.roll(last_features.iloc[0], -1)
            last_features.iloc[0, -1] = pred

        return pd.DataFrame({'forecast': forecasts})


class CategoryForecaster:
    def __init__(self, model):
        self.model = model

    def forecast_future_demand(self, X_train, y_train, n_steps=7):
        last_features = X_train.iloc[-1:].copy()
        forecasts = []

        for _ in range(n_steps):
            pred = self.model.predict(last_features)[0]
            forecasts.append(pred)
            last_features.iloc[0] = np.roll(last_features.iloc[0], -1)
            last_features.iloc[0, -1] = pred.mean() if isinstance(pred, np.ndarray) else pred

        if isinstance(forecasts[0], np.ndarray):
            return pd.DataFrame(forecasts)
        return pd.DataFrame({'forecast': forecasts})
