from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


class IdStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.ids: set[str] = set()

    def load(self) -> None:
        if not self.path.exists():
            self.ids = set()
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            self.ids = set(str(item) for item in data)
        else:
            self.ids = set()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = sorted(self.ids)
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def mark_new(self, entry_ids: Iterable[str]) -> list[str]:
        new_ids = []
        for entry_id in entry_ids:
            if entry_id in self.ids:
                continue
            self.ids.add(entry_id)
            new_ids.append(entry_id)
        return new_ids

    def is_new(self, entry_id: str) -> bool:
        if entry_id in self.ids:
            return False
        self.ids.add(entry_id)
        return True

    def has(self, entry_id: str) -> bool:
        return entry_id in self.ids

    def add(self, entry_id: str) -> None:
        self.ids.add(entry_id)

    def add_many(self, entry_ids: Iterable[str]) -> None:
        self.ids.update(entry_ids)


class SeenStore(IdStore):
    pass
