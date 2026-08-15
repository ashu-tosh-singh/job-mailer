from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import time

def my_job():
    print(f"Job executed at {datetime.now()}")

scheduler = BackgroundScheduler()
scheduler.start()

dt_str = "2026-08-14T11:20"
run_dt = datetime.fromisoformat(dt_str)

print(f"Current time: {datetime.now()}")
print(f"Scheduling job for: {run_dt}")

scheduler.add_job(my_job, 'date', run_date=run_dt)

for i in range(5):
    time.sleep(1)
    print("sleeping...")
scheduler.shutdown()
