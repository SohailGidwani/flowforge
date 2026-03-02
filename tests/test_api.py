import pytest
from app.models.model_config import ModelConfig
from app.models.challenge import Challenge


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "flowforge"


def test_list_models_empty(client):
    resp = client.get("/api/models")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_list_models(client, db):
    mc = ModelConfig(name="Test Model", provider="groq", model_id="test-model")
    db.session.add(mc)
    db.session.commit()

    resp = client.get("/api/models")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["name"] == "Test Model"


def test_list_challenges_empty(client):
    resp = client.get("/api/challenges")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_list_challenges(client, db):
    ch = Challenge(
        title="Test Challenge",
        prompt="What is 2+2?",
        category="math",
        difficulty="easy",
    )
    db.session.add(ch)
    db.session.commit()

    resp = client.get("/api/challenges")
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Test Challenge"


def test_create_task_no_prompt(client):
    resp = client.post("/api/tasks", json={})
    assert resp.status_code == 400


def test_create_task_no_models(client):
    resp = client.post("/api/tasks", json={"prompt": "What is AI?"})
    assert resp.status_code == 400


def test_create_task_with_models(client, db):
    mc = ModelConfig(name="Test Model", provider="groq", model_id="test-model")
    db.session.add(mc)
    db.session.commit()

    # Patch celery delay to prevent actual task dispatch
    from unittest.mock import patch

    with patch("app.api.tasks.start_race") as mock_race:
        mock_race.delay = lambda *args: None
        resp = client.post(
            "/api/tasks",
            json={"prompt": "What is AI?", "model_ids": [mc.id]},
        )
    assert resp.status_code == 201
    data = resp.get_json()
    assert "task_id" in data


def test_get_task_not_found(client):
    resp = client.get("/api/tasks/nonexistent-id")
    assert resp.status_code == 404


def test_leaderboard_empty(client):
    resp = client.get("/api/leaderboard")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_research_analytics_empty(client):
    resp = client.get("/api/research/analytics")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["summary"]["total_tasks"] == 0
