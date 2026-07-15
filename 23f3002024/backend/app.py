from flask import Flask
from flask_cors import CORS
from celery import Celery
import os

from extensions import db, jwt, mail   # ← import from extensions, not defined here


def make_celery(app):
    celery = Celery(
        app.import_name,
        broker=app.config["broker_url"],
        backend=app.config["result_backend"],
        include=["tasks"],
    )
    celery.conf.update(app.config)

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "placement-portal-secret-2024"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///placement.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = "jwt-secret-placement-2024-secure-minimum-length-key"
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 86400

    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 587
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USE_SSL"] = False
    app.config["MAIL_DEBUG"] = True
    app.config["MAIL_USERNAME"] = "akritikushwaha2712@gmail.com"
    app.config["MAIL_PASSWORD"] = "bjiwuahokbtfpygw"
    app.config["MAIL_DEFAULT_SENDER"] = "akritikushwaha2712@gmail.com"


    app.config["broker_url"] = "redis://localhost:6379/0"
    app.config["result_backend"] = "redis://localhost:6379/0"
    app.config["REDIS_URL"] = "redis://localhost:6379/0"

    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, origins="*")

    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.company import company_bp
    from routes.student import student_bp
    from routes.drives import drives_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(company_bp, url_prefix="/api/company")
    app.register_blueprint(student_bp, url_prefix="/api/student")
    app.register_blueprint(drives_bp, url_prefix="/api/drives")

    with app.app_context():
        db.create_all()
        seed_admin()

    return app


def seed_admin():
    from models.user import User
    existing = User.query.filter_by(role="admin").first()
    if not existing:
        admin = User(name="Admin", email="admin@institute.com", role="admin", is_active=True)
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin created: admin@institute.com / admin123")


app = create_app()
celery = make_celery(app)


# ─── Test endpoints (run synchronously, no Celery queue) ───────────────────────
from flask import request as flask_request, jsonify as flask_jsonify
from flask_mail import Message
from datetime import datetime, timedelta


@app.route("/api/test-seed-data", methods=["GET"])
def test_seed_data():
    """Create dummy data for testing. Usage: /api/test-seed-data?email=your@gmail.com"""
    from models.user import User
    from models.student import Student
    from models.company import Company
    from models.drive import PlacementDrive
    from models.application import Application

    email = flask_request.args.get("email", app.config["MAIL_DEFAULT_SENDER"])
    results = []

    # 1. Create student user (or reuse)
    student_user = User.query.filter_by(email=email, role="student").first()
    if not student_user:
        student_user = User(name="Test Student", email=email, role="student", is_active=True)
        student_user.set_password("test123")
        db.session.add(student_user)
        db.session.flush()
        results.append(f"Created student user: {email}")
    else:
        results.append(f"Student user already exists: {email}")

    # 2. Create student profile
    student = Student.query.filter_by(user_id=student_user.id).first()
    if not student:
        student = Student(
            user_id=student_user.id, roll_number="TEST001",
            branch="CSE", year=4, cgpa=8.5, phone="9999999999",
            skills="Python, Flask", bio="Test student for mail testing"
        )
        db.session.add(student)
        db.session.flush()
        results.append("Created student profile")
    else:
        results.append("Student profile already exists")

    # 3. Create company user + profile
    company_user = User.query.filter_by(email="testcompany@test.com", role="company").first()
    if not company_user:
        company_user = User(name="Test Corp HR", email="testcompany@test.com", role="company", is_active=True)
        company_user.set_password("test123")
        db.session.add(company_user)
        db.session.flush()
    company = Company.query.filter_by(user_id=company_user.id).first()
    if not company:
        company = Company(
            user_id=company_user.id, company_name="Test Corp",
            hr_contact="HR Manager", hr_email="testcompany@test.com",
            industry="IT", approval_status="approved"
        )
        db.session.add(company)
        db.session.flush()
        results.append("Created company: Test Corp")
    else:
        results.append("Company already exists")

    # 4. Create drive with deadline 1 day from now
    deadline = datetime.utcnow() + timedelta(days=1)
    drive = PlacementDrive.query.filter_by(company_id=company.id, job_title="Test SDE Role").first()
    if not drive:
        drive = PlacementDrive(
            company_id=company.id, job_title="Test SDE Role",
            job_description="Test drive for mail testing",
            job_location="Bangalore", salary_package="12 LPA",
            eligible_branches="CSE, IT, ECE", min_cgpa=7.0,
            eligible_years="3, 4",
            application_deadline=deadline,
            status="approved"
        )
        db.session.add(drive)
        db.session.flush()
        results.append(f"Created drive: Test SDE Role (deadline: {deadline.strftime('%d %b %Y')})")
    else:
        # Update deadline to 1 day from now so reminders trigger
        drive.application_deadline = deadline
        results.append(f"Drive already exists, updated deadline to {deadline.strftime('%d %b %Y')}")

    # 5. Create an application
    existing_app = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()
    if not existing_app:
        application = Application(student_id=student.id, drive_id=drive.id, status="applied")
        db.session.add(application)
        results.append("Created application for student on drive")
    else:
        results.append("Application already exists")

    db.session.commit()
    return flask_jsonify({"status": "success", "actions": results, "student_id": student.id}), 200


