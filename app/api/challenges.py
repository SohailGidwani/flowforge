from flask import Blueprint, jsonify
from app.models.challenge import Challenge

challenges_bp = Blueprint("challenges", __name__)


@challenges_bp.route("/challenges", methods=["GET"])
def list_challenges():
    challenges = Challenge.query.filter_by(is_active=True).all()
    return jsonify([c.to_dict() for c in challenges])


@challenges_bp.route("/challenges/<int:challenge_id>", methods=["GET"])
def get_challenge(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    return jsonify(challenge.to_dict())
