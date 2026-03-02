import uuid
from app.extensions import db
from datetime import datetime, timezone


class Run(db.Model):
    __tablename__ = "runs"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = db.Column(db.String(36), db.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    model_config_id = db.Column(db.Integer, db.ForeignKey("model_configs.id"), nullable=False, index=True)
    status = db.Column(db.String(20), default="pending")  # pending | running | completed | failed | timeout
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    final_answer = db.Column(db.Text)
    total_tokens_in = db.Column(db.Integer, default=0)
    total_tokens_out = db.Column(db.Integer, default=0)
    total_steps = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)

    steps = db.relationship("Step", backref="run", lazy="dynamic", cascade="all, delete-orphan",
                            order_by="Step.step_number")
    score = db.relationship("Score", backref="run", uselist=False, cascade="all, delete-orphan")

    def to_dict(self, include_steps=False):
        data = {
            "id": self.id,
            "task_id": self.task_id,
            "model_config_id": self.model_config_id,
            "model_name": self.model_config.name if self.model_config else None,
            "provider": self.model_config.provider if self.model_config else None,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "final_answer": self.final_answer,
            "total_tokens_in": self.total_tokens_in,
            "total_tokens_out": self.total_tokens_out,
            "total_steps": self.total_steps,
            "error_message": self.error_message,
            "score": self.score.to_dict() if self.score else None,
        }
        if include_steps:
            data["steps"] = [s.to_dict() for s in self.steps.all()]
        return data
