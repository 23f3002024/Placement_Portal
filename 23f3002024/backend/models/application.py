from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from datetime import datetime


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"), nullable=False)
    status = db.Column(db.String(20), default="applied")  # applied, shortlisted, selected, rejected
    cover_note = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # prevent duplicate applications
    __table_args__ = (
        db.UniqueConstraint("student_id", "drive_id", name="unique_student_drive"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "student_name": self.student.user.name if self.student and self.student.user else None,
            "student_email": self.student.user.email if self.student and self.student.user else None,
            "company_name": self.drive.company.company_name if self.drive and self.drive.company else None,
            "job_title": self.drive.job_title if self.drive else None,
            "status": self.status,
            "cover_note": self.cover_note,
            "applied_at": self.applied_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }