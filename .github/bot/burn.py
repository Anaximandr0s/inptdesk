"""Delete expired bot messages and put accepted reports away."""

import logging
import os
import re
import time
from datetime import datetime

import api
import messages

MARKER = re.compile(r"<!--burn:([0-9]+)-->")
LOCK_AFTER = 24 * 3600


def expired(comment: dict, now: float) -> bool:
    if comment["user"]["login"] != api.BOT:
        return False
    match = MARKER.search(comment["body"])
    return bool(match) and now - int(match[1]) >= messages.BURN_AFTER


def age(timestamp: str, now: float) -> float:
    return now - datetime.fromisoformat(timestamp.replace("Z", "+00:00")).timestamp()


def delete_issue(node_id: str, token: str) -> None:
    result = api.request(
        "POST",
        "/graphql",
        {
            "query": "mutation($id: ID!) { deleteIssue(input: {issueId: $id}) "
            "{ clientMutationId } }",
            "variables": {"id": node_id},
        },
        token=token,
    )
    if result.get("errors"):
        raise RuntimeError("deleteIssue failed: check the BOT_PAT permissions")


def main() -> None:
    now = time.time()
    deleted = 0
    for item in api.paginate(api.repo_path("issues/comments")):
        if expired(item, now):
            api.request("DELETE", api.repo_path(f"issues/comments/{item['id']}"))
            deleted += 1
    pat = os.environ.get("BOT_PAT")
    for issue in api.paginate(api.repo_path("issues?labels=report-accepted&state=closed")):
        closed_for = age(issue["closed_at"], now)
        if pat and closed_for >= messages.BURN_AFTER:
            delete_issue(issue["node_id"], pat)
        elif not pat and not issue["locked"] and closed_for >= LOCK_AFTER:
            api.request("PUT", api.repo_path(f"issues/{issue['number']}/lock"))
    logging.info("deleted %d expired comments", deleted)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
