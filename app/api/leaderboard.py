from flask import Blueprint, jsonify
from app.extensions import db
from app.models.model_config import ModelConfig
from app.models.run import Run
from app.models.score import Score
from sqlalchemy import func

leaderboard_bp = Blueprint("leaderboard", __name__)


@leaderboard_bp.route("/leaderboard", methods=["GET"])
def get_leaderboard():
    results = (
        db.session.query(
            ModelConfig.id.label("model_id"),
            ModelConfig.name.label("model_name"),
            ModelConfig.provider,
            func.count(Score.id).label("total_runs"),
            func.avg(Score.overall_score).label("avg_score"),
            func.avg(Score.correctness).label("avg_correctness"),
            func.avg(Score.efficiency_score).label("avg_efficiency"),
            func.avg(Score.latency_score).label("avg_latency"),
            func.avg(Score.tool_accuracy).label("avg_tool_accuracy"),
            func.avg(Run.total_tokens_in + Run.total_tokens_out).label("avg_tokens"),
        )
        .join(Run, Run.model_config_id == ModelConfig.id)
        .join(Score, Score.run_id == Run.id)
        .filter(Run.status == "completed")
        .group_by(ModelConfig.id, ModelConfig.name, ModelConfig.provider)
        .order_by(func.avg(Score.overall_score).desc())
        .all()
    )

    leaderboard = []
    for r in results:
        leaderboard.append({
            "model_id": r.model_id,
            "model_name": r.model_name,
            "provider": r.provider,
            "total_runs": r.total_runs,
            "avg_score": round(float(r.avg_score or 0), 3),
            "avg_correctness": round(float(r.avg_correctness or 0), 3),
            "avg_efficiency": round(float(r.avg_efficiency or 0), 3),
            "avg_latency": round(float(r.avg_latency or 0), 3),
            "avg_tool_accuracy": round(float(r.avg_tool_accuracy or 0), 3),
            "avg_tokens": round(float(r.avg_tokens or 0), 0),
        })

    return jsonify(leaderboard)
