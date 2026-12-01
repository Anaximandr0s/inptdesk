"""Rebuild the README block from pull requests the bot has labelled."""

import base64
import re
import urllib.error

import api

START, END = "<!-- HOF:START -->", "<!-- HOF:END -->"
LOGIN = re.compile(r"[A-Za-z0-9-]{1,39}")


def render(pulls: list[dict]) -> str:
    seen: dict[str, str] = {}
    for pull in sorted(pulls, key=lambda item: item["created_at"]):
        login = pull["user"]["login"]
        if LOGIN.fullmatch(login):
            seen.setdefault(login, (pull["closed_at"] or pull["created_at"])[:10])
    if not seen:
        return "_No one yet. Be the first._"
    rows = [
        f'| <img src="https://github.com/{login}.png?size=48" width="24" alt=""> '
        f"| [@{login}](https://github.com/{login}) | {date} |"
        for login, date in seen.items()
    ]
    return "\n".join(["| | Handle | Joined |", "|---|---|---|", *rows])


def replace_block(readme: str, block: str) -> str:
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n{block}\n{END}{tail}"


def update(verified: dict) -> None:
    # label search lags behind, so the pull request just verified is passed in
    labelled = api.paginate(api.repo_path("issues?labels=stage-2-passed&state=all"))
    block = render([verified, *(item for item in labelled if "pull_request" in item)])
    for attempt in range(5):
        current = api.request("GET", api.repo_path("contents/README.md?ref=main"))
        old = base64.b64decode(current["content"]).decode()
        new = replace_block(old, block)
        if new == old:
            return
        try:
            api.request(
                "PUT",
                api.repo_path("contents/README.md"),
                {
                    "message": "docs(readme): update hall of fame",
                    "content": base64.b64encode(new.encode()).decode(),
                    "sha": current["sha"],
                    "branch": "main",
                },
            )
            return
        except urllib.error.HTTPError as error:
            if error.code != 409 or attempt == 4:
                raise
