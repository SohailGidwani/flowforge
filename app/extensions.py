from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_cors import CORS
from celery import Celery
import redis

db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO()
cors = CORS()

redis_client = None
celery = Celery("flowforge")


def init_redis(app):
    global redis_client
    redis_client = redis.from_url(app.config["REDIS_URL"])
    return redis_client


def init_celery(app):
    celery.conf.broker_url = app.config["CELERY_BROKER_URL"]
    celery.conf.result_backend = app.config["CELERY_RESULT_BACKEND"]
    celery.conf.task_serializer = "json"
    celery.conf.result_serializer = "json"
    celery.conf.accept_content = ["json"]
    celery.conf.task_track_started = True
    celery.conf.task_time_limit = 150
    celery.conf.task_soft_time_limit = 120

    class FlaskTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = FlaskTask
    return celery
