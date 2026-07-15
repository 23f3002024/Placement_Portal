from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from models.user import User
from models.student import Student
from models.company import Company

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"message": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"message": "Your account has been deactivated. Contact admin."}), 403

    # for companies, also check blacklist and approval
    if user.role == "company":
        company = Company.query.filter_by(user_id=user.id).first()
        if company and company.is_blacklisted:
            return jsonify({"message": "Your company has been blacklisted."}), 403

    if user.role == "student":
        student = Student.query.filter_by(user_id=user.id).first()
        if student and student.is_blacklisted:
            return jsonify({"message": "Your account has been blacklisted."}), 403

    token = create_access_token(identity=str(user.id))

    profile_id = None
    if user.role == "student" and user.student_profile:
        profile_id = user.student_profile.id
    elif user.role == "company" and user.company_profile:
        profile_id = user.company_profile.id

    return jsonify({
        "token": token,
        "user": user.to_dict(),
        "profile_id": profile_id,
    }), 200


@auth_bp.route("/register/student", methods=["POST"])
def register_student():
    data = request.get_json()

    required = ["name", "email", "password"]
    for field in required:
        if not data.get(field):
            return jsonify({"message": f"{field} is required"}), 400

    email = data["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    user = User(name=data["name"], email=email, role="student")
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()

    student = Student(
        user_id=user.id,
        roll_number=data.get("roll_number"),
        branch=data.get("branch"),
        year=data.get("year"),
        cgpa=data.get("cgpa"),
        phone=data.get("phone"),
    )
    db.session.add(student)
    db.session.commit()

    return jsonify({"message": "Student registered successfully"}), 201


@auth_bp.route("/register/company", methods=["POST"])
def register_company():
    data = request.get_json()

    required = ["name", "email", "password", "company_name"]
    for field in required:
        if not data.get(field):
            return jsonify({"message": f"{field} is required"}), 400

    email = data["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    user = User(name=data["name"], email=email, role="company")
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()

    company = Company(
        user_id=user.id,
        company_name=data["company_name"],
        hr_contact=data.get("hr_contact"),
        hr_email=data.get("hr_email", email),
        phone=data.get("phone"),
        website=data.get("website"),
        industry=data.get("industry"),
        description=data.get("description"),
        approval_status="pending",
    )
    db.session.add(company)
    db.session.commit()

    return jsonify({"message": "Company registered. Awaiting admin approval."}), 201


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "User not found"}), 404

    response = user.to_dict()

    if user.role == "student" and user.student_profile:
        response["profile"] = user.student_profile.to_dict()
    elif user.role == "company" and user.company_profile:
        response["profile"] = user.company_profile.to_dict()

    return jsonify(response), 200