from flask import Blueprint, jsonify
from app.models.model_config import ModelConfig

models_bp = Blueprint("models_api", __name__)


@models_bp.route("/models", methods=["GET"])
def list_models():
    models = ModelConfig.query.filter_by(is_active=True).all()
    return jsonify([m.to_dict() for m in models])
