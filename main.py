#!/usr/bin/env python3
"""Unsent-draft checker for the one line to the boss.

The line is the message typed, stared at, and never sent.  This
script reads it from entry.txt, audits it like a calendar invite
that went wrong, and only then files it to /output/entry.txt.
"""

import os
import sys
from pathlib import Path

DESK = Path(__file__).resolve().parent
DRAFT = DESK / "entry.txt"
OUTBOX = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
GATE_CHARS = 200
# The scene must stay concrete: a door, a deflection, dumped work.
REQUIRED_PROPS = ("open door", "circle back", "action items", "quick chat")


def read_draft() -> str:
    raw = DRAFT.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("draft carries a BOM; the boss would notice")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("draft ends with a stray newline; trim it")
    return raw.decode("utf-8")


def audit_invite(line: str) -> list[str]:
    flags = []
    if "\n" in line:
        flags.append("one line only; a paragraph looks like a resignation")
    if len(line) > GATE_CHARS:
        flags.append(f"draft runs {len(line)} chars, gate is {GATE_CHARS}")
    lowered = line.lower()
    for prop in REQUIRED_PROPS:
        if prop not in lowered:
            flags.append(f"the scene lost its {prop!r}")
    if line.count("'") % 2:
        flags.append("unbalanced quotes; somebody is still talking")
    if not line.endswith("?'"):
        flags.append("must close on the dreaded 'quick chat?' invite")
    if "you" not in lowered or " I " not in line:
        flags.append("needs both the boss (you) and the victim (I)")
    if "  " in line or line != line.strip():
        flags.append("double spaces look like a draft, not a send")
    if not 15 <= len(line.split()) <= 35:
        flags.append("too terse to sting or too long to land in one read")
    return flags


def main() -> int:
    line = read_draft()
    flags = audit_invite(line)
    if flags:
        for flag in flags:
            print(f"do not send: {flag}", file=sys.stderr)
        return 1
    OUTBOX.mkdir(parents=True, exist_ok=True)
    (OUTBOX / "entry.txt").write_text(line, encoding="utf-8")
    print(f"unsent draft filed: {len(line)}/{GATE_CHARS} chars, "
          f"{line.count(' ')+1} words, zero consequences (so far)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
