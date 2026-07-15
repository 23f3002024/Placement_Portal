from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from datetime import datetime


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    roll_number = db.Column(db.String(30), unique=True, nullable=True)
    branch = db.Column(db.String(60), nullable=True)
    year = db.Column(db.Integer, nullable=True)
    cgpa = db.Column(db.Float, nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    resume_filename = db.Column(db.String(200), nullable=True)
    skills = db.Column(db.Text, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    is_blacklisted = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = db.relationship("Application", backref="student", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.user.name if self.user else None,
            "email": self.user.email if self.user else None,
            "roll_number": self.roll_number,
            "branch": self.branch,
            "year": self.year,
            "cgpa": self.cgpa,
            "phone": self.phone,
            "resume_filename": self.resume_filename,
            "skills": self.skills,
            "bio": self.bio,
            "is_blacklisted": self.is_blacklisted,
        }