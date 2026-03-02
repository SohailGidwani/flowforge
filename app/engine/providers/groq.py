import time
import httpx
from app.engine.providers.base import BaseProvider, LLMResponse


class GroqProvider(BaseProvider):
    BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.api_key = api_key
        self.model = model
        self.client = httpx.Client(timeout=120.0)

    def chat(self, messages, temperature=0.0):
        start = time.time()
        resp = self._request_with_retry(
            self.client,
            "POST",
            self.BASE_URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            },
        )
        elapsed = (time.time() - start) * 1000
        data = resp.json()
        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            tokens_in=data.get("usage", {}).get("prompt_tokens", 0),
            tokens_out=data.get("usage", {}).get("completion_tokens", 0),
            latency_ms=elapsed,
            raw_response=data,
        )

    def name(self):
        return f"Groq/{self.model}"

    def model_id(self):
        return self.model
