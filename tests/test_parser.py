import pytest

from inptdesk.parser import TicketId, parse_ticket_id


def test_parses_a_regular_id():
    assert parse_ticket_id("INPT-2026-0042") == TicketId(2026, 42)


def test_formats_back_to_text():
    assert str(TicketId(2026, 7)) == "INPT-2026-0007"


@pytest.mark.parametrize("raw", ["", "INPT-26-0042", "ENSA-2026-0042", "INPT-2026-42"])
def test_rejects_malformed_ids(raw):
    with pytest.raises(ValueError):
        parse_ticket_id(raw)
