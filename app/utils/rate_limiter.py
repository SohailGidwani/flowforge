import time
from app.extensions import redis_client

PROVIDER_LIMITS = {
    "groq": {"rpm": 30, "rpd": 14400},
    "gemini": {"rpm": 15, "rpd": 1500},
    "huggingface": {"rpm": 10, "rpd": 1000},
    "ollama": {"rpm": 999, "rpd": 999999},  # Unlimited local
}


class RateLimiter:
    def __init__(self, provider: str):
        self.provider = provider
        self.limits = PROVIDER_LIMITS.get(provider, {"rpm": 10, "rpd": 1000})

    def acquire(self) -> bool:
        """Returns True if request is allowed, False if rate limited."""
        now = time.time()
        minute_key = f"rl:{self.provider}:min:{int(now // 60)}"
        day_key = f"rl:{self.provider}:day:{int(now // 86400)}"

        pipe = redis_client.pipeline()
        pipe.incr(minute_key)
        pipe.expire(minute_key, 120)
        pipe.incr(day_key)
        pipe.expire(day_key, 172800)
        results = pipe.execute()

        min_count = results[0]
        day_count = results[2]

        return min_count <= self.limits["rpm"] and day_count <= self.limits["rpd"]

    def wait_if_needed(self):
        """Block until rate limit allows a request."""
        while not self.acquire():
            time.sleep(2)
