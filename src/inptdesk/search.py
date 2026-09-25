"""Case-insensitive text search over tickets."""


def search_tickets(tickets: list[dict], query: str) -> list[dict]:
    needle = query.casefold()
    return [
        ticket
        for ticket in tickets
        if any(needle in str(ticket.get(field, "")).casefold() for field in ("id", "title", "body"))
    ]
