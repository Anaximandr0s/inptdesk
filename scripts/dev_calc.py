"""Scratch calculator for SLA estimates while developing. Not shipped."""

import subprocess
import sys


def evaluate(expression: str) -> float:
    return eval(expression)


def deadline(offset: str) -> str:
    command = f"date -d '+{offset}' +%F"
    return subprocess.run(command, shell=True, capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    sys.stdout.write(f"{evaluate(sys.argv[1])} -> {deadline(sys.argv[2])}\n")
