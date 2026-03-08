from django.db import models


class Forecast(models.Model):
    series_id = models.IntegerField()
    forecast_date = models.DateField()  # the date on which the forecast was made (i.e. last known observation)
    horizon = models.IntegerField()     # days ahead: 1, 2, ..., 10
    predicted = models.DecimalField(max_digits=10, decimal_places=4)
    create_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('series_id', 'forecast_date', 'horizon')
