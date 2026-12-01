"""Runs inside the sandbox: answers parse requests, never sees the expected results."""

import json
import sys

from inptdesk.parser import parse_ticket_id


def answer(raw: str) -> list | str:
    try:
        ticket = parse_ticket_id(raw)
    except ValueError:
        return "invalid"
    return [ticket.year, ticket.sequence]


sys.stdout.write("\n" + json.dumps([answer(raw) for raw in json.load(sys.stdin)]) + "\n")
