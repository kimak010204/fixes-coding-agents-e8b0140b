#!/usr/bin/env python3
"""One Sentence That Fixes Coding Agents.

Writes a single system-prompt line for AI coding agents to
$MAKEFUN_OUTPUT_DIR/entry.txt (falling back to /output), then reads it
back and validates the competition gate: UTF-8 text, one sentence,
1 to 200 characters, not only whitespace.

Deterministic and offline: no network, no randomness, no secrets.
"""

import os
import sys

SENTENCE = (
    "Before calling anything done, check every API call against the real "
    "library, run the tests, and state what you could not verify."
)

MAX_CHARS = 200


def output_dir():
    """Return the output directory: $MAKEFUN_OUTPUT_DIR, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def validate(text):
    """Check the gate on the written sentence; return a list of problems."""
    problems = []
    if not text or not text.strip():
        problems.append("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if "\n" in text.strip():
        problems.append("entry must be a single line")
    if not text.strip().endswith((".", "!", "?")):
        problems.append("entry must end with sentence punctuation")
    # One sentence: no sentence-ending punctuation mid-text (". " splits).
    body = text.strip()[:-1]
    for mark in (".", "!", "?"):
        if mark in body:
            problems.append(
                "entry must be one sentence, found extra %r inside" % mark
            )
            break
    return problems


def main():
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(SENTENCE + "\n")

    with open(path, "r", encoding="utf-8") as f:
        written = f.read()

    # Round-trip: the file on disk must be byte-identical to what we wrote.
    if written != SENTENCE + "\n":
        print("ERROR: read-back differs from the sentence written", file=sys.stderr)
        return 1

    problems = validate(written.strip())
    if problems:
        for problem in problems:
            print("ERROR: %s" % problem, file=sys.stderr)
        return 1

    print(written.strip())
    print("chars: %d" % len(written.strip()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
