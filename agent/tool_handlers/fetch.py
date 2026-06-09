import logging
import re
from typing import Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

_TIMEOUT = 15
_MAX_TEXT_CHARS = 4000


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    retry=retry_if_exception_type(Exception),
    reraise=False,
)
def fetch_page(url: str) -> dict[str, Any]:
    import httpx
    from bs4 import BeautifulSoup

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; BookstoreScoutBot/1.0; "
            "+https://github.com/selsient/signal-scout-lite)"
        )
    }

    try:
        resp = httpx.get(url, headers=headers, timeout=_TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("fetch_page failed for %s: %s", url, exc)
        return {"url": url, "error": str(exc), "title": "", "text_content": "", "links": []}

    soup = BeautifulSoup(resp.text, "lxml")

    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = " ".join(soup.get_text(separator=" ").split())[:_MAX_TEXT_CHARS]

    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("http"):
            links.append(href)
    links = list(dict.fromkeys(links))[:50]

    emails = list(set(re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)))

    social = _extract_social(links + [url])

    logger.debug("fetch_page %s → %d chars, %d links", url, len(text), len(links))
    return {
        "url": url,
        "title": title,
        "text_content": text,
        "links": links,
        "emails_found": emails,
        "social_media": social,
    }


def _extract_social(links: list[str]) -> dict[str, str]:
    fb = ig = tt = ""
    for link in links:
        l = link.lower()
        if "facebook.com/" in l and not fb:
            fb = link
        elif "instagram.com/" in l and not ig:
            ig = link
        elif "tiktok.com/" in l and not tt:
            tt = link
    return {"facebook": fb, "instagram": ig, "tiktok": tt}
