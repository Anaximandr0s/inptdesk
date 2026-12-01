"""Minimal GitHub REST client. Response bodies are never logged."""

import json
import os
import urllib.request

API = "https://api.github.com"
BOT = "github-actions[bot]"


def repo_path(suffix: str, repo: str | None = None) -> str:
    return f"/repos/{repo or os.environ['GITHUB_REPOSITORY']}/{suffix}"


def request(method: str, path: str, body=None, *, raw=False, token=None):
    headers = {
        "Authorization": f"Bearer {token or os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
        "User-Agent": "inptdesk-bot",
    }
    data = None if body is None else json.dumps(body).encode()
    call = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(call, timeout=30) as response:
        payload = response.read()
    if raw:
        return payload.decode("utf-8", errors="replace")
    return json.loads(payload) if payload else None


def paginate(path: str) -> list:
    joiner = "&" if "?" in path else "?"
    items: list = []
    page = 1
    while True:
        batch = request("GET", f"{path}{joiner}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def comment(number: int, text: str) -> None:
    request("POST", repo_path(f"issues/{number}/comments"), {"body": text})


def add_label(number: int, label: str) -> None:
    request("POST", repo_path(f"issues/{number}/labels"), {"labels": [label]})


def label_names(issue: dict) -> set[str]:
    return {label["name"] for label in issue["labels"]}
