from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from dataUpdater import updater

def start():
    from dataUpdater import alerta_updater
    scheduler = BackgroundScheduler()
    scheduler.add_job(updater.update_data, 'interval', days=1)
    scheduler.add_job(alerta_updater.update_alert_data, 'interval', days=1)
    scheduler.start()