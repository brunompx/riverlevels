import os
import sys
import django
from django.conf import settings

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'riverlevels.settings')
if not settings.configured:
    django.setup()

from datetime import datetime, timedelta
import json
from levels.models import AlertData
import warnings
from dataUpdater import alerta_api_client
from django.db.models import Max


def update_alert_data():
    today = datetime.now().date()
    one_year_ago = today - timedelta(days=365)

    json_content = read_alert_series()
    data = json_content['data']
    for i in data:
        series_id = i['seriesId']
        max_date = AlertData.objects.filter(series_id=series_id).aggregate(Max('date'))['date__max']
        if max_date:
            timeStart = (max_date + timedelta(days=1)).strftime('%Y-%m-%dT00:00:00.000Z')
            timeEnd = today.strftime('%Y-%m-%dT00:00:00.000Z')
        else:
            timeStart = one_year_ago.strftime('%Y-%m-%dT00:00:00.000Z')
            timeEnd = today.strftime('%Y-%m-%dT00:00:00.000Z')

        response = alerta_api_client.call_api(series_id, timeStart, timeEnd)
        resp_json = response.json()

        resp_header = resp_json['responseHeader']
        resp_data = resp_json['data']

        for o in resp_data:
            date = convert_date(o['timeend'][:-9])
            alert_data, created = AlertData.objects.update_or_create(
                series_id=resp_header['seriesId'],
                date=date,
                defaults={'value': o['valor'], 'headers': resp_header}
            )
            if created:
                print(f"Saved new data for series {series_id} on {date}")
            else:
                print(f"Updated data for series {series_id} on {date}")


def convert_date(strD: str) -> datetime:
    return datetime.strptime(str(strD), "%Y-%m-%d").date()

def read_alert_series():
    with open(os.path.join(sys.path[0]+'/dataUpdater', 'alerta_series.json'), 'r') as f:
        return json.load(f)


def main():
    if not sys.warnoptions:
        warnings.simplefilter("ignore")
    update_alert_data()

if __name__ == '__main__':
    main()