@app.route("/api/test-mail", methods=["GET"])
def test_mail():
    """Simple mail test. Usage: /api/test-mail?to=your@gmail.com"""
    to = flask_request.args.get("to", app.config["MAIL_DEFAULT_SENDER"])
    try:
        msg = Message(
            subject="Test Mail from Placement Portal",
            recipients=[to],
            body="If you received this, your mail configuration is working correctly!",
        )
        mail.send(msg)
        return flask_jsonify({"status": "success", "message": f"Test email sent to {to}"}), 200
    except Exception as e:
        return flask_jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/test-export-csv", methods=["GET"])
def test_export_csv():
    """Generate CSV and email it with attachment. Usage: /api/test-export-csv?student_id=1"""
    import csv as csv_mod
    import io as io_mod
    from models.student import Student
    from models.application import Application

    student_id = flask_request.args.get("student_id", 1, type=int)
    student = Student.query.get(student_id)
    if not student:
        return flask_jsonify({"status": "error", "message": f"Student {student_id} not found"}), 404

    applications = Application.query.filter_by(student_id=student_id).all()

    # Generate CSV
    output = io_mod.StringIO()
    writer = csv_mod.writer(output)
    writer.writerow(["Application ID", "Company Name", "Drive Title", "Status", "Applied At", "Updated At"])
    for a in applications:
        writer.writerow([
            a.id,
            a.drive.company.company_name if a.drive and a.drive.company else "N/A",
            a.drive.job_title if a.drive else "N/A",
            a.status,
            a.applied_at.strftime("%Y-%m-%d") if a.applied_at else "N/A",
            a.updated_at.strftime("%Y-%m-%d") if a.updated_at else "N/A",
        ])
    csv_content = output.getvalue()
    filename = f"applications_student_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    # Send email with CSV attached
    user_email = student.user.email if student.user else app.config["MAIL_DEFAULT_SENDER"]
    try:
        msg = Message(
            subject="Your Application Export is Ready",
            recipients=[user_email],
            body=f"Hi {student.user.name if student.user else 'Student'},\n\n"
                 f"Your application history export is attached.\n"
                 f"Total applications: {len(applications)}\n\nPlacement Portal",
        )
        msg.attach(filename, "text/csv", csv_content)
        mail.send(msg)
        return flask_jsonify({
            "status": "done",
            "message": f"CSV with {len(applications)} applications sent to {user_email}",
            "filename": filename
        }), 200
    except Exception as e:
        return flask_jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/test-deadline-reminders", methods=["GET"])
def test_deadline_reminders():
    """Run deadline reminders synchronously. Usage: /api/test-deadline-reminders"""
    from tasks import send_deadline_reminders
    try:
        send_deadline_reminders()  # direct call, no .delay()
        return flask_jsonify({"status": "done", "message": "Deadline reminders executed. Check inbox for emails."}), 200
    except Exception as e:
        return flask_jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/test-monthly-report", methods=["GET"])
def test_monthly_report():
    """Run monthly report synchronously. Usage: /api/test-monthly-report?to=your@gmail.com"""
    from models.user import User
    from models.drive import PlacementDrive
    from models.application import Application
    from models.student import Student
    from models.company import Company

    to = flask_request.args.get("to", app.config["MAIL_DEFAULT_SENDER"])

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
            recipients=[to],
            html=html_body,
        )
        mail.send(msg)
        return flask_jsonify({"status": "done", "message": f"Monthly report sent to {to}"}), 200
    except Exception as e:
        return flask_jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)