"""Encrypt a short message to the public key a participant published in their onboarding ticket."""

import base64
import re
import subprocess
import tempfile
from pathlib import Path

import api

PEM = re.compile(
    r"-----BEGIN PUBLIC KEY-----\s+[A-Za-z0-9+/=\s]{100,2000}?-----END PUBLIC KEY-----"
)
MISSING_KEY = (
    "I could not find a usable RSA public key in your onboarding ticket. "
    "Add it as described in `docs/ONBOARDING.md`"
)


def find_key(text: str | None) -> str | None:
    match = PEM.search(text or "")
    return match[0].replace("\r", "") if match else None


def seal(message: str, key: str | None) -> str | None:
    """Return base64 RSA-OAEP ciphertext, or None if the key cannot be used."""
    if key is None:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "key.pem"
        path.write_text(key + "\n", encoding="ascii")
        result = subprocess.run(
            ["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", str(path),
             "-pkeyopt", "rsa_padding_mode:oaep"],
            input=message.encode(),
            capture_output=True,
            timeout=20,
        )  # fmt: skip
    return base64.b64encode(result.stdout).decode() if result.returncode == 0 else None


def key_of(login: str) -> str | None:
    """Newest key among the onboarding tickets this person wrote."""
    tickets = api.paginate(api.repo_path(f"issues?labels=onboarding&state=all&creator={login}"))
    for ticket in sorted(tickets, key=lambda item: item["number"], reverse=True):
        if "pull_request" not in ticket and (key := find_key(ticket["body"])):
            return key
    return None
