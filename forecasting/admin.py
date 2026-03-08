from django.contrib import admin
from forecasting.models import Forecast


@admin.register(Forecast)
class ForecastAdmin(admin.ModelAdmin):
    list_display = ('series_id', 'forecast_date', 'horizon', 'predicted', 'create_date')
    list_filter = ('series_id', 'horizon')
    ordering = ('-forecast_date',)
