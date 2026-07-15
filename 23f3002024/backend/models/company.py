from extensions import db        # in models
from extensions import db, mail  # in tasks.py
from datetime import datetime


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    hr_contact = db.Column(db.String(100), nullable=True)
    hr_email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    website = db.Column(db.String(200), nullable=True)
    industry = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    approval_status = db.Column(db.String(20), default="pending")  # pending, approved, rejected
    is_blacklisted = db.Column(db.Boolean, default=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

    drives = db.relationship("PlacementDrive", backref="company", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "company_name": self.company_name,
            "hr_contact": self.hr_contact,
            "hr_email": self.hr_email,
            "phone": self.phone,
            "website": self.website,
            "industry": self.industry,
            "description": self.description,
            "approval_status": self.approval_status,
            "is_blacklisted": self.is_blacklisted,
            "registered_at": self.registered_at.isoformat(),
        }