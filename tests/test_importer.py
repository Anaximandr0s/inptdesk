from inptdesk.importer import merge_tickets

TICKET = {"id": "INPT-2026-0001", "title": "Wi-Fi down", "body": "Block B", "status": "open"}


def test_merging_twice_changes_nothing():
    once = merge_tickets([], [TICKET])
    assert merge_tickets(once, [TICKET]) == once

