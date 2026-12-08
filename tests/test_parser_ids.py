"""Extra edge-case tests for ticket id parsing (issue #4)."""

import pytest

from inptdesk.parser import TicketId, parse_ticket_id


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("INPT-2026-0042", TicketId(2026, 42)),
        ("inpt-2026-0042", TicketId(2026, 42)),
        ("iNpT-2026-0042", TicketId(2026, 42)),
        ("INPT-2000-0000", TicketId(2000, 0)),
        ("INPT-2099-99999", TicketId(2099, 99999)),
        ("INPT-2026-00042", TicketId(2026, 42)),
    ],
)
def test_valid_ids_are_accepted(raw, expected):
    assert parse_ticket_id(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "INPT-1999-0001",
        "INPT-2100-0001",
        "INPT-2026-042",
        "INPT-2026-100000",
        "INPT-202-0042",
        "INPT-20260-0042",
        "XINPT-2026-0042",
        "INPT-2026-0042X",
        "INPT-2026-0042 ",
        " INPT-2026-0042",
        "INPT-2026-0042\n",
        "INPT_2026_0042",
        "INPT-2026-",
        "",
    ],
)
def test_invalid_ids_are_rejected(raw):
    with pytest.raises(ValueError):
        parse_ticket_id(raw)


def test_non_ascii_digits_are_rejected():
    # Arabic-Indic digits for the year, ASCII for the sequence.
    with pytest.raises(ValueError):
        parse_ticket_id("INPT-\u0662\u0660\u0662\u0666-0042")


def test_non_ascii_letters_are_rejected():
    # U+0130 (dotted capital I) must not stand in for the letter I.
    with pytest.raises(ValueError):
        parse_ticket_id("\u0130NPT-2026-0042")


def test_str_normalises_to_canonical_form():
    assert str(parse_ticket_id("inpt-2026-0042")) == "INPT-2026-0042"
    assert str(parse_ticket_id("INPT-2026-10042")) == "INPT-2026-10042"
