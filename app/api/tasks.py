import hashlib
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.task import Task
from app.models.model_config import ModelConfig
from app.models.challenge import Challenge
from app.workers.race import start_race
from app.utils.sanitizer import sanitize_prompt

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    prompt = data.get("prompt", "").strip()
    challenge_id = data.get("challenge_id")

    # If a challenge is selected, use its prompt
    if challenge_id:
        challenge = db.session.get(Challenge, challenge_id)
        if not challenge:
            return jsonify({"error": "Challenge not found"}), 404
        prompt = challenge.prompt

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    prompt = sanitize_prompt(prompt)

    # Privacy-preserving IP hash for rate limiting
    ip_hash = hashlib.sha256(
        (request.remote_addr or "unknown").encode()
    ).hexdigest()[:16]

    task = Task(
        prompt=prompt,
        task_type=data.get("task_type", "general"),
        challenge_id=challenge_id,
        ip_hash=ip_hash,
    )
    db.session.add(task)
    db.session.commit()

    # Get active models
    model_ids = data.get("model_ids")
    if model_ids:
        models = ModelConfig.query.filter(
            ModelConfig.id.in_(model_ids), ModelConfig.is_active.is_(True)
        ).all()
    else:
        models = ModelConfig.query.filter_by(is_active=True).all()

    if not models:
        return jsonify({"error": "No active models available"}), 400

    # Dispatch the race
    start_race.delay(task.id, prompt, [m.id for m in models])

    return jsonify({"task_id": task.id, "status": "pending", "models": len(models)}), 201


@tasks_bp.route("/tasks/<task_id>", methods=["GET"])
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(task.to_dict(include_runs=True))
