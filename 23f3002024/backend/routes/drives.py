from flask import Blueprint, request, jsonify
from models.drive import PlacementDrive
from models.company import Company

drives_bp = Blueprint("drives", __name__)


@drives_bp.route("/", methods=["GET"])
def list_public_drives():
    # public endpoint - no auth needed, returns all approved drives
    search = request.args.get("q", "")
    query = PlacementDrive.query.filter_by(status="approved")
    if search:
        query = query.filter(PlacementDrive.job_title.ilike(f"%{search}%"))
    drives = query.order_by(PlacementDrive.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drives]), 200


@drives_bp.route("/<int:drive_id>", methods=["GET"])
def get_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    return jsonify(drive.to_dict()), 200