from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from datetime import datetime


class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text, nullable=True)
    job_location = db.Column(db.String(100), nullable=True)
    salary_package = db.Column(db.String(50), nullable=True)

    # eligibility
    eligible_branches = db.Column(db.String(300), nullable=True)  # comma-separated
    min_cgpa = db.Column(db.Float, default=0.0)
    eligible_years = db.Column(db.String(50), nullable=True)  # comma-separated

    application_deadline = db.Column(db.DateTime, nullable=True)
    interview_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default="pending")  # pending, approved, closed, rejected

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="drive", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": self.company.company_name if self.company else None,
            "job_title": self.job_title,
            "job_description": self.job_description,
            "job_location": self.job_location,
            "salary_package": self.salary_package,
            "eligible_branches": self.eligible_branches,
            "min_cgpa": self.min_cgpa,
            "eligible_years": self.eligible_years,
            "application_deadline": self.application_deadline.isoformat() if self.application_deadline else None,
            "interview_date": self.interview_date.isoformat() if self.interview_date else None,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "applicant_count": len(self.applications),
        }