"""Re-issue an expired message once, to the author of the thread only."""

import os

import api
import messages
import seal


def which(issue: dict, requester: str) -> tuple[str, str] | None:
    """Return (cover text, secret variable) when a resend is due."""
    labels = api.label_names(issue)
    if issue["user"]["login"] != requester or "resent" in labels:
        return None
    if "pull_request" in issue and "stage-2-passed" in labels:
        return messages.WELCOME, "PIECE_2"
    if "pull_request" not in issue and "report-accepted" in labels:
        return messages.ACKNOWLEDGED, "PIECE_3"
    return None


def main() -> None:
    if os.environ["COMMENT_BODY"].strip() != "/resend":
        return
    number = int(os.environ["ISSUE_NUMBER"])
    issue = api.request("GET", api.repo_path(f"issues/{number}"))
    due = which(issue, os.environ["COMMENT_AUTHOR"])
    if due is None:
        return
    cover, variable = due
    sealed = seal.seal(os.environ[variable], seal.key_of(os.environ["COMMENT_AUTHOR"]))
    if sealed is None:
        api.comment(number, f"{seal.MISSING_KEY}, then send `/resend` again.")
        return
    api.add_label(number, "resent")
    api.comment(number, messages.burning_comment(cover, sealed))


if __name__ == "__main__":
    main()
