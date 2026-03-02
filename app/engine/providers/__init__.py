from flask import current_app
from app.models.model_config import ModelConfig
from app.engine.providers.base import BaseProvider, LLMResponse
from app.utils.rate_limiter import RateLimiter


class RateLimitedProvider(BaseProvider):
    """Wraps any provider with rate limiting."""

    def __init__(self, provider: BaseProvider, provider_name: str):
        self._inner = provider
        self._limiter = RateLimiter(provider_name)

    def chat(self, messages: list[dict], temperature: float = 0.0) -> LLMResponse:
        self._limiter.wait_if_needed()
        return self._inner.chat(messages, temperature)

    def name(self) -> str:
        return self._inner.name()

    def model_id(self) -> str:
        return self._inner.model_id()


def get_provider(model_config_id: int):
    """Factory: return the correct provider instance for a model config."""
    from app.engine.providers.groq import GroqProvider
    from app.engine.providers.gemini import GeminiProvider
    from app.engine.providers.huggingface import HuggingFaceProvider
    from app.engine.providers.ollama import OllamaProvider

    mc = ModelConfig.query.get(model_config_id)
    if not mc:
        raise ValueError(f"ModelConfig {model_config_id} not found")

    providers = {
        "groq": lambda: GroqProvider(
            api_key=current_app.config["GROQ_API_KEY"],
            model=mc.model_id,
        ),
        "gemini": lambda: GeminiProvider(
            api_key=current_app.config["GEMINI_API_KEY"],
            model=mc.model_id,
        ),
        "huggingface": lambda: HuggingFaceProvider(
            api_token=current_app.config["HF_API_TOKEN"],
            model=mc.model_id,
        ),
        "ollama": lambda: OllamaProvider(
            base_url=current_app.config["OLLAMA_BASE_URL"],
            model=mc.model_id,
        ),
    }

    factory = providers.get(mc.provider)
    if not factory:
        raise ValueError(f"Unknown provider: {mc.provider}")

    raw_provider = factory()
    return RateLimitedProvider(raw_provider, mc.provider)
