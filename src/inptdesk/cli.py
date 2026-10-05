"""Command line interface."""

import argparse
import logging
import sys
from pathlib import Path

from inptdesk import __version__
from inptdesk.config import load_config
from inptdesk.exporter import write_export
from inptdesk.importer import import_file
from inptdesk.parser import parse_ticket_id
from inptdesk.search import search_tickets
from inptdesk.store import load_tickets, save_tickets

log = logging.getLogger("inptdesk")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="inptdesk", description="Campus helpdesk tickets.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("parse", help="check a ticket id").add_argument("ticket_id")
    export = commands.add_parser("export", help="write a report of all tickets")
    export.add_argument("--name", required=True, help="report file name")
    commands.add_parser("import", help="load tickets from JSON").add_argument("file", type=Path)
    commands.add_parser("search", help="find tickets").add_argument("query")
    return parser


def run(args: argparse.Namespace) -> None:
    config = load_config()
    if args.command == "parse":
        sys.stdout.write(f"{parse_ticket_id(args.ticket_id)}\n")
    elif args.command == "export":
        path = write_export(load_tickets(config.data_dir), config.export_dir, args.name)
        sys.stdout.write(f"wrote {path}\n")
    elif args.command == "import":
        tickets = import_file(args.file, config.data_dir, load_tickets(config.data_dir))
        save_tickets(config.data_dir, tickets)
        sys.stdout.write(f"{len(tickets)} tickets in store\n")
    else:
        for ticket in search_tickets(load_tickets(config.data_dir), args.query):
            sys.stdout.write(
                f"{ticket['id']}  {ticket.get('status', 'open'):<8} {ticket['title']}\n"
            )


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(format="%(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except (ValueError, OSError) as error:
        log.error("%s", error)
        return 1
    return 0
