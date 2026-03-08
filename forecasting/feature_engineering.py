"""Helpers for constructing machine‑learning features from raw data frames."""
from typing import List, Dict
import pandas as pd


def create_lag_features(
    df: pd.DataFrame, max_lag: int, prefix: str = "lag"
) -> pd.DataFrame:
    """Return a new DataFrame containing lagged columns for each series.

    For each column ``c`` in ``df`` this will synthesize ``max_lag`` new
    columns named ``{prefix}_{c}_{k}`` where ``k`` ranges from 1 to
    ``max_lag``.  The resulting frame is indexed identically to ``df`` and
    includes the original columns as well.
    """
    features = df.copy()
    for lag in range(1, max_lag + 1):
        shifted = df.shift(lag)
        shifted.columns = [f"{prefix}_{col}_{lag}" for col in df.columns]
        features = pd.concat([features, shifted], axis=1)
    return features


def create_rolling_features(
    df: pd.DataFrame, windows: List[int], prefix: str = "roll"
) -> pd.DataFrame:
    """Add rolling-window statistics (mean, std) for each series.

    ``windows`` is a list of integer window lengths in days.  The output
    contains columns like ``{prefix}_{col}_mean_{w}`` and
    ``{prefix}_{col}_std_{w}``.
    """
    features = df.copy()
    for w in windows:
        rolled = df.rolling(window=w)
        mean = rolled.mean()
        std = rolled.std()
        mean.columns = [f"{prefix}_{col}_mean_{w}" for col in df.columns]
        std.columns = [f"{prefix}_{col}_std_{w}" for col in df.columns]
        features = pd.concat([features, mean, std], axis=1)
    return features


def build_training_matrix(
    df: pd.DataFrame,
    target_series: int,
    max_lag: int,
    horizon: int = 1,
) -> (pd.DataFrame, pd.Series):
    """Given a pivoted data frame, construct ``X`` and ``y`` for supervision.

    ``df`` is expected to have one column per series id.  ``target_series``
    selects which column we are predicting.  ``max_lag`` controls how many
    past days of every series are included as features (via
    ``create_lag_features``).  ``horizon`` is the number of days ahead of the
    last observation to predict; ``y`` will be the value of ``target_series``
    at ``t + horizon``.  Rows where any of the lag columns or ``y`` are
    ``NaN`` are dropped.
    """
    if target_series not in df.columns:
        raise ValueError(f"target_series {target_series} not in dataframe columns")

    # lag features for all series
    feats = create_lag_features(df, max_lag=max_lag)

    # target column shifted backwards by horizon
    target = df[target_series].shift(-horizon)

    # align and drop missing
    combined = feats.copy()
    combined['__target__'] = target
    combined.dropna(inplace=True)
    y = combined.pop('__target__')
    X = combined
    return X, y
