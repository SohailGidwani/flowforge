from app.extensions import db
from datetime import datetime, timezone


class Score(db.Model):
    __tablename__ = "scores"

    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(36), db.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, unique=True)
    correctness = db.Column(db.Float)
    efficiency_score = db.Column(db.Float)
    latency_score = db.Column(db.Float)
    tool_accuracy = db.Column(db.Float)
    overall_score = db.Column(db.Float)
    judge_reasoning = db.Column(db.Text)
    scored_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "correctness": self.correctness,
            "efficiency_score": self.efficiency_score,
            "latency_score": self.latency_score,
            "tool_accuracy": self.tool_accuracy,
            "overall_score": self.overall_score,
            "judge_reasoning": self.judge_reasoning,
        }
