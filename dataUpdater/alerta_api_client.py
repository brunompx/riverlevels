import requests
from datetime import datetime

base_api = 'https://alerta.ina.gob.ar/pub/datos/datos'

def call_api(seriesId, timeStart, timeEnd):
    return requests.get(base_api + build_params(seriesId, timeStart, timeEnd))

def build_params(seriesId, timeStart, timeEnd):
    parameters = {
        'seriesId': seriesId,
        'timeStart': timeStart,
        'timeEnd': timeEnd
    }
    param_str = ''
    for k, v in parameters.items():
        param_str += '&'
        param_str += k
        param_str += '='
        param_str += str(v)
    return param_str