import logging
from typing import Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=16),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
def web_search(query: str, api_key: str = "", max_results: int = 8) -> dict[str, Any]:
    from duckduckgo_search import DDGS

    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append(
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "content": r.get("body", "")[:2000],
                    "score": 1.0,
                }
            )

    logger.debug("web_search %r → %d results", query, len(results))
    return {"query": query, "results": results}
