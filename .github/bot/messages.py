"""Bot comments that carry something short-lived."""

import time

START_END, ZERO, ONE = "⁠", "​", "‌"
BURN_AFTER = 30 * 60


def embed(cover: str, secret: str) -> str:
    """Spread the bits of `secret` between the words of `cover`."""
    bits = "".join(f"{byte:08b}" for byte in secret.encode())
    payload = START_END + bits.replace("0", ZERO).replace("1", ONE) + START_END
    words = cover.split(" ")
    gaps = len(words) - 1
    size, extra = divmod(len(payload), gaps)
    out, position = [words[0]], 0
    for index, word in enumerate(words[1:]):
        step = size + (index < extra)
        out.append(payload[position : position + step] + " " + word)
        position += step
    return "".join(out)


def burning_comment(cover: str, secret: str, now: float | None = None) -> str:
    stamp = int(time.time() if now is None else now)
    return (
        f"{embed(cover, secret)}\n\n"
        "This message self-destructs in 30 minutes. "
        "Its author can reply `/resend` once.\n\n"
        f"<!--burn:{stamp}-->"
    )


WELCOME = (
    "✅ Tests passed, welcome to the team. Your change was verified against the base tests "
    "and a set of fresh inputs. We close this pull request without merging so that the next "
    "colleague can start from the same ticket. Read the whole message carefully before you "
    "move on. "
    "What it carries is locked to the key in your onboarding ticket."
)

ACKNOWLEDGED = (
    "Thank you, we reproduced the problem and accept your report. The details you sent have "
    "been removed from this thread to protect other users while a fix is prepared. This "
    "acknowledgment is the only receipt you will get, so read it carefully. "
    "What it carries is locked to the key in your onboarding ticket."
)
