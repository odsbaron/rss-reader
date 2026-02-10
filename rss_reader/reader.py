from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .fetcher import fetch_url
from .opml import FeedConfig, load_opml
from .parser import Entry, parse_feed
from .store import SeenStore


class ReadResult:
    def __init__(self, entries: list[Entry], errors: list[str]) -> None:
        self.entries = entries
        self.errors = errors

    def to_dict(self) -> dict:
        return {
            "entries": [asdict(entry) for entry in self.entries],
            "errors": list(self.errors),
        }


def _iter_feeds(opml_path: str | Path, limit: int | None) -> Iterable[FeedConfig]:
    feeds = load_opml(opml_path)
    if limit is None:
        return feeds
    return feeds[:limit]


def read_feeds(
    opml_path: str | Path,
    state_path: str | Path,
    *,
    per_feed: int = 20,
    limit_feeds: int | None = None,
    timeout: float = 15.0,
) -> ReadResult:
    store = SeenStore(state_path)
    store.load()

    all_entries: list[Entry] = []
    errors: list[str] = []

    for feed in _iter_feeds(opml_path, limit_feeds):
        try:
            fetched = fetch_url(feed.xml_url, timeout=timeout)
            entries = parse_feed(fetched.content, feed.xml_url, feed.title)
        except Exception as exc:
            errors.append(f"{feed.xml_url}: {exc}")
            continue

        new_entries = []
        for entry in entries[:per_feed]:
            if store.is_new(entry.entry_id):
                new_entries.append(entry)

        all_entries.extend(new_entries)

    store.save()
    return ReadResult(all_entries, errors)
