import os
import pandas as pd
from django.http import JsonResponse
from django.conf import settings

from forecasting.data_loader import load_series_data
from forecasting.model_training import ModelTrainer
from forecasting.prediction import predict_recursive


MODEL_DIR = os.path.join(settings.BASE_DIR, 'forecasting', 'models')
if not os.path.isdir(MODEL_DIR):
    os.makedirs(MODEL_DIR, exist_ok=True)


def forecast_view(request, series_id: int):
    """API endpoint returning 10‑day forecast for a given series."""
    # load current history for all series (8–34)
    df = load_series_data()
    if df.empty or series_id not in df.columns:
        return JsonResponse({'error': 'series data not available'}, status=404)

    model_path = os.path.join(MODEL_DIR, f'model_{series_id}.pkl')
    trainer: ModelTrainer
    if os.path.exists(model_path):
        trainer = ModelTrainer.load(model_path)
    else:
        # train a baseline model if none exists
        trainer = ModelTrainer(target_series=series_id, max_lag=30, horizon=1)
        trainer.fit(df)
        trainer.save(model_path)

    forecasts = predict_recursive(df, trainer, n_days=10)
    # convert to plain dict
    data = [{ 'date': d.strftime('%Y-%m-%d'), 'prediction': float(v) }
            for d, v in forecasts['predicted'].items()]
    return JsonResponse({'series_id': series_id, 'forecast': data})
