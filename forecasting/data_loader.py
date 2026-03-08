import os
import sys
import django

# ensure Django settings are configured so we can import models
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'riverlevels.settings')
if not django.conf.settings.configured:
    django.setup()

from typing import List, Optional
from datetime import date
import pandas as pd

from levels.models import AlertData


def load_series_data(
    series_ids: Optional[List[int]] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> pd.DataFrame:
    """Return a pandas DataFrame of alert values indexed by date.

    The returned frame has one column per series_id; index is ``date``.
    If ``series_ids`` is ``None`` the loader will pull every series found in
    the database.  Rows with missing values (no reading on that date) will
    remain as ``NaN``; it is the caller's responsibility to impute or drop
    those as needed.

    ``start_date`` and ``end_date`` can be used to restrict the date range.
    """
    qs = AlertData.objects.all()
    if series_ids:
        qs = qs.filter(series_id__in=series_ids)
    if start_date:
        qs = qs.filter(date__gte=start_date)
    if end_date:
        qs = qs.filter(date__lte=end_date)

    # pull into DataFrame
    df = pd.DataFrame.from_records(
        qs.values('series_id', 'date', 'value')
    )
    if df.empty:
        return pd.DataFrame()

    df['date'] = pd.to_datetime(df['date'])
    pivot = df.pivot(index='date', columns='series_id', values='value')
    pivot.sort_index(inplace=True)
    pivot.columns = pivot.columns.astype(int)  # make sure series_id ints
    return pivot
