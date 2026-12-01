"""Decide whether a pull request fixes the parser without trusting anything it runs.

The pull request's code only receives inputs. Expected answers stay out here.
"""

import json
import os
import random
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IMAGE = "inptdesk-judge:local"
PARSER = "src/inptdesk/parser.py"
ROOT = Path(__file__).resolve().parents[2]


def build_cases(rng: random.Random, count: int = 40) -> list[tuple[str, list | str]]:
    def prefix() -> str:
        return "".join(rng.choice((c, c.lower())) for c in "INPT")

    def ticket(year: int, width: int, number: int) -> str:
        return f"{prefix()}-{year}-{number:0{width}d}"

    cases: list[tuple[str, list | str]] = []
    for year in [2000, 2099] + [rng.randint(2000, 2099) for _ in range(count)]:
        width = rng.choice((4, 5))
        number = rng.randint(1, 10**width - 1)
        cases.append((ticket(year, width, number), [year, number]))
    for _ in range(count):
        year, number = rng.randint(2000, 2099), rng.randint(1, 999)
        good = ticket(year, 4, number)
        cases += [
            (ticket(rng.choice((1999, 2100)), 4, number), "invalid"),
            (ticket(year, 3, number), "invalid"),
            (ticket(year, 6, number), "invalid"),
            (rng.choice((f" {good}", f"{good}\n", f"{good}x", f"X{good}")), "invalid"),
        ]
    rng.shuffle(cases)
    return cases


def sandbox(workdir: Path, command: list[str], stdin: str = "") -> subprocess.CompletedProcess:
    name = f"judge-{secrets.token_hex(8)}"
    docker = [
        "docker", "run", "--rm", "-i", "--name", name,
        "--network", "none", "--read-only", "--tmpfs", "/tmp:size=32m",
        "--memory", "256m", "--memory-swap", "256m", "--cpus", "1", "--pids-limit", "128",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "-v", f"{workdir}:/work:ro", "-w", "/work",
        "-e", "PYTHONPATH=/work/src", "-e", "PYTHONDONTWRITEBYTECODE=1",
        IMAGE, *command,
    ]  # fmt: skip
    try:
        return subprocess.run(
            docker, input=stdin, capture_output=True, text=True, errors="replace", timeout=60
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return subprocess.CompletedProcess(docker, 124, "", "time limit exceeded")


def assemble(workdir: Path, parser_source: bytes) -> None:
    """Base tests and sources, plus the one file the pull request may change."""
    for folder in ("src", "tests", "examples"):
        shutil.copytree(ROOT / folder, workdir / folder)
    shutil.copy(ROOT / "pyproject.toml", workdir)
    shutil.copy(ROOT / ".github/bot/runner.py", workdir)
    (workdir / PARSER).write_bytes(parser_source)
    for path in [workdir, *workdir.rglob("*")]:
        path.chmod(0o755 if path.is_dir() else 0o644)


def show_untrusted(text: str) -> None:
    """Print sandbox output without letting it issue GitHub workflow commands."""
    token = secrets.token_hex(16)
    sys.stdout.write(f"::stop-commands::{token}\n{text[-6000:]}\n::{token}::\n")
    sys.stdout.flush()


def judge(parser_source: bytes) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        assemble(workdir, parser_source)
        tests = sandbox(workdir, ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"])
        show_untrusted(tests.stdout + tests.stderr)
        cases = build_cases(random.SystemRandom())
        probe = sandbox(workdir, ["python", "runner.py"], json.dumps([raw for raw, _ in cases]))
    lines = probe.stdout.strip().splitlines()
    try:
        answers = json.loads(lines[-1]) if lines else None
    except json.JSONDecodeError:
        answers = None
    correct = answers == [expected for _, expected in cases]
    sys.stdout.write(f"\nbase tests: {tests.returncode == 0}, random inputs: {correct}\n")
    return tests.returncode == 0 and probe.returncode == 0 and correct


def main() -> None:
    repo, sha = sys.argv[1], sys.argv[2]
    shown = subprocess.run(["git", "-C", repo, "show", f"{sha}:{PARSER}"], capture_output=True)
    passed = shown.returncode == 0 and judge(shown.stdout)
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as output:
        output.write(f"passed={str(passed).lower()}\n")
    sys.stdout.write(f"passed={str(passed).lower()}\n")


if __name__ == "__main__":
    main()
