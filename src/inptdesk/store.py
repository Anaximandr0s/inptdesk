"""Ticket persistence in a single JSON file."""

import json
from pathlib import Path


def load_tickets(data_dir: Path) -> list[dict]:
    path = data_dir / "tickets.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_tickets(data_dir: Path, tickets: list[dict]) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    draft = data_dir / "tickets.json.tmp"
    draft.write_text(json.dumps(tickets, indent=2, ensure_ascii=False), encoding="utf-8")
    draft.replace(data_dir / "tickets.json")
