"""Load tickets from a JSON file into the local store."""

import json
from pathlib import Path

from inptdesk.parser import parse_ticket_id


def merge_tickets(existing: list[dict], incoming: list[dict]) -> list[dict]:
    """Merge by ticket id, so importing the same file twice changes nothing."""
    merged = {ticket["id"]: ticket for ticket in existing}
    for ticket in incoming:
        ticket_id = str(parse_ticket_id(ticket["id"]))
        merged[ticket_id] = {**ticket, "id": ticket_id}
    return [merged[key] for key in sorted(merged)]


def import_file(source: Path, data_dir: Path, existing: list[dict]) -> list[dict]:
    incoming = json.loads(source.read_text(encoding="utf-8"))
    return merge_tickets(existing, incoming)
