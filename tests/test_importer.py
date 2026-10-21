import json

import pytest

from inptdesk.importer import import_file, merge_tickets, store_attachment

TICKET = {"id": "INPT-2026-0001", "title": "Wi-Fi down", "body": "Block B", "status": "open"}


def test_merging_twice_changes_nothing():
    once = merge_tickets([], [TICKET])
    assert merge_tickets(once, [TICKET]) == once


def test_import_saves_attachment_inside_the_data_dir(tmp_path):
    source = tmp_path / "in.json"
    payload = {**TICKET, "attachment": {"name": "log.txt", "content": "no signal"}}
    source.write_text(json.dumps([payload]), encoding="utf-8")
    tickets = import_file(source, tmp_path / "data", [])
    assert tickets[0]["attachment_file"] == "log.txt"
    assert (tmp_path / "data" / "attachments" / "log.txt").read_text() == "no signal"


def test_attachment_names_cannot_climb(tmp_path):
    saved = store_attachment(tmp_path / "a", "../../evil.txt", "x")
    assert saved == tmp_path / "a" / "evil.txt"
    with pytest.raises(ValueError):
        store_attachment(tmp_path / "a", "..", "x")
