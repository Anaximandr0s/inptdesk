"""Ticket identifiers such as INPT-2026-0042."""

import re
from dataclasses import dataclass

# Prefix in any letter case, a 4-digit year, and a 4 or 5 digit sequence.
# re.ASCII keeps letters and digits to plain ASCII.
_TICKET_ID = re.compile(
    r"INPT-([0-9]{4})-([0-9]{4,5})",
    re.IGNORECASE | re.ASCII,
)


@dataclass(frozen=True)
class TicketId:
    year: int
    sequence: int

    def __str__(self) -> str:
        return f"INPT-{self.year}-{self.sequence:04d}"


def parse_ticket_id(raw: str) -> TicketId:
    """Return the parsed identifier, or raise ValueError."""
    match = _TICKET_ID.fullmatch(raw)
    if match is None:
        raise ValueError(f"not a ticket id: {raw!r}")
    year, sequence = int(match[1]), int(match[2])
    if not 2000 <= year <= 2099:
        raise ValueError(f"year out of range: {year}")
    return TicketId(year, sequence)