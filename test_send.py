from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
import time

def mock_send(app, email, company, designation, subject, name, resume, global_data):
    print(f"[{datetime.now()}] Sending email to {email}")

scheduler = BackgroundScheduler()
scheduler.start()

dt_str = "2026-08-14T11:22"
run_dt = datetime.fromisoformat(dt_str)

print(f"[{datetime.now()}] Current time")
print(f"[{datetime.now()}] Scheduling for {run_dt}")

scheduler.add_job(
    mock_send,
    trigger='date',
    run_date=run_dt,
    args=["app_mock", "test@test.com", "comp", "desig", "subj", "name", None, {}]
)

time.sleep(5)
scheduler.shutdown()
print(f"[{datetime.now()}] Shutdown")
