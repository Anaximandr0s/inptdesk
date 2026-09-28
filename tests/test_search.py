from inptdesk.search import search_tickets

TICKETS = [
    {"id": "INPT-2026-0001", "title": "Wi-Fi down", "body": "Block B"},
    {"id": "INPT-2026-0002", "title": "Projector", "body": "Amphi 2"},
]


def test_search_ignores_case():
    assert search_tickets(TICKETS, "wi-fi") == TICKETS[:1]


def test_search_looks_in_the_body():
    assert search_tickets(TICKETS, "amphi") == TICKETS[1:]
