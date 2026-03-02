from app.extensions import db
from datetime import datetime, timezone


class Challenge(db.Model):
    __tablename__ = "challenges"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # math | research | reasoning | code | multi-step
    difficulty = db.Column(db.String(20))  # easy | medium | hard
    expected_answer = db.Column(db.Text)
    expected_answer_type = db.Column(db.String(20))  # exact | contains | semantic | open
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    tasks = db.relationship("Task", backref="challenge", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "prompt": self.prompt,
            "category": self.category,
            "difficulty": self.difficulty,
            "expected_answer_type": self.expected_answer_type,
            "is_active": self.is_active,
        }
