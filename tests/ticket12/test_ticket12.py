"""INPT-12: valid identifiers must be accepted."""

import pytest

from inptdesk.parser import TicketId, parse_ticket_id

pytestmark = pytest.mark.ticket12


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("inpt-2026-0042", TicketId(2026, 42)),
        ("Inpt-2026-0042", TicketId(2026, 42)),
        ("INPT-2026-10042", TicketId(2026, 10042)),
        ("INPT-2000-0001", TicketId(2000, 1)),
        ("INPT-2099-9999", TicketId(2099, 9999)),
    ],
)
def test_accepts_valid_edge_cases(raw, expected):
    assert parse_ticket_id(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "INPT-1999-0001",
        "INPT-2100-0001",
        "INPT-2026-100000",
        "INPT-2026-042",
        " INPT-2026-0042",
        "INPT-2026-0042\n",
    ],
)
def test_still_rejects_invalid_ids(raw):
    with pytest.raises(ValueError):
        parse_ticket_id(raw)
