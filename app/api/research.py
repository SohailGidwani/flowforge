from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.model_config import ModelConfig
from app.models.run import Run
from app.models.score import Score
from app.models.task import Task
from sqlalchemy import func

research_bp = Blueprint("research", __name__)


@research_bp.route("/research/analytics", methods=["GET"])
def get_analytics():
    # By-category breakdown
    category_stats = (
        db.session.query(
            Task.task_type,
            ModelConfig.name.label("model_name"),
            func.count(Score.id).label("runs"),
            func.avg(Score.overall_score).label("avg_score"),
            func.avg(Score.correctness).label("avg_correctness"),
        )
        .join(Run, Run.task_id == Task.id)
        .join(ModelConfig, Run.model_config_id == ModelConfig.id)
        .join(Score, Score.run_id == Run.id)
        .filter(Run.status == "completed")
        .group_by(Task.task_type, ModelConfig.name)
        .all()
    )

    by_category = {}
    for row in category_stats:
        cat = row.task_type or "general"
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append({
            "model_name": row.model_name,
            "runs": row.runs,
            "avg_score": round(float(row.avg_score or 0), 3),
            "avg_correctness": round(float(row.avg_correctness or 0), 3),
        })

    # Overall stats
    total_tasks = Task.query.count()
    total_runs = Run.query.filter_by(status="completed").count()
    total_models = ModelConfig.query.filter_by(is_active=True).count()

    return jsonify({
        "summary": {
            "total_tasks": total_tasks,
            "total_completed_runs": total_runs,
            "active_models": total_models,
        },
        "by_category": by_category,
    })
