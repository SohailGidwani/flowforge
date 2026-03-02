from celery import group
from app.extensions import celery, db
from app.models.run import Run
from app.models.task import Task
from app.models.model_config import ModelConfig
from app.workers.run_agent import execute_run
from datetime import datetime, timezone


@celery.task
def start_race(task_id: str, task_prompt: str, model_config_ids: list[int]):
    """Dispatch parallel agent runs for all selected models."""
    task = db.session.get(Task, task_id)
    if task:
        task.status = "running"
        db.session.commit()

    runs = []
    for mc_id in model_config_ids:
        run = Run(task_id=task_id, model_config_id=mc_id, status="pending")
        db.session.add(run)
        runs.append(run)
    db.session.commit()

    # Launch all runs in parallel using Celery group
    job = group(
        execute_run.s(str(r.id), task_prompt, r.model_config_id) for r in runs
    )
    result = job.apply_async()

    # Wait for all to complete, then mark task done
    try:
        result.get(timeout=180)
    except Exception:
        pass

    # Update task status
    task = db.session.get(Task, task_id)
    if task:
        all_runs = Run.query.filter_by(task_id=task_id).all()
        if all(r.status in ("completed", "failed", "timeout") for r in all_runs):
            task.status = "completed"
        else:
            task.status = "failed"
        task.completed_at = datetime.now(timezone.utc)
        db.session.commit()
