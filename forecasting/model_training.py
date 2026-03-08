import pickle
from typing import Optional, Dict

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
import lightgbm as lgb

from forecasting.feature_engineering import build_training_matrix


class ModelTrainer:
    """Encapsulates training and evaluation of LightGBM regressors."""

    def __init__(self, target_series: int, max_lag: int = 30, horizon: int = 1):
        self.target_series = target_series
        self.max_lag = max_lag
        self.horizon = horizon
        self.model: Optional[lgb.LGBMRegressor] = None

    def fit(self, df: pd.DataFrame, params: Optional[Dict] = None,
            test_size: float = 0.2, random_state: int = 42):
        """Train a model on the DataFrame returned by ``load_series_data``.

        Returns a dict containing train/test metrics and the trained model is
        stored on ``self.model``.
        """
        X, y = build_training_matrix(df, self.target_series,
                                     max_lag=self.max_lag,
                                     horizon=self.horizon)
        # time-based split: last ``test_size`` fraction for testing
        split_index = int(len(X) * (1 - test_size))
        X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
        y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

        self.model = lgb.LGBMRegressor(**(params or {}))
        self.model.fit(X_train, y_train)

        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)

        # compute metrics; use sqrt manually to avoid compatibility issues
        train_rmse = mean_squared_error(y_train, y_pred_train)
        test_rmse = mean_squared_error(y_test, y_pred_test)
        results = {
            'train_mae': mean_absolute_error(y_train, y_pred_train),
            'train_rmse': train_rmse ** 0.5,
            'test_mae': mean_absolute_error(y_test, y_pred_test),
            'test_rmse': test_rmse ** 0.5,
        }
        return results

    def save(self, path: str) -> None:
        """Persist the trained model to disk with pickle."""
        if self.model is None:
            raise RuntimeError("no model to save")
        with open(path, 'wb') as f:
            pickle.dump({
                'target_series': self.target_series,
                'max_lag': self.max_lag,
                'horizon': self.horizon,
                'model': self.model,
            }, f)

    @classmethod
    def load(cls, path: str) -> 'ModelTrainer':
        """Load previously saved trainer+model."""
        with open(path, 'rb') as f:
            obj = pickle.load(f)
        trainer = cls(obj['target_series'], obj['max_lag'], obj['horizon'])
        trainer.model = obj['model']
        return trainer
