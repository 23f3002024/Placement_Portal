from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from models.user import User
from models.company import Company
from models.drive import PlacementDrive
from models.application import Application
from models.student import Student
from functools import wraps

company_bp = Blueprint("company", __name__)


def company_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != "company":
            return jsonify({"message": "Company access required"}), 403
        company = Company.query.filter_by(user_id=user_id).first()
        if not company:
            return jsonify({"message": "Company profile not found"}), 404
        if company.is_blacklisted:
            return jsonify({"message": "Your company is blacklisted"}), 403
        return fn(*args, company=company, **kwargs)
    return wrapper


@company_bp.route("/profile", methods=["GET"])
@company_required
def get_profile(company):
    return jsonify(company.to_dict()), 200


@company_bp.route("/profile", methods=["PUT"])
@company_required
def update_profile(company):
    data = request.get_json()
    updatable = ["hr_contact", "hr_email", "phone", "website", "industry", "description"]
    for field in updatable:
        if field in data:
            setattr(company, field, data[field])
    db.session.commit()
    return jsonify({"message": "Profile updated", "company": company.to_dict()}), 200


@company_bp.route("/dashboard", methods=["GET"])
@company_required
def dashboard(company):
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    drive_data = []
    for drive in drives:
        d = drive.to_dict()
        d["applicant_count"] = Application.query.filter_by(drive_id=drive.id).count()
        drive_data.append(d)

    return jsonify({
        "company": company.to_dict(),
        "drives": drive_data,
        "total_drives": len(drives),
        "approved_drives": sum(1 for d in drives if d.status == "approved"),
    }), 200


# --- Placement Drives ---

@company_bp.route("/drives", methods=["POST"])
@company_required
def create_drive(company):
    if company.approval_status != "approved":
        return jsonify({"message": "Your company must be approved by admin before creating drives"}), 403

    data = request.get_json()
    if not data.get("job_title"):
        return jsonify({"message": "Job title is required"}), 400

    from datetime import datetime
    deadline = None
    interview_date = None
    if data.get("application_deadline"):
        try:
            deadline = datetime.fromisoformat(data["application_deadline"])
        except ValueError:
            return jsonify({"message": "Invalid deadline format. Use ISO format."}), 400
    if data.get("interview_date"):
        try:
            interview_date = datetime.fromisoformat(data["interview_date"])
        except ValueError:
            pass

    drive = PlacementDrive(
        company_id=company.id,
        job_title=data["job_title"],
        job_description=data.get("job_description"),
        job_location=data.get("job_location"),
        salary_package=data.get("salary_package"),
        eligible_branches=data.get("eligible_branches"),
        min_cgpa=data.get("min_cgpa", 0.0),
        eligible_years=data.get("eligible_years"),
        application_deadline=deadline,
        interview_date=interview_date,
        status="pending",
    )
    db.session.add(drive)
    db.session.commit()
    return jsonify({"message": "Drive created. Pending admin approval.", "drive": drive.to_dict()}), 201


@company_bp.route("/drives", methods=["GET"])
@company_required
def list_drives(company):
    drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(PlacementDrive.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drives]), 200


@company_bp.route("/drives/<int:drive_id>", methods=["PUT"])
@company_required
def update_drive(company, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"message": "Drive not found"}), 404

    # only editable if still pending
    if drive.status == "approved":
        return jsonify({"message": "Cannot edit an approved drive"}), 400

    data = request.get_json()
    fields = ["job_title", "job_description", "job_location", "salary_package",
              "eligible_branches", "min_cgpa", "eligible_years"]
    for field in fields:
        if field in data:
            setattr(drive, field, data[field])
    db.session.commit()
    return jsonify({"message": "Drive updated", "drive": drive.to_dict()}), 200


@company_bp.route("/drives/<int:drive_id>/close", methods=["PUT"])
@company_required
def close_drive(company, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"message": "Drive not found"}), 404
    drive.status = "closed"
    db.session.commit()
    return jsonify({"message": "Drive closed"}), 200


# --- Applications ---

@company_bp.route("/drives/<int:drive_id>/applications", methods=["GET"])
@company_required
def view_applications(company, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"message": "Drive not found"}), 404

    status_filter = request.args.get("status", "")
    query = Application.query.filter_by(drive_id=drive_id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    applications = query.all()

    result = []
    for app in applications:
        app_dict = app.to_dict()
        # attach student details
        if app.student:
            app_dict["student"] = app.student.to_dict()
        result.append(app_dict)

    return jsonify(result), 200


@company_bp.route("/applications/<int:app_id>/status", methods=["PUT"])
@company_required
def update_application_status(company, app_id):
    application = Application.query.get_or_404(app_id)

    # make sure this application is for one of our drives
    drive = PlacementDrive.query.filter_by(id=application.drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"message": "Unauthorized"}), 403

    data = request.get_json()
    allowed_statuses = ["applied", "shortlisted", "selected", "rejected"]
    new_status = data.get("status")
    if new_status not in allowed_statuses:
        return jsonify({"message": f"Status must be one of: {', '.join(allowed_statuses)}"}), 400

    application.status = new_status
    db.session.commit()
    return jsonify({"message": "Status updated", "application": application.to_dict()}), 200


@company_bp.route("/resume/<int:student_id>", methods=["GET"])
@company_required
def download_resume(company, student_id):
    """Allow company to download a student's resume if they applied to one of the company's drives."""
    import os
    from flask import current_app

    student = Student.query.get_or_404(student_id)

    # verify student applied to at least one of this company's drives
    has_application = Application.query.join(PlacementDrive).filter(
        Application.student_id == student_id,
        PlacementDrive.company_id == company.id
    ).first()

    if not has_application:
        return jsonify({"message": "Unauthorized"}), 403

    if not student.resume_filename:
        return jsonify({"message": "No resume uploaded"}), 404

    upload_dir = os.path.join(current_app.root_path, "uploads", "resumes")
    filepath = os.path.join(upload_dir, student.resume_filename)

    if not os.path.exists(filepath):
        return jsonify({"message": "Resume file not found"}), 404

    return send_file(filepath, as_attachment=True, download_name=student.resume_filename)