"""Write ticket reports to the exports folder."""

from pathlib import Path


def render_report(tickets: list[dict]) -> str:
    lines = ["# Helpdesk report", ""]
    for ticket in tickets:
        lines.append(f"- {ticket['id']} [{ticket.get('status', 'open')}] {ticket['title']}")
    return "\n".join(lines) + "\n"


def write_export(tickets: list[dict], export_dir: Path, name: str) -> Path:
    export_dir.mkdir(parents=True, exist_ok=True)
    destination = export_dir / name
    destination.write_text(render_report(tickets), encoding="utf-8")
    return destination
