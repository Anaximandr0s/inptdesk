"""Command line interface."""

import argparse
import logging
import sys
from pathlib import Path

from inptdesk import __version__
from inptdesk.parser import parse_ticket_id

log = logging.getLogger("inptdesk")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="inptdesk", description="Campus helpdesk tickets.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("parse", help="check a ticket id").add_argument("ticket_id")
    return parser


def run(args: argparse.Namespace) -> None:
    sys.stdout.write(f"{parse_ticket_id(args.ticket_id)}\n")

def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(format="%(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except ValueError as error:
        log.error("%s", error)
        return 1
    return 0
