import time
import httpx
from app.engine.providers.base import BaseProvider, LLMResponse


class HuggingFaceProvider(BaseProvider):
    BASE_URL = "https://api-inference.huggingface.co/models"

    def __init__(self, api_token: str, model: str = "mistralai/Mistral-7B-Instruct-v0.3"):
        self.api_token = api_token
        self.model = model
        self.client = httpx.Client(timeout=120.0)

    def chat(self, messages, temperature=0.0):
        # Build a single prompt from messages for instruction-tuned models
        prompt = self._build_prompt(messages)

        url = f"{self.BASE_URL}/{self.model}"
        start = time.time()
        resp = self._request_with_retry(
            self.client,
            "POST",
            url,
            headers={"Authorization": f"Bearer {self.api_token}"},
            json={
                "inputs": prompt,
                "parameters": {
                    "temperature": max(temperature, 0.01),
                    "max_new_tokens": 1024,
                    "return_full_text": False,
                },
            },
        )
        elapsed = (time.time() - start) * 1000
        data = resp.json()

        content = ""
        if isinstance(data, list) and data:
            content = data[0].get("generated_text", "")

        # HF doesn't always return token counts; estimate
        tokens_in = len(prompt.split()) * 1.3
        tokens_out = len(content.split()) * 1.3

        return LLMResponse(
            content=content,
            tokens_in=int(tokens_in),
            tokens_out=int(tokens_out),
            latency_ms=elapsed,
            raw_response=data if isinstance(data, dict) else {"result": data},
        )

    def _build_prompt(self, messages):
        parts = []
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                parts.append(f"[INST] <<SYS>>\n{content}\n<</SYS>>\n")
            elif role == "user":
                parts.append(f"[INST] {content} [/INST]")
            elif role == "assistant":
                parts.append(content)
        return "\n".join(parts)

    def name(self):
        short = self.model.split("/")[-1] if "/" in self.model else self.model
        return f"HF/{short}"

    def model_id(self):
        return self.model
