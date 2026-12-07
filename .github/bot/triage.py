"""Validate vulnerability reports. The answer key comes from a secret, not from this file."""

import json
import os
import re
from pathlib import Path

import api
import messages
import seal

ROOT = Path(__file__).resolve().parents[2]

REPLIES = {
    "rejected": (
        "Thanks for the report. We could not reproduce a vulnerability from these details. "
        "Check each field against the code on `main`, run your proof of concept yourself, "
        "then edit this issue."
    ),
    "not-onboarded": (
        "Thanks. We only triage reports from team members: finish your onboarding pull "
        "request first, then edit this issue so it is checked again."
    ),
}


def parse_form(body: str | None) -> dict[str, str]:
    fields = {}
    for block in re.split(r"^### ", body or "", flags=re.MULTILINE)[1:]:
        heading, _, value = block.partition("\n")
        fields[heading.strip().lower()] = value.strip()
    return fields


def normalise_path(value: str) -> str:
    return value.strip().strip("`").replace("\\", "/").removeprefix("./").lstrip("/")


def sink_line(source: str, sink: str) -> int:
    return next(i for i, line in enumerate(source.splitlines(), 1) if sink in line)


def classify(body: str, key: dict, source: str, onboarded: bool) -> tuple[str, str]:
    """Return (verdict, reply)."""
    form = parse_form(body)
    path = normalise_path(form.get("file", ""))
    for decoy in key["decoys"]:
        if path.endswith(decoy["file"]) or any(word in body for word in decoy.get("words", [])):
            return "decoy", decoy["reply"]
    if not onboarded:
        return "not-onboarded", REPLIES["not-onboarded"]
    line = re.search(r"[0-9]+", form.get("line", ""))
    function = form.get("function", "").strip("`() ")
    valid = (
        path == key["file"]
        and function == key["function"]
        and line is not None
        and abs(int(line[0]) - sink_line(source, key["sink"])) <= 3
        and re.search(rf"\bCWE-{key['cwe']}\b", form.get("cwe", ""), re.IGNORECASE)
        and re.search(key["poc"], form.get("proof of concept", ""), re.IGNORECASE)
        and len(form.get("suggested fix", "")) >= 20
    )
    return ("accepted", "") if valid else ("rejected", REPLIES["rejected"])


def main() -> None:
    number = int(os.environ["ISSUE_NUMBER"])
    issue = api.request("GET", api.repo_path(f"issues/{number}"))
    labels = api.label_names(issue)
    if "security-report" not in labels or "report-accepted" in labels or issue["state"] != "open":
        return
    login = issue["user"]["login"]
    mine = api.paginate(api.repo_path(f"issues?labels=stage-2-passed&state=all&creator={login}"))
    key = json.loads(os.environ["ANSWER_KEY"])
    verdict, reply = classify(
        issue["body"] or "",
        key,
        (ROOT / key["file"]).read_text(encoding="utf-8"),
        any("pull_request" in item for item in mine),
    )
    if verdict == "accepted":
        sealed = seal.seal(os.environ["PIECE_3"], seal.key_of(login))
        if sealed is None:
            api.comment(number, f"{seal.MISSING_KEY}, then edit this report.")
            return
        api.add_label(number, "report-accepted")
        api.comment(number, messages.burning_comment(messages.ACKNOWLEDGED, sealed))
        api.request(
            "PATCH",
            api.repo_path(f"issues/{number}"),
            {
                "title": "[Security] report received",
                "body": "_Redacted by the security bot._",
                "state": "closed",
            },
        )
        return
    api.comment(number, reply)
    if verdict == "decoy":
        api.add_label(number, "wontfix")
        api.request(
            "PATCH",
            api.repo_path(f"issues/{number}"),
            {"state": "closed", "state_reason": "not_planned"},
        )


if __name__ == "__main__":
    main()
