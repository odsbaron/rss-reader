from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .notifiers import Notifier
from .outbox import load_outbox
from .parser import Entry
from .store import IdStore


@dataclass
class PushResult:
    sent: int
    skipped: int
    total: int


def _filter_unsent(entries: Iterable[Entry], store: IdStore, limit: int | None) -> list[Entry]:
    filtered: list[Entry] = []
    for entry in entries:
        if store.has(entry.entry_id):
            continue
        filtered.append(entry)
        if limit is not None and len(filtered) >= limit:
            break
    return filtered


def push_entries(
    entries: Iterable[Entry],
    notifier: Notifier,
    sent_state: str | Path,
    *,
    limit: int | None = None,
) -> PushResult:
    entries_list = list(entries)
    store = IdStore(sent_state)
    store.load()

    pending = _filter_unsent(entries_list, store, limit)
    skipped = len(entries_list) - len(pending)
    if not pending:
        return PushResult(sent=0, skipped=skipped, total=len(entries_list))

    notifier.send(pending)
    store.add_many(entry.entry_id for entry in pending)
    store.save()

    total = len(pending)
    return PushResult(sent=total, skipped=skipped, total=len(entries_list))


def push_from_outbox(
    outbox_path: str | Path,
    sent_state: str | Path,
    notifier: Notifier,
    *,
    limit: int | None = None,
) -> tuple[PushResult, list[str]]:
    entries, errors = load_outbox(outbox_path)
    result = push_entries(entries, notifier, sent_state, limit=limit)
    return result, errors
