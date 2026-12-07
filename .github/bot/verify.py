"""Trusted half of pull request verification: rules, reply, label, close."""

import os
import re
import urllib.error

import api
import hall_of_fame
import messages
import seal

MAX_CHANGED_LINES = 200
INSTALL = re.compile(r"python -m pip install -e [\"']?\.")
WRONG_INSTALL = "pip install -r requirements.txt"


def linked_ticket(body: str | None) -> int | None:
    text = re.sub(r"<!--.*?-->", "", body or "", flags=re.DOTALL)
    match = re.search(r"\bcloses\s+#([0-9]{1,9})\b", text, flags=re.IGNORECASE)
    return int(match[1]) if match else None


def allowed(path: str) -> bool:
    return path in ("src/inptdesk/parser.py", "README.md") or path.startswith("docs/")


def problems(
    author: str,
    ticket: dict | None,
    files: list[dict],
    readme: str,
    passed: bool,
    sealed: bool,
) -> list[str]:
    found = []
    if not passed:
        found.append("The INPT-12 checks do not pass yet. See the workflow log.")
    if (
        ticket is None
        or "pull_request" in ticket
        or ticket["user"]["login"] != author
        or not (
            "onboarding" in api.label_names(ticket) or ticket["title"].startswith("[Onboarding]")
        )
    ):
        found.append("The description must say `Closes #N`, where N is your own onboarding ticket.")
    names = [name for f in files for name in (f["filename"], f.get("previous_filename")) if name]
    if not all(allowed(name) for name in names):
        found.append("Only `src/inptdesk/parser.py`, `README.md` and `docs/` may change.")
    if sum(f["additions"] + f["deletions"] for f in files) > MAX_CHANGED_LINES:
        found.append(f"Keep the change under {MAX_CHANGED_LINES} lines.")
    if not INSTALL.search(readme) or WRONG_INSTALL in readme:
        found.append("The install instructions in `README.md` are still not right.")
    if not sealed:
        found.append(f"{seal.MISSING_KEY}, then edit this pull request.")
    return found


def optional(path: str, **kwargs):
    try:
        return api.request("GET", path, **kwargs)
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return None
        raise


def main() -> None:
    number = int(os.environ["PR_NUMBER"])
    sha = os.environ["HEAD_SHA"]
    pull = api.request("GET", api.repo_path(f"pulls/{number}"))
    if (
        pull["state"] != "open"
        or pull["head"]["sha"] != sha
        or "stage-2-passed" in api.label_names(pull)
    ):
        return
    author = pull["user"]["login"]
    ticket_number = linked_ticket(pull["body"])
    ticket = optional(api.repo_path(f"issues/{ticket_number}")) if ticket_number else None
    readme = optional(
        api.repo_path(f"contents/README.md?ref={sha}", pull["head"]["repo"]["full_name"]), raw=True
    )
    key = seal.find_key(ticket["body"]) if ticket else None
    sealed = seal.seal(os.environ["PIECE_2"], key)
    found = problems(
        author,
        ticket,
        api.paginate(api.repo_path(f"pulls/{number}/files")),
        readme or "",
        os.environ.get("PASSED") == "true",
        sealed is not None,
    )
    if found:
        bullets = "\n".join(f"- {item}" for item in found)
        api.comment(number, f"Not ready to pass yet:\n\n{bullets}\n\nPush a fix or edit this PR.")
        return
    api.add_label(number, "stage-2-passed")
    api.comment(number, messages.burning_comment(messages.WELCOME, sealed))
    closed = api.request("PATCH", api.repo_path(f"pulls/{number}"), {"state": "closed"})
    api.request("PATCH", api.repo_path(f"issues/{ticket_number}"), {"state": "closed"})
    hall_of_fame.update(closed)


if __name__ == "__main__":
    main()
