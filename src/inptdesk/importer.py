"""Load tickets from a JSON file into the local store."""

import json
from pathlib import Path

from inptdesk.parser import parse_ticket_id


def store_attachment(attachments_dir: Path, name: str, content: str) -> Path:
    safe_name = Path(name).name
    if safe_name in ("", ".."):
        raise ValueError(f"invalid attachment name: {name!r}")
    attachments_dir.mkdir(parents=True, exist_ok=True)
    target = attachments_dir / safe_name
    target.write_text(content, encoding="utf-8")
    return target


def merge_tickets(existing: list[dict], incoming: list[dict]) -> list[dict]:
    """Merge by ticket id, so importing the same file twice changes nothing."""
    merged = {ticket["id"]: ticket for ticket in existing}
    for ticket in incoming:
        ticket_id = str(parse_ticket_id(ticket["id"]))
        merged[ticket_id] = {**ticket, "id": ticket_id}
    return [merged[key] for key in sorted(merged)]


def import_file(source: Path, data_dir: Path, existing: list[dict]) -> list[dict]:
    incoming = json.loads(source.read_text(encoding="utf-8"))
    for ticket in incoming:
        attachment = ticket.pop("attachment", None)
        if attachment:
            saved = store_attachment(
                data_dir / "attachments", attachment["name"], attachment["content"]
            )
            ticket["attachment_file"] = saved.name
    return merge_tickets(existing, incoming)
