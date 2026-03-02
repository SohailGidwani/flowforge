import time
import httpx
from app.engine.providers.base import BaseProvider, LLMResponse


class OllamaProvider(BaseProvider):
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.1:8b"):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.client = httpx.Client(timeout=120.0)

    def chat(self, messages, temperature=0.0):
        url = f"{self.base_url}/api/chat"
        start = time.time()
        resp = self._request_with_retry(
            self.client,
            "POST",
            url,
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature},
            },
        )
        elapsed = (time.time() - start) * 1000
        data = resp.json()

        return LLMResponse(
            content=data.get("message", {}).get("content", ""),
            tokens_in=data.get("prompt_eval_count", 0),
            tokens_out=data.get("eval_count", 0),
            latency_ms=elapsed,
            raw_response=data,
        )

    def name(self):
        return f"Ollama/{self.model}"

    def model_id(self):
        return self.model
