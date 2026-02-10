from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Iterable

from .parser import Entry


def write_outbox(entries: Iterable[Entry], errors: Iterable[str], path: str | Path) -> None:
    payload = {
        "entries": [asdict(entry) for entry in entries],
        "errors": list(errors),
    }
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_outbox(path: str | Path) -> tuple[list[Entry], list[str]]:
    out_path = Path(path)
    if not out_path.exists():
        return [], [f"outbox not found: {out_path}"]

    data = json.loads(out_path.read_text(encoding="utf-8"))
    raw_entries = data.get("entries", []) if isinstance(data, dict) else []
    errors = data.get("errors", []) if isinstance(data, dict) else []

    entries: list[Entry] = []
    for item in raw_entries:
        if not isinstance(item, dict):
            continue
        try:
            entries.append(Entry(**item))
        except TypeError:
            continue

    return entries, [str(err) for err in errors]
