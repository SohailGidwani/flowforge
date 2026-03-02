import json
from datetime import datetime, timezone
from app.extensions import celery, db, redis_client
from app.models.run import Run
from app.models.step import Step
from app.models.score import Score
from app.engine.agent import AgentExecutor
from app.engine.providers import get_provider
from app.engine.tools import get_all_tools
from app.engine.scoring import score_run


@celery.task(bind=True, max_retries=1, soft_time_limit=120, time_limit=150)
def execute_run(self, run_id: str, task_prompt: str, model_config_id: int):
    """Execute a single agent run for one model."""
    run = db.session.get(Run, run_id)
    if not run:
        return "run_not_found"

    run.status = "running"
    run.started_at = datetime.now(timezone.utc)
    db.session.commit()

    provider = get_provider(model_config_id)

    def on_step(step_data):
        step_data["run_id"] = run_id
        step_data["model_name"] = provider.name()
        # Publish to Redis for WebSocket streaming
        redis_client.publish(
            f"race:{run.task_id}",
            json.dumps(step_data, default=str),
        )
        # Persist step to DB
        db_step = Step(
            run_id=run_id,
            step_number=step_data.get("step_number", 0),
            step_type=step_data.get("step_type", "unknown"),
            content=step_data.get("content"),
            tool_name=step_data.get("tool_name"),
            tool_input=step_data.get("tool_input"),
            tool_output=step_data.get("tool_output"),
            tokens_in=step_data.get("tokens_in", 0),
            tokens_out=step_data.get("tokens_out", 0),
            latency_ms=step_data.get("latency_ms"),
        )
        db.session.add(db_step)
        db.session.commit()

    try:
        tools = get_all_tools()
        agent = AgentExecutor(provider=provider, tools=tools, on_step=on_step)
        result = agent.run(task_prompt)

        run.status = "completed" if result["status"] == "completed" else "failed"
        run.final_answer = result.get("answer")
        run.total_steps = len(result["steps"])
        run.total_tokens_in = sum(s.get("tokens_in", 0) for s in result["steps"])
        run.total_tokens_out = sum(s.get("tokens_out", 0) for s in result["steps"])
        run.completed_at = datetime.now(timezone.utc)

    except Exception as e:
        run.status = "failed"
        # Sanitize error message to avoid leaking API keys
        err_msg = str(e)
        import re
        err_msg = re.sub(r'key=[A-Za-z0-9_-]+', 'key=***', err_msg)
        err_msg = re.sub(r'Bearer [A-Za-z0-9_-]+', 'Bearer ***', err_msg)
        run.error_message = err_msg[:1000]
        run.completed_at = datetime.now(timezone.utc)

    db.session.commit()

    # Auto-score the run
    if run.status == "completed":
        try:
            challenge = run.task.challenge if run.task else None
            expected = challenge.expected_answer if challenge else None
            expected_type = challenge.expected_answer_type if challenge else "open"
            scores = score_run(run, expected_answer=expected, expected_type=expected_type)
            db_score = Score(run_id=run.id, **scores)
            db.session.add(db_score)
            db.session.commit()
        except Exception:
            pass  # Scoring failure shouldn't break the run

    # Notify race completion
    redis_client.publish(
        f"race:{run.task_id}",
        json.dumps({
            "type": "run_complete",
            "run_id": run_id,
            "model_name": provider.name(),
            "status": run.status,
            "final_answer": run.final_answer,
        }),
    )

    return run.status
