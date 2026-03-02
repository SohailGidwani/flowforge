from app.extensions import db
from datetime import datetime, timezone


class ModelConfig(db.Model):
    __tablename__ = "model_configs"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    provider = db.Column(db.String(50), nullable=False)  # groq | gemini | huggingface | ollama
    model_id = db.Column(db.String(100), nullable=False)  # provider-specific model identifier
    is_active = db.Column(db.Boolean, default=True)
    context_window = db.Column(db.Integer)
    cost_per_1k_input = db.Column(db.Float, default=0.0)
    cost_per_1k_output = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    runs = db.relationship("Run", backref="model_config", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "provider": self.provider,
            "model_id": self.model_id,
            "is_active": self.is_active,
            "context_window": self.context_window,
        }
