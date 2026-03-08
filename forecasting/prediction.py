from datetime import timedelta
from typing import List

import pandas as pd

from forecasting.feature_engineering import create_lag_features
from forecasting.model_training import ModelTrainer


def predict_recursive(
    df: pd.DataFrame,
    trainer: ModelTrainer,
    n_days: int = 10,
) -> pd.DataFrame:
    """Given historical data and a fitted trainer, forecast ``n_days``.

    ``df`` must have a daily index and columns for series ids; the last row
    represents the most recent observation.  ``trainer`` must already have a
    fitted ``model``.  The routine returns a DataFrame with ``n_days`` rows
    and one column corresponding to ``trainer.target_series``; the index is the
    future dates.

    The prediction is done recursively: the model trained for ``horizon`` (most
    often 1) is used to predict the next step, then that prediction is appended
    to the history and used to predict the step after, etc.
    """
    if trainer.model is None:
        raise RuntimeError("trainer has no fitted model")

    history = df.copy()
    last_date = history.index.max()
    forecasts = []

    for i in range(1, n_days + 1):
        # build features for the next day using the most recent ``max_lag`` rows
        feats = create_lag_features(history, trainer.max_lag)
        # the model expects the features corresponding to the final (most
        # recent) date, so take the last row of the feature matrix
        row = feats.iloc[[-1]]
        pred = trainer.model.predict(row)[0]
        next_date = last_date + timedelta(days=i)
        forecasts.append((next_date, pred))

        # append predicted value to history for downstream predictions; all
        # other series columns get NaN since we do not know future upstream
        new_row = {col: None for col in history.columns}
        new_row[trainer.target_series] = pred
        history.loc[next_date] = pd.Series(new_row)
    result = pd.DataFrame(forecasts, columns=['date', 'predicted'])
    result.set_index('date', inplace=True)
    return result
