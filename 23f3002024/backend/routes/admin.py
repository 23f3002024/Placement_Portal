from flask import Blueprint, request, jsonify
from cache import cache_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from models.user import User
from models.student import Student
from models.company import Company
from models.drive import PlacementDrive
from models.application import Application
from functools import wraps

admin_bp = Blueprint("admin", __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != "admin":
            return jsonify({"message": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def dashboard():
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    pending_companies = Company.query.filter_by(approval_status="pending").count()
    pending_drives = PlacementDrive.query.filter_by(status="pending").count()
    total_applications = Application.query.count()
    selected_count = Application.query.filter_by(status="selected").count()

    return jsonify({
        "total_students": total_students,
        "total_companies": total_companies,
        "total_drives": total_drives,
        "pending_companies": pending_companies,
        "pending_drives": pending_drives,
        "total_applications": total_applications,
        "total_selected": selected_count,
    }), 200


# --- Company Management ---

@admin_bp.route("/companies", methods=["GET"])
@admin_required
def list_companies():
    search = request.args.get("q", "")
    status = request.args.get("status", "")

    query = Company.query
    if search:
        query = query.filter(Company.company_name.ilike(f"%{search}%"))
    if status:
        query = query.filter_by(approval_status=status)

    companies = query.order_by(Company.registered_at.desc()).all()
    return jsonify([c.to_dict() for c in companies]), 200


@admin_bp.route("/companies/<int:company_id>/approve", methods=["PUT"])
@admin_required
def approve_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.approval_status = "approved"
    # activate the user account too
    user = User.query.get(company.user_id)
    if user:
        user.is_active = True
    db.session.commit()
    return jsonify({"message": "Company approved"}), 200


@admin_bp.route("/companies/<int:company_id>/reject", methods=["PUT"])
@admin_required
def reject_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.approval_status = "rejected"
    db.session.commit()
    return jsonify({"message": "Company rejected"}), 200


@admin_bp.route("/companies/<int:company_id>/blacklist", methods=["PUT"])
@admin_required
def blacklist_company(company_id):
    company = Company.query.get_or_404(company_id)
    company.is_blacklisted = not company.is_blacklisted
    action = "blacklisted" if company.is_blacklisted else "removed from blacklist"
    db.session.commit()
    return jsonify({"message": f"Company {action}"}), 200


# --- Student Management ---

@admin_bp.route("/students", methods=["GET"])
@admin_required
def list_students():
    search = request.args.get("q", "")

    query = Student.query.join(User)
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )

    students = query.all()
    return jsonify([s.to_dict() for s in students]), 200


@admin_bp.route("/students/<int:student_id>/blacklist", methods=["PUT"])
@admin_required
def blacklist_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.is_blacklisted = not student.is_blacklisted
    action = "blacklisted" if student.is_blacklisted else "removed from blacklist"
    db.session.commit()
    return jsonify({"message": f"Student {action}"}), 200


@admin_bp.route("/students/<int:student_id>/deactivate", methods=["PUT"])
@admin_required
def deactivate_student(student_id):
    student = Student.query.get_or_404(student_id)
    user = User.query.get(student.user_id)
    if user:
        user.is_active = not user.is_active
        status = "activated" if user.is_active else "deactivated"
        db.session.commit()
        return jsonify({"message": f"Student {status}"}), 200
    return jsonify({"message": "User not found"}), 404


# --- Drive Management ---

@admin_bp.route("/drives", methods=["GET"])
@admin_required
def list_drives():
    status = request.args.get("status", "")
    query = PlacementDrive.query
    if status:
        query = query.filter_by(status=status)
    drives = query.order_by(PlacementDrive.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drives]), 200


@admin_bp.route("/drives/<int:drive_id>/approve", methods=["PUT"])
@admin_required
def approve_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = "approved"
    db.session.commit()
    return jsonify({"message": "Drive approved"}), 200


@admin_bp.route("/drives/<int:drive_id>/reject", methods=["PUT"])
@admin_required
def reject_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = "rejected"
    db.session.commit()
    return jsonify({"message": "Drive rejected"}), 200


# --- All Applications ---

@admin_bp.route("/applications", methods=["GET"])
@admin_required
def list_all_applications():
    apps = Application.query.order_by(Application.applied_at.desc()).all()
    return jsonify([a.to_dict() for a in apps]), 200


# --- Stats for reports ---

@admin_bp.route("/stats", methods=["GET"])
@admin_required
@cache_response(timeout=120)
def stats():
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    from collections import OrderedDict

    # 1. applications by status
    status_counts = db.session.query(
        Application.status, func.count(Application.id)
    ).group_by(Application.status).all()

    # 2. drives by company
    drives_per_company = db.session.query(
        Company.company_name, func.count(PlacementDrive.id)
    ).join(PlacementDrive, PlacementDrive.company_id == Company.id).group_by(Company.id).all()

    # 3. monthly drives trend (last 6 months)
    now = datetime.utcnow()
    months = OrderedDict()
    for i in range(5, -1, -1):
        dt = now - timedelta(days=30 * i)
        key = dt.strftime("%Y-%m")
        label = dt.strftime("%b %Y")
        months[key] = {"label": label, "count": 0}

    six_months_ago = now - timedelta(days=180)
    monthly_rows = db.session.query(
        func.strftime("%Y-%m", PlacementDrive.created_at).label("month"),
        func.count(PlacementDrive.id)
    ).filter(PlacementDrive.created_at >= six_months_ago).group_by("month").all()

    for key, cnt in monthly_rows:
        if key in months:
            months[key]["count"] = cnt

    monthly_trend = [{"month": v["label"], "count": v["count"]} for v in months.values()]

    # 4. top companies by selections
    top_companies = db.session.query(
        Company.company_name, func.count(Application.id)
    ).join(PlacementDrive, PlacementDrive.company_id == Company.id) \
     .join(Application, Application.drive_id == PlacementDrive.id) \
     .filter(Application.status == "selected") \
     .group_by(Company.id) \
     .order_by(func.count(Application.id).desc()) \
     .limit(10).all()

    return jsonify({
        "application_status_breakdown": {s: c for s, c in status_counts},
        "drives_per_company": [{"company": name, "drives": cnt} for name, cnt in drives_per_company],
        "monthly_trend": monthly_trend,
        "top_companies_by_selections": [{"company": name, "selections": cnt} for name, cnt in top_companies],
    }), 200