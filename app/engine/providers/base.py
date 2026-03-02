import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import httpx

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@dataclass
class LLMResponse:
    content: str
    tokens_in: int
    tokens_out: int
    latency_ms: float
    raw_response: dict = field(default_factory=dict)


class BaseProvider(ABC):
    """Every LLM provider implements this interface."""

    @abstractmethod
    def chat(self, messages: list[dict], temperature: float = 0.0) -> LLMResponse:
        """Send messages and get a response."""
        pass

    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def model_id(self) -> str:
        pass

    @staticmethod
    def _request_with_retry(
        client: httpx.Client,
        method: str,
        url: str,
        *,
        max_retries: int = 3,
        backoff_base: float = 1.0,
        **kwargs,
    ) -> httpx.Response:
        """Make an HTTP request with exponential backoff on retryable errors."""
        last_exc = None
        for attempt in range(max_retries + 1):
            try:
                resp = client.request(method, url, **kwargs)
                if resp.status_code not in RETRYABLE_STATUS_CODES:
                    resp.raise_for_status()
                    return resp
                # Retryable status code
                if attempt == max_retries:
                    resp.raise_for_status()
                    return resp
                wait = backoff_base * (2 ** attempt)
                logger.warning(
                    "Retryable %s from %s (attempt %d/%d), waiting %.1fs",
                    resp.status_code, url, attempt + 1, max_retries, wait,
                )
                time.sleep(wait)
            except httpx.TimeoutException as e:
                last_exc = e
                if attempt == max_retries:
                    raise
                wait = backoff_base * (2 ** attempt)
                logger.warning(
                    "Timeout on %s (attempt %d/%d), waiting %.1fs",
                    url, attempt + 1, max_retries, wait,
                )
                time.sleep(wait)
        raise last_exc  # Should not reach here
