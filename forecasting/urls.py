from django.urls import path

from forecasting import views

urlpatterns = [
    path('forecast/<int:series_id>/', views.forecast_view, name='forecast'),
]
