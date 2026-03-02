import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock
from app.engine.scoring import score_run


class MockRun:
    def __init__(self, final_answer="test", tokens_in=100, tokens_out=50, seconds=5.0):
        self.id = "test-run"
        self.final_answer = final_answer
        self.total_tokens_in = tokens_in
        self.total_tokens_out = tokens_out
        self.started_at = datetime(2024, 1, 1, tzinfo=timezone.utc)
        self.completed_at = self.started_at + timedelta(seconds=seconds)


@pytest.fixture(autouse=True)
def mock_step_query():
    mock_step = MagicMock()
    mock_step.query.filter_by.return_value.order_by.return_value.all.return_value = []
    with patch("app.models.step.Step", mock_step):
        with patch.dict("sys.modules", {}):
            # Patch at the import target inside the function
            with patch("app.engine.scoring.Step", mock_step, create=True):
                yield


def _score(run, **kwargs):
    """Helper that patches Step import inside score_run."""
    mock_step = MagicMock()
    mock_step.query.filter_by.return_value.order_by.return_value.all.return_value = []
    mock_step.step_number = "step_number"
    with patch("app.models.step.Step", mock_step):
        return score_run(run, **kwargs)


def test_score_exact_match(app, db):
    run = MockRun(final_answer="The answer is 42")
    result = _score(run, expected_answer="42", expected_type="contains")
    assert result["correctness"] == 1.0
    assert 0 <= result["overall_score"] <= 1.0


def test_score_incorrect_answer(app, db):
    run = MockRun(final_answer="The answer is 99")
    result = _score(run, expected_answer="42", expected_type="exact")
    assert result["correctness"] == 0.0


def test_score_open_ended(app, db):
    run = MockRun(final_answer="Some creative answer")
    result = _score(run, expected_type="open")
    assert result["correctness"] == 0.5
