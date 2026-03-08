# Forecasting Module

This package provides components for training and running river level forecasts
using historical readings stored in the `AlertData` model.

## Overview

- `data_loader.py` – load series data from the database into a pandas DataFrame.
- `feature_engineering.py` – create lag and rolling-window features and build
  supervised training matrices.
- `model_training.py` – wrapper around LightGBM for training, saving, and loading models.
- `prediction.py` – recursive multi-day prediction helper.
- `evaluation.py` – simple scoring and plotting utilities.
- `views.py`/`urls.py` – Django API endpoint returning a 10‑day forecast.
- `tests.py` – standalone unit tests (run with `PYTHONPATH=. python3 forecasting/tests.py`).

## Usage

1. **Install dependencies** (after updating `requirements.txt`):
   ```
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Migrate database** (adds `Forecast` table once migrations are created):
   ```bash
   python manage.py makemigrations forecasting
   python manage.py migrate
   ```

3. **Train a model manually** (example for series 34):
   ```python
   from forecasting.data_loader import load_series_data
   from forecasting.model_training import ModelTrainer

   df = load_series_data()
   trainer = ModelTrainer(target_series=34, max_lag=30, horizon=1)
   metrics = trainer.fit(df)
   trainer.save('forecasting/models/model_34.pkl')
   print(metrics)
   ```

4. **Request a forecast via HTTP**
   - Start the Django server: `python manage.py runserver`
   - Visit `http://localhost:8000/api/forecast/34/` to retrieve JSON data.

5. **Run tests**
   ```bash
   PYTHONPATH=. /home/bruno/Documents/projects/riverlevels/venv/bin/python3 forecasting/tests.py
   ```

## Extending

- Adjust `max_lag` or add rolling features in `feature_engineering.py`.
- Swap LightGBM for XGBoost or add a PyTorch-based model (e.g. TFT) by
  subclassing `ModelTrainer`.
- Store prediction results by saving to the `Forecast` model or a new table.

This module provides a starting point for river-level forecasting and can be
expanded as additional data and requirements emerge.