# 🚀 Job Application Mailer

A clean, automated web-based tool to send personalized job application emails to multiple recruiters with dynamic inputs.

Built using **Flask + SMTP**, this tool helps streamline job applications with a professional email format, attachments, and real-time feedback UI.

---

## ✨ Features

- 📧 Send emails to multiple recruiters at once
- 🧠 Dynamic fields per application:
  - Recruiter Email
  - Company Name
  - Role / Designation
  - Subject
  - Recruiter Name (optional)
- 📎 Automatic resume attachment
- 🎨 Premium UI/UX with:
  - Toast notifications
  - Progress bar
  - Row-level status (sent / failed)
- ⚡ Concurrent email sending using ThreadPoolExecutor
- 🔗 Clickable LinkedIn profile in email
- 🧾 HTML + Plain text email support

---

## 🛠 Tech Stack

- **Backend:** Flask (Python)
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **Email Protocol:** SMTP (Gmail)
- **Concurrency:** ThreadPoolExecutor

---

## 📌 Why Gmail SMTP + Outlook Email?

This project uses a hybrid email setup:

| Purpose | Service |
|--------|--------|
| Email Sending | Gmail SMTP |
| Sender Identity | Outlook |

### 🤔 Why not Outlook SMTP?

Outlook SMTP:
- Restrictive for automation
- Often blocks programmatic access
- Requires complex authentication (OAuth)

### ✅ Why Gmail SMTP?

Gmail SMTP:
- More reliable and stable
- Easy setup with App Passwords
- Less restrictive for automated scripts

### 🎯 Final Result

- Emails are sent via Gmail SMTP
- But appear as sent from your Outlook email
- Replies go directly to your Outlook inbox

👉 This ensures both **reliability** and **professional identity**

---

## 📂 Project Structure

job-mailer/
│
├── app.py
├── templates/
│ └── index.html
├── resume.pdf
├── .env
└── requirements.txt


---

## ⚙️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/job-mailer.git
cd job-mailer

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate

### 3. Install dependencies

```bash
pip install -r requirements.txt

### 4. Configure environment variables

Create a .env file:

GMAIL_EMAIL=your_smtp_gmail@gmail.com
GMAIL_APP_PASSWORD=your_app_password
OUTLOOK_EMAIL=your_outlook_email@outlook.com
PHONE=your_phone_number
LINKEDIN=https://linkedin.com/in/yourprofile

### 🔐 Gmail Setup (Important)
Enable 2-Step Verification
Generate an App Password
Use that password in .env

### 5. Add your resume

Place your resume in project root:

resume.pdf

### 6. Run the application

python app.py

---

### Open in browser:

http://127.0.0.1:5000

---

### 🧪 Usage
Add recruiter details:
Email
Company
Role
Subject
Name (optional)

---

### Click Send Emails
Track:
Progress bar
Per-row status
Success/failure toast

---

### ⚠️ Important Notes
Avoid sending too many emails at once
Recommended: less than 50 emails per session
Always test using your own email first
Gmail may temporarily block activity if abused

---

### 🚀 Future Improvements
CSV bulk upload (mass applications)
Email tracking system (mini ATS)
Retry mechanism for failed emails
Background job queue (Redis / Celery)
Deployment support (Docker / Cloud)

---

### 👨‍💻 Author

Ashutosh Singh
DevOps Engineer

---

### ⭐ Final Thoughts

This project demonstrates:

Real-world automation
Practical DevOps thinking
Clean UI + backend integration

Built to solve a real problem efficiently.

---

If you want to make it even stronger for GitHub:
👉 next step is adding **screenshots + demo GIF** (that really boosts impact).