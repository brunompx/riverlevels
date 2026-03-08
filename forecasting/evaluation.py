"""Utilities for examining model performance and plotting results."""
from typing import Tuple

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error


def score_predictions(y_true: pd.Series, y_pred: pd.Series) -> Tuple[float, float]:
    """Return MAE and RMSE between ``y_true`` and ``y_pred``."""
    return (
        mean_absolute_error(y_true, y_pred),
        mean_squared_error(y_true, y_pred, squared=False),
    )


def plot_series(
    history: pd.Series,
    predictions: pd.Series,
    title: str = "",
):
    """Plot historical and predicted values on the same axes."""
    plt.figure(figsize=(10, 4))
    plt.plot(history.index, history.values, label='history')
    plt.plot(predictions.index, predictions.values, label='forecast', linestyle='--')
    plt.legend()
    plt.title(title)
    plt.xlabel('date')
    plt.ylabel('level')
    plt.tight_layout()
    plt.show()
