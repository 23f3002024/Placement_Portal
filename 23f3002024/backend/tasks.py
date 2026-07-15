import csv
import io
import os
from datetime import datetime
from celery.schedules import crontab
from app import celery
from flask_mail import Message
from extensions import db, mail



# ─── Async Task: Export student applications as CSV ───────────────────────────

@celery.task(bind=True)
def export_applications_csv(self, student_id):
    from models.student import Student
    from models.application import Application

    student = Student.query.get(student_id)
    if not student:
        return {"error": "Student not found"}

    applications = Application.query.filter_by(student_id=student_id).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Application ID", "Company Name", "Drive Title", "Status", "Applied At", "Updated At"])

    for app in applications:
        writer.writerow([
            app.id,
            app.drive.company.company_name if app.drive and app.drive.company else "N/A",
            app.drive.job_title if app.drive else "N/A",
            app.status,
            app.applied_at.strftime("%Y-%m-%d"),
            app.updated_at.strftime("%Y-%m-%d"),
        ])

    csv_content = output.getvalue()
    export_dir = os.path.join(os.path.dirname(__file__), "exports")
    os.makedirs(export_dir, exist_ok=True)
    filename = f"applications_student_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(export_dir, filename)

    with open(filepath, "w") as f:
        f.write(csv_content)

    # send mail with CSV attached
    user_email = student.user.email if student.user else None
    if user_email:
        try:
            msg = Message(
                subject="Your Application Export is Ready",
                recipients=[user_email],
                body=f"Hi {student.user.name},\n\nYour application history export is attached.\n\n"
                     f"File: {filename}\n\nPlacement Portal",
            )
            msg.attach(filename, "text/csv", csv_content)
            mail.send(msg)
        except Exception as e:
            print(f"Failed to send export email: {e}")

    return {"status": "done", "filename": filename}


# ─── Scheduled Job: Daily deadline reminders ──────────────────────────────────

@celery.task
def send_deadline_reminders():
    from models.drive import PlacementDrive
    from models.student import Student
    from models.application import Application
    from models.user import User

    today = datetime.utcnow().date()
    upcoming = PlacementDrive.query.filter_by(status="approved").all()

    for drive in upcoming:
        if not drive.application_deadline:
            continue
        days_left = (drive.application_deadline.date() - today).days
        if days_left not in [1, 3, 7]:
            continue

        # find students who haven't applied yet
        applied_ids = [a.student_id for a in Application.query.filter_by(drive_id=drive.id).all()]
        students = Student.query.filter(Student.id.notin_(applied_ids), Student.is_blacklisted == False).all()

        for student in students:
            if not student.user or not student.user.email:
                continue
            try:
                msg = Message(
                    subject=f"Reminder: {drive.job_title} closes in {days_left} day(s)",
                    recipients=[student.user.email],
                    body=(
                        f"Hi {student.user.name},\n\n"
                        f"The placement drive for '{drive.job_title}' at {drive.company.company_name} "
                        f"closes in {days_left} day(s) on {drive.application_deadline.strftime('%d %b %Y')}.\n\n"
                        f"Log in to apply now.\n\nPlacement Portal"
                    ),
                )
                mail.send(msg)
            except Exception as e:
                print(f"Reminder email failed for {student.user.email}: {e}")


# ─── Scheduled Job: Monthly activity report to admin ──────────────────────────

@celery.task
def send_monthly_report():
    from models.user import User
    from models.drive import PlacementDrive
    from models.application import Application
    from models.student import Student
    from models.company import Company
    from sqlalchemy import func

    admin = User.query.filter_by(role="admin").first()
    if not admin:
        return

    total_drives = PlacementDrive.query.count()
    total_apps = Application.query.count()
    total_selected = Application.query.filter_by(status="selected").count()
    total_students = Student.query.count()
    total_companies = Company.query.filter_by(approval_status="approved").count()

    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2>Monthly Placement Activity Report</h2>
        <p>Generated on: {datetime.now().strftime('%d %B %Y')}</p>
        <hr>
        <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse;">
            <tr style="background:#f0f0f0"><th>Metric</th><th>Count</th></tr>
            <tr><td>Total Students</td><td>{total_students}</td></tr>
            <tr><td>Approved Companies</td><td>{total_companies}</td></tr>
            <tr><td>Total Drives</td><td>{total_drives}</td></tr>
            <tr><td>Total Applications</td><td>{total_apps}</td></tr>
            <tr><td>Students Selected</td><td>{total_selected}</td></tr>
        </table>
        <br>
        <p>This is an automated report from the Placement Portal.</p>
    </body>
    </html>
    """

    try:
        msg = Message(
            subject=f"Monthly Placement Report - {datetime.now().strftime('%B %Y')}",
            recipients=[admin.email],
            html=html_body,
        )
        mail.send(msg)
    except Exception as e:
        print(f"Monthly report email failed: {e}")


# ─── Celery Beat Schedule ──────────────────────────────────────────────────────

celery.conf.beat_schedule = {
    "daily-deadline-reminders": {
        "task": "tasks.send_deadline_reminders",
        "schedule": crontab(hour=8, minute=0),  # every day at 8am
    },
    "monthly-activity-report": {
        "task": "tasks.send_monthly_report",
        "schedule": crontab(hour=9, minute=0, day_of_month=1),  # 1st of every month
    },
}
celery.conf.timezone = "UTC"