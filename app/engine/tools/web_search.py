import time
import logging

from app.engine.tools.base import BaseTool

logger = logging.getLogger(__name__)


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for current information. Input: search query string"

    def __init__(self):
        self._ddgs = None

    def _get_client(self):
        if self._ddgs is None:
            from ddgs import DDGS
            self._ddgs = DDGS()
        return self._ddgs

    def execute(self, input_str: str) -> str:
        # Clean input: take only the first line to strip trailing model artifacts
        query = input_str.strip().split("\n")[0].strip()
        max_retries = 3
        for attempt in range(max_retries):
            try:
                ddgs = self._get_client()
                results = list(ddgs.text(query, max_results=3))
                if not results:
                    return "No results found."
                return "\n".join(f"- {r['title']}: {r['body']}" for r in results)
            except Exception as e:
                err_name = type(e).__name__
                if "Ratelimit" in err_name or "429" in str(e):
                    if attempt < max_retries - 1:
                        wait = 2 * (attempt + 1)
                        logger.warning("DuckDuckGo rate limited, retrying in %ds", wait)
                        self._ddgs = None
                        time.sleep(wait)
                        continue
                    return "Search temporarily unavailable (rate limited). Try again later."
                return f"Search error: {e}"
        return "Search failed after retries."
