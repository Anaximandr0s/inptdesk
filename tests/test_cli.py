from pathlib import Path

import pytest

from inptdesk.cli import main

SAMPLE = Path(__file__).parent.parent / "examples" / "tickets.json"


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("INPT_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("INPT_EXPORT_DIR", str(tmp_path / "exports"))
    return tmp_path


def test_import_then_export(workspace):
    assert main(["import", str(SAMPLE)]) == 0
    assert main(["export", "--name", "weekly.md"]) == 0
    assert "INPT-2026-0042" in (workspace / "exports" / "weekly.md").read_text()


def test_invalid_id_exits_with_error():
    assert main(["parse", "hello"]) == 1
