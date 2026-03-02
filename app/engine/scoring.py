import math


def score_run(run, expected_answer=None, expected_type="open"):
    """Score a completed run on multiple dimensions."""
    from app.models.step import Step

    steps = Step.query.filter_by(run_id=run.id).order_by(Step.step_number).all()
    total_time = (
        (run.completed_at - run.started_at).total_seconds()
        if run.completed_at and run.started_at
        else 999
    )

    # 1. Correctness (0.0 - 1.0)
    if expected_type == "exact" and expected_answer:
        correctness = (
            1.0
            if run.final_answer
            and expected_answer.lower().strip() in run.final_answer.lower().strip()
            else 0.0
        )
    elif expected_type == "contains" and expected_answer:
        correctness = (
            1.0
            if run.final_answer
            and expected_answer.lower() in run.final_answer.lower()
            else 0.0
        )
    else:
        correctness = 0.5  # Default for open-ended

    # 2. Efficiency (fewer steps + tokens = better)
    max_steps = 10
    step_score = max(0, 1.0 - (len(steps) / max_steps))
    token_total = (run.total_tokens_in or 0) + (run.total_tokens_out or 0)
    token_score = max(0, 1.0 - token_total / 10000)
    efficiency = 0.5 * step_score + 0.5 * token_score

    # 3. Latency (faster = better, log scale)
    latency_score = max(0, 1.0 - math.log10(max(total_time, 0.1)) / 3)

    # 4. Tool accuracy (% of tool calls that produced useful results)
    tool_steps = [s for s in steps if s.step_type == "tool_call"]
    if tool_steps:
        useful_tools = sum(
            1
            for s in tool_steps
            if s.tool_output and "Error" not in (s.tool_output or "")
        )
        tool_accuracy = useful_tools / len(tool_steps)
    else:
        tool_accuracy = 1.0

    # Overall weighted score
    overall = (
        0.40 * correctness
        + 0.25 * efficiency
        + 0.20 * latency_score
        + 0.15 * tool_accuracy
    )

    return {
        "correctness": round(correctness, 3),
        "efficiency_score": round(efficiency, 3),
        "latency_score": round(latency_score, 3),
        "tool_accuracy": round(tool_accuracy, 3),
        "overall_score": round(overall, 3),
    }
