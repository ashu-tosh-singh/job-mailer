from flask import Flask, render_template, request, jsonify
from email.message import EmailMessage
import smtplib
import ssl
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
from typing import Optional
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

load_dotenv()

app = Flask(__name__)
scheduler = BackgroundScheduler()
scheduler.start()

GMAIL_EMAIL    = os.getenv("GMAIL_EMAIL")
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
SENDER_NAME    = os.getenv("SENDER_NAME", "Ashutosh Singh")
PHONE          = os.getenv("PHONE")
LINKEDIN       = os.getenv("LINKEDIN")

RESUME_FILENAME = "Ashutosh_Singh_Resume.pdf"


def load_resume() -> Optional[bytes]:
    """Load resume once at startup (or per-request fallback)."""
    try:
        with open("resume.pdf", "rb") as f:
            return f.read()
    except FileNotFoundError:
        print(f"⚠️  Resume not found at '{RESUME_PATH}'")
        return None


def build_message(app_instance, to_email: str, company: str, designation: str,
                  subject: str, name: str, resume_data: Optional[bytes], global_data: dict) -> EmailMessage:
    salutation = name.strip() if name and name.strip() else "Hiring Team"
    
    # We use the current flask app context to render the templates
    with app_instance.app_context():
        plain_body = render_template(
            "email_body.txt",
            salutation=salutation,
            designation=designation,
            company=company,
            experience=global_data.get("experience", ""),
            current_company=global_data.get("current_company", ""),
            current_ctc=global_data.get("current_ctc", ""),
            expected_ctc=global_data.get("expected_ctc", ""),
            notice_period=global_data.get("notice_period", ""),
            current_location=global_data.get("current_location", ""),
            sender_name=SENDER_NAME,
            phone=PHONE,
            linkedin=LINKEDIN
        )

        html_body = render_template(
            "email_body.html",
            salutation=salutation,
            designation=designation,
            company=company,
            experience=global_data.get("experience", ""),
            current_company=global_data.get("current_company", ""),
            current_ctc=global_data.get("current_ctc", ""),
            expected_ctc=global_data.get("expected_ctc", ""),
            notice_period=global_data.get("notice_period", ""),
            current_location=global_data.get("current_location", ""),
            sender_name=SENDER_NAME,
            phone=PHONE,
            linkedin=LINKEDIN
        )

    em = EmailMessage()
    em["From"] = f"{SENDER_NAME} | DevOps Engineer <{GMAIL_EMAIL}>"
    em["To"]       = to_email
    em["Subject"]  = subject
    em["Reply-To"] = GMAIL_EMAIL
    em.set_content(plain_body)
    em.add_alternative(html_body, subtype="html")

    if resume_data:
        em.add_attachment(
            resume_data,
            maintype="application",
            subtype="pdf",
            filename=RESUME_FILENAME,
        )

    return em


def send_one(app_instance, to_email: str, company: str, designation: str,
             subject: str, name: str, resume_data: Optional[bytes], global_data: dict) -> dict:
    """Send a single email. Returns a result dict."""
    try:
        em = build_message(app_instance, to_email, company, designation, subject, name, resume_data, global_data)
        context = ssl.create_default_context()

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(GMAIL_EMAIL, GMAIL_PASSWORD)
            smtp.send_message(em)

        print(f"✅  Sent → {to_email}", flush=True)
        return {"email": to_email, "success": True}

    except Exception as e:
        print(f"❌  Failed → {to_email}: {e}", flush=True)
        return {"email": to_email, "success": False, "error": str(e)}


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        emails       = request.form.getlist("emails[]")
        companies    = request.form.getlist("companies[]")
        designations = request.form.getlist("designations[]")
        subjects     = request.form.getlist("subjects[]")
        names        = request.form.getlist("names[]")

        # Pad names list in case fewer values were sent
        while len(names) < len(emails):
            names.append("")

        # Read global fields
        global_data = {
            "experience": request.form.get("experience", "3+ Years"),
            "current_company": request.form.get("current_company", "Knidal Inc."),
            "current_ctc": request.form.get("current_ctc", "7.3 LPA"),
            "expected_ctc": request.form.get("expected_ctc", "12 LPA"),
            "notice_period": request.form.get("notice_period", "15 Days"),
            "current_location": request.form.get("current_location", "Bengaluru"),
        }

        # Read resume if uploaded
        resume_data = None
        if "resume" in request.files:
            file = request.files["resume"]
            if file.filename != "":
                resume_data = file.read()
                
        # Fallback to local resume.pdf if not uploaded
        if not resume_data:
            try:
                with open("resume.pdf", "rb") as f:
                    resume_data = f.read()
            except FileNotFoundError:
                print("⚠️  Resume not found locally and not uploaded.")

        jobs = [
            (email, company, designation, subject, name)
            for email, company, designation, subject, name
            in zip(emails, companies, designations, subjects, names)
            if email and company and designation and subject
        ]
        schedule_time_str = request.form.get("schedule_time")
        print(f"Received schedule_time_str: {repr(schedule_time_str)}", flush=True)
        if schedule_time_str:
            try:
                schedule_dt = datetime.fromisoformat(schedule_time_str)
                for job in jobs:
                    scheduler.add_job(
                        send_one,
                        trigger='date',
                        run_date=schedule_dt,
                        args=[app, *job, resume_data, global_data]
                    )
                
                ordered_results = [{"email": email, "success": True, "status": "scheduled"} for email, *_ in jobs]
                return jsonify({
                    "message": f"✅ {len(jobs)} email(s) successfully scheduled for {schedule_time_str.replace('T', ' ')}!",
                    "results": ordered_results
                })
            except ValueError as e:
                return jsonify({"message": f"❌ Invalid schedule time format: {e}", "results": []})

        results_map: dict[str, dict] = {}

        # Send all emails concurrently (max 5 workers to avoid rate limits)
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_job = {
                executor.submit(send_one, app, *job, resume_data, global_data): job
                for job in jobs
            }
            for future in as_completed(future_to_job):
                result = future.result()
                results_map[result["email"]] = result

        # Preserve original order for the frontend
        ordered_results = [results_map.get(email, {"email": email, "success": False})
                           for email, *_ in jobs]

        sent_count   = sum(1 for r in ordered_results if r["success"])
        failed_count = len(ordered_results) - sent_count

        if failed_count == 0:
            message = f"✅ All {sent_count} email(s) sent successfully!"
        elif sent_count == 0:
            message = f"❌ All {failed_count} email(s) failed to send."
        else:
            message = f"⚠️ {sent_count} sent, {failed_count} failed."

        return jsonify({"message": message, "results": ordered_results})

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
