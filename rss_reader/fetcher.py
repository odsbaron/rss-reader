from __future__ import annotations

from dataclasses import dataclass
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


DEFAULT_UA = "rss_reader/0.1 (+https://example.local)"


@dataclass
class FetchResult:
    url: str
    content: bytes
    content_type: str


def fetch_url(url: str, timeout: float = 15.0, user_agent: str = DEFAULT_UA) -> FetchResult:
    req = Request(url, headers={"User-Agent": user_agent})
    try:
        with urlopen(req, timeout=timeout) as resp:
            content = resp.read()
            content_type = resp.headers.get("Content-Type", "")
            return FetchResult(url=url, content=content, content_type=content_type)
    except HTTPError as exc:
        raise RuntimeError(f"http error {exc.code} for {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"url error for {url}: {exc.reason}") from exc
