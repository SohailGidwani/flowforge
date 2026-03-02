import json
import threading
from flask_socketio import join_room, emit
from app.extensions import redis_client


def register_ws_events(socketio):
    @socketio.on("join_race")
    def handle_join(data):
        task_id = data.get("task_id")
        if task_id:
            join_room(task_id)
            emit("joined", {"task_id": task_id})

    @socketio.on("leave_race")
    def handle_leave(data):
        from flask_socketio import leave_room
        task_id = data.get("task_id")
        if task_id:
            leave_room(task_id)

    # Start Redis listener in background thread
    def redis_listener():
        pubsub = redis_client.pubsub()
        pubsub.psubscribe("race:*")
        for message in pubsub.listen():
            if message["type"] == "pmessage":
                channel = message["channel"]
                if isinstance(channel, bytes):
                    channel = channel.decode()
                task_id = channel.split(":", 1)[1]
                raw = message["data"]
                if isinstance(raw, bytes):
                    raw = raw.decode()
                data = json.loads(raw)
                socketio.emit("step_update", data, room=task_id)

    thread = threading.Thread(target=redis_listener, daemon=True)
    thread.start()
