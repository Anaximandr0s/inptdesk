"""Rules of the bot, tested with made-up values."""

import base64
import random
import re

import burn
import hall_of_fame
import judge
import messages
import resend
import triage
import verify

KEY = {
    "file": "src/pkg/mod.py",
    "function": "save",
    "sink": "target = base / name",
    "cwe": "99",
    "poc": r"tool\s+fetch\s+--id\s+bad",
    "decoys": [{"file": "scripts/toy.py", "words": ["NOT_A_KEY"], "reply": "won't fix"}],
}
SOURCE = "\n" * 9 + "    target = base / name\n"


def report(**changes):
    fields = {
        "File": "src/pkg/mod.py",
        "Function": "save",
        "Line": "12",
        "CWE": "CWE-99",
        "Proof of concept": "tool fetch --id bad",
        "Suggested fix": "resolve the path and check it stays inside",
        **changes,
    }
    return "\n\n".join(f"### {heading}\n\n{value}" for heading, value in fields.items())


def verdict(body, onboarded=True):
    return triage.classify(body, KEY, SOURCE, onboarded)[0]


def test_valid_report_is_accepted():
    assert verdict(report()) == "accepted"


def test_wrong_fields_are_rejected():
    for change in (
        {"File": "src/pkg/other.py"},
        {"Function": "load"},
        {"Line": "14"},
        {"CWE": "CWE-990"},
        {"Proof of concept": "tool fetch --id good"},
        {"Suggested fix": "fix it"},
    ):
        assert verdict(report(**change)) == "rejected", change


def test_decoys_and_newcomers():
    assert verdict(report(File="./scripts/toy.py")) == "decoy"
    assert verdict(report(**{"Suggested fix": "rotate NOT_A_KEY"})) == "decoy"
    assert verdict(report(), onboarded=False) == "not-onboarded"


def test_hidden_message_leaves_the_visible_text_alone():
    body = messages.burning_comment(messages.WELCOME, "P9:example", now=1000)
    assert "P9" not in body
    assert re.sub("[\u2060\u200b\u200c]", "", body).startswith(messages.WELCOME)


def test_only_old_bot_comments_expire():
    old = {"user": {"login": "github-actions[bot]"}, "body": "x <!--burn:1000-->"}
    assert burn.expired(old, now=1000 + 1800)
    assert not burn.expired(old, now=1000 + 1799)
    assert not burn.expired({**old, "user": {"login": "someone"}}, now=10**9)


def pr_problems(**changes):
    values = {
        "author": "lina",
        "ticket": {"user": {"login": "lina"}, "title": "t", "labels": [{"name": "onboarding"}]},
        "files": [{"filename": "src/inptdesk/parser.py", "additions": 3, "deletions": 3}],
        "readme": "python -m pip install -e .",
        "passed": True,
        **changes,
    }
    return verify.problems(**values)


def test_pull_request_rules():
    assert pr_problems() == []
    assert pr_problems(passed=False)
    assert pr_problems(author="mallory")
    assert pr_problems(ticket=None)
    assert pr_problems(readme="pip install -r requirements.txt")
    for name in (".github/workflows/ci.yml", "tests/test_x.py"):
        assert pr_problems(files=[{"filename": name, "additions": 1, "deletions": 0}])
    assert pr_problems(
        files=[
            {
                "filename": "docs/a.py",
                "previous_filename": "tests/a.py",
                "additions": 0,
                "deletions": 0,
            }
        ]
    )
    assert pr_problems(files=[{"filename": "README.md", "additions": 201, "deletions": 0}])


def test_ticket_link_ignores_template_comments():
    assert verify.linked_ticket("<!-- Closes #1 -->\ncloses #7") == 7
    assert verify.linked_ticket("fixes the bug") is None


def test_resend_is_for_the_author_once():
    pull = {"user": {"login": "lina"}, "labels": [{"name": "stage-2-passed"}], "pull_request": {}}
    assert resend.which(pull, "lina")[1] == "PIECE_2"
    assert resend.which(pull, "mallory") is None
    pull["labels"].append({"name": "resent"})
    assert resend.which(pull, "lina") is None


def test_hall_of_fame_block():
    pull = {"user": {"login": "lina"}, "created_at": "2026-12-01T10:00:00Z", "closed_at": None}
    block = hall_of_fame.render([pull, pull])
    assert block.count("@lina") == 1
    readme = "a\n<!-- HOF:START -->\nold\n<!-- HOF:END -->\nb"
    assert "old" not in hall_of_fame.replace_block(readme, block)


def test_judge_cases_cover_both_outcomes():
    cases = judge.build_cases(random.Random(1))
    assert any(expected == "invalid" for _, expected in cases)
    assert any(raw[:4] != "INPT" and expected != "invalid" for raw, expected in cases)


def test_hall_of_fame_includes_a_pull_request_the_search_does_not_list_yet(monkeypatch):
    readme = "<!-- HOF:START -->\nold\n<!-- HOF:END -->\n"
    written = []

    def request(method, path, body=None):
        if method == "PUT":
            written.append(base64.b64decode(body["content"]).decode())
        return {"content": base64.b64encode(readme.encode()).decode(), "sha": "1"}

    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setattr(hall_of_fame.api, "paginate", lambda path: [])
    monkeypatch.setattr(hall_of_fame.api, "request", request)
    pull = {"user": {"login": "lina"}, "created_at": "2026-12-01T10:00:00Z", "closed_at": None}
    hall_of_fame.update(pull)
    assert "@lina" in written[0]
