import json
import os
from app.extensions import db
from app.models.model_config import ModelConfig
from app.models.challenge import Challenge


def run_seeds():
    """Seed the database with initial model configs and challenges."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Seed models
    models_file = os.path.join(base_dir, "seeds", "models.json")
    with open(models_file) as f:
        models_data = json.load(f)

    for m in models_data:
        existing = ModelConfig.query.filter_by(model_id=m["model_id"]).first()
        if not existing:
            mc = ModelConfig(**m)
            db.session.add(mc)
            print(f"  Added model: {m['name']}")
        else:
            print(f"  Skipped (exists): {m['name']}")

    # Seed challenges
    challenges_file = os.path.join(base_dir, "seeds", "challenges.json")
    with open(challenges_file) as f:
        challenges_data = json.load(f)

    for c in challenges_data:
        existing = Challenge.query.filter_by(title=c["title"]).first()
        if not existing:
            ch = Challenge(**c)
            db.session.add(ch)
            print(f"  Added challenge: {c['title']}")
        else:
            print(f"  Skipped (exists): {c['title']}")

    db.session.commit()
    print("Seeding complete!")
