from flask import Flask, jsonify
from app.config import Config
from app.extensions import db, migrate, socketio, cors, init_redis, init_celery, celery


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*", message_queue=app.config["REDIS_URL"])
    init_redis(app)
    init_celery(app)

    # Register blueprints
    from app.api.tasks import tasks_bp
    from app.api.leaderboard import leaderboard_bp
    from app.api.research import research_bp
    from app.api.challenges import challenges_bp
    from app.api.models_api import models_bp

    app.register_blueprint(tasks_bp, url_prefix="/api")
    app.register_blueprint(leaderboard_bp, url_prefix="/api")
    app.register_blueprint(research_bp, url_prefix="/api")
    app.register_blueprint(challenges_bp, url_prefix="/api")
    app.register_blueprint(models_bp, url_prefix="/api")

    # Register WebSocket handlers
    from app.websocket.race import register_ws_events
    register_ws_events(socketio)

    # Health check
    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "flowforge"})

    # Seed CLI command
    @app.cli.command("seed")
    def seed_command():
        from app.seeds import run_seeds
        run_seeds()

    return app


# Celery app entry point (used by `celery -A app.celery_app worker`)
# Eagerly create the Flask app so Celery gets configured with the Redis broker
_app = create_app()
celery_app = celery
