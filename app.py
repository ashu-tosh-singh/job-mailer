from flask import Flask, render_template, request, jsonify
from email.message import EmailMessage
import smtplib
import ssl
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

app = Flask(__name__)

GMAIL_EMAIL    = os.getenv("GMAIL_EMAIL")
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
OUTLOOK_EMAIL  = os.getenv("OUTLOOK_EMAIL")
PHONE          = os.getenv("PHONE")
LINKEDIN       = os.getenv("LINKEDIN")

RESUME_PATH    = "resume.pdf"
RESUME_FILENAME = "Ashutosh_Singh_Resume.pdf"


def load_resume() -> Optional[bytes]:
    """Load resume once at startup (or per-request fallback)."""
    try:
        with open(RESUME_PATH, "rb") as f:
            return f.read()
    except FileNotFoundError:
        print(f"⚠️  Resume not found at '{RESUME_PATH}'")
        return None


def build_message(to_email: str, company: str, designation: str,
                  subject: str, name: str, resume_data: Optional[bytes]) -> EmailMessage:
    salutation = name.strip() if name and name.strip() else "Hiring Team"

    plain_body = f"""Dear {salutation},

I am writing to apply for the {designation} position at {company}.

I have 2 years and 7 months of experience in DevOps, along with 3 months of internship experience.

Please find my resume attached.

Regards,
Ashutosh Singh
{PHONE}
{LINKEDIN}
"""

    html_body = f"""
<html>
  <body style="font-family:Arial,sans-serif;line-height:1.7;color:#1a202c;max-width:600px">
    <p>Dear {salutation},</p>
    <p>
      I am writing to apply for the <strong>{designation}</strong> position at <strong>{company}</strong>.
    </p>
    <p>
      I have 2 years and 7 months of hands-on DevOps experience, plus 3 months of internship experience.
      My core skills include AWS, Kubernetes, Docker, CI/CD pipelines, Terraform, Linux administration,
      and monitoring stacks (Prometheus &amp; Grafana).
    </p>
    <p>
      I am genuinely excited about this opportunity and would love to contribute to building
      scalable, reliable systems at {company}.
    </p>
    <p>Please find my resume attached for your review.</p>
    <p>
      Best regards,<br/>
      <strong>Ashutosh Singh</strong><br/>
      {PHONE}<br/>
      <a href="{LINKEDIN}">LinkedIn</a>
    </p>
  </body>
</html>
"""

    em = EmailMessage()
    em["From"] = f"Ashutosh Singh | DevOps Engineer <{OUTLOOK_EMAIL}>"
    em["To"]       = to_email
    em["Subject"]  = subject
    em["Reply-To"] = OUTLOOK_EMAIL
    em.set_content(plain_body)
    em.add_alternative(html_body, subtype="html")

    if resume_data:
        em.add_attachment(
            resume_data,
            maintype="application",
            subtype="octet-stream",
            filename=RESUME_FILENAME,
        )

    return em


def send_one(to_email: str, company: str, designation: str,
             subject: str, name: str, resume_data: Optional[bytes]) -> dict:
    """Send a single email. Returns a result dict."""
    try:
        em = build_message(to_email, company, designation, subject, name, resume_data)
        context = ssl.create_default_context()

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(GMAIL_EMAIL, GMAIL_PASSWORD)
            smtp.send_message(em)

        print(f"✅  Sent → {to_email}")
        return {"email": to_email, "success": True}

    except Exception as e:
        print(f"❌  Failed → {to_email}: {e}")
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

        resume_data = load_resume()

        jobs = [
            (email, company, designation, subject, name)
            for email, company, designation, subject, name
            in zip(emails, companies, designations, subjects, names)
            if email and company and designation and subject
        ]

        results_map: dict[str, dict] = {}

        # Send all emails concurrently (max 5 workers to avoid rate limits)
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_job = {
                executor.submit(send_one, *job, resume_data): job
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
