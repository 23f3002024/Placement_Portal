import os
import csv
import io
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from extensions import db, mail
from models.user import User
from models.student import Student
from models.drive import PlacementDrive
from models.application import Application
from models.company import Company
from functools import wraps

student_bp = Blueprint("student", __name__)
ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}


def student_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != "student":
            return jsonify({"message": "Student access required"}), 403
        student = Student.query.filter_by(user_id=user_id).first()
        if not student:
            return jsonify({"message": "Student profile not found"}), 404
        if student.is_blacklisted:
            return jsonify({"message": "Your account has been blacklisted. Contact admin."}), 403
        return fn(*args, student=student, **kwargs)
    return wrapper


@student_bp.route("/profile", methods=["GET"])
@student_required
def get_profile(student):
    return jsonify(student.to_dict()), 200


@student_bp.route("/profile", methods=["PUT"])
@student_required
def update_profile(student):
    data = request.get_json()
    updatable = ["branch", "year", "cgpa", "phone", "skills", "bio", "roll_number"]
    for field in updatable:
        if field in data:
            setattr(student, field, data[field])

    # also allow name update on user
    if "name" in data:
        user = User.query.get(student.user_id)
        if user:
            user.name = data["name"]

    db.session.commit()
    return jsonify({"message": "Profile updated", "student": student.to_dict()}), 200


@student_bp.route("/resume", methods=["POST"])
@student_required
def upload_resume(student):
    if "resume" not in request.files:
        return jsonify({"message": "No file uploaded"}), 400

    file = request.files["resume"]
    if not file.filename:
        return jsonify({"message": "No file selected"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"message": "Only PDF, DOC, DOCX files allowed"}), 400

    filename = secure_filename(f"student_{student.id}_resume.{ext}")
    upload_dir = os.path.join(current_app.root_path, "uploads", "resumes")
    os.makedirs(upload_dir, exist_ok=True)
    file.save(os.path.join(upload_dir, filename))

    student.resume_filename = filename
    db.session.commit()
    return jsonify({"message": "Resume uploaded", "filename": filename}), 200


@student_bp.route("/dashboard", methods=["GET"])
@student_required
def dashboard(student):
    # approved drives the student can see
    approved_drives = PlacementDrive.query.filter_by(status="approved").count()
    my_applications = Application.query.filter_by(student_id=student.id).count()
    selected_count = Application.query.filter_by(student_id=student.id, status="selected").count()

    return jsonify({
        "student": student.to_dict(),
        "available_drives": approved_drives,
        "total_applications": my_applications,
        "selected_count": selected_count,
    }), 200


@student_bp.route("/drives", methods=["GET"])
@student_required
def list_available_drives(student):
    search = request.args.get("q", "")
    branch_filter = request.args.get("branch", "")

    query = PlacementDrive.query.filter_by(status="approved")
    if search:
        query = query.filter(
            (PlacementDrive.job_title.ilike(f"%{search}%")) |
            (PlacementDrive.job_description.ilike(f"%{search}%"))
        )

    drives = query.order_by(PlacementDrive.created_at.desc()).all()

    result = []
    for drive in drives:
        d = drive.to_dict()

        # check eligibility
        eligible = True
        reasons = []

        if drive.min_cgpa and student.cgpa and student.cgpa < drive.min_cgpa:
            eligible = False
            reasons.append(f"Minimum CGPA required: {drive.min_cgpa}")

        if drive.eligible_branches and student.branch:
            allowed = [b.strip().lower() for b in drive.eligible_branches.split(",")]
            if student.branch.lower() not in allowed:
                eligible = False
                reasons.append(f"Branch not eligible")

        if drive.eligible_years and student.year:
            allowed_years = [y.strip() for y in drive.eligible_years.split(",")]
            if str(student.year) not in allowed_years:
                eligible = False
                reasons.append(f"Year not eligible")

        # check if already applied
        existing = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()

        d["is_eligible"] = eligible
        d["eligibility_issues"] = reasons
        d["already_applied"] = existing is not None
        d["application_status"] = existing.status if existing else None
        result.append(d)

    return jsonify(result), 200


@student_bp.route("/apply/<int:drive_id>", methods=["POST"])
@student_required
def apply_for_drive(student, drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.status != "approved":
        return jsonify({"message": "This drive is not open for applications"}), 400

    # check deadline
    if drive.application_deadline and datetime.utcnow() > drive.application_deadline:
        return jsonify({"message": "Application deadline has passed"}), 400

    # duplicate check
    existing = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
    if existing:
        return jsonify({"message": "You have already applied to this drive"}), 409

    # eligibility checks
    if drive.min_cgpa and student.cgpa and student.cgpa < drive.min_cgpa:
        return jsonify({"message": f"You don't meet the minimum CGPA requirement of {drive.min_cgpa}"}), 403

    if drive.eligible_branches and student.branch:
        allowed = [b.strip().lower() for b in drive.eligible_branches.split(",")]
        if student.branch.lower() not in allowed:
            return jsonify({"message": "Your branch is not eligible for this drive"}), 403

    data = request.get_json() or {}
    application = Application(
        student_id=student.id,
        drive_id=drive_id,
        cover_note=data.get("cover_note"),
        status="applied",
    )
    db.session.add(application)
    db.session.commit()
    return jsonify({"message": "Application submitted successfully", "application": application.to_dict()}), 201


@student_bp.route("/applications", methods=["GET"])
@student_required
def my_applications(student):
    apps = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
    return jsonify([a.to_dict() for a in apps]), 200


@student_bp.route("/history", methods=["GET"])
@student_required
def placement_history(student):
    # show only selected or rejected - the concluded ones
    apps = Application.query.filter(
        Application.student_id == student.id,
        Application.status.in_(["selected", "rejected"])
    ).order_by(Application.updated_at.desc()).all()
    return jsonify([a.to_dict() for a in apps]), 200


@student_bp.route("/export-applications", methods=["POST"])
@student_required
def export_applications(student):
    celery_available = False
    try:
        from tasks import export_applications_csv
        task = export_applications_csv.delay(student.id)
        celery_available = True
    except Exception:
        celery_available = False

    if celery_available:
        return jsonify({"message": "Export started. You'll receive a notification when ready.", "task_id": task.id}), 202
    else:
        # Direct CSV download
        applications = Application.query.filter_by(student_id=student.id).all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Application ID", "Company Name", "Drive Title", "Status", "Applied At", "Updated At"])

        for app in applications:
            writer.writerow([
                app.id,
                app.drive.company.company_name if app.drive and app.drive.company else "N/A",
                app.drive.job_title if app.drive else "N/A",
                app.status,
                app.applied_at.strftime("%Y-%m-%d") if app.applied_at else "N/A",
                app.updated_at.strftime("%Y-%m-%d") if app.updated_at else "N/A",
            ])

        csv_content = output.getvalue()
        output.close()

        return Response(
            csv_content,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename=applications_{student.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )