from app.extensions import db
from datetime import datetime, timezone


class Step(db.Model):
    __tablename__ = "steps"

    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(36), db.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, index=True)
    step_number = db.Column(db.Integer, nullable=False)
    step_type = db.Column(db.String(20), nullable=False)  # think | tool_call | tool_result | answer
    content = db.Column(db.Text)
    tool_name = db.Column(db.String(50))
    tool_input = db.Column(db.Text)
    tool_output = db.Column(db.Text)
    tokens_in = db.Column(db.Integer, default=0)
    tokens_out = db.Column(db.Integer, default=0)
    latency_ms = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "run_id": self.run_id,
            "step_number": self.step_number,
            "step_type": self.step_type,
            "content": self.content,
            "tool_name": self.tool_name,
            "tool_input": self.tool_input,
            "tool_output": self.tool_output,
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
            "latency_ms": self.latency_ms,
        }
