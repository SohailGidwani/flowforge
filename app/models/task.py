import uuid
from app.extensions import db
from datetime import datetime, timezone


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    prompt = db.Column(db.Text, nullable=False)
    task_type = db.Column(db.String(50))  # reasoning | research | code | math | general
    challenge_id = db.Column(db.Integer, db.ForeignKey("challenges.id"), nullable=True)
    status = db.Column(db.String(20), default="pending")  # pending | running | completed | failed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime)
    ip_hash = db.Column(db.String(64))

    runs = db.relationship("Run", backref="task", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self, include_runs=False):
        data = {
            "id": self.id,
            "prompt": self.prompt,
            "task_type": self.task_type,
            "challenge_id": self.challenge_id,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
        if include_runs:
            data["runs"] = [r.to_dict(include_steps=True) for r in self.runs.all()]
        return data
