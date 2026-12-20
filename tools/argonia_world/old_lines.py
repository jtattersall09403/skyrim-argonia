"""Lines already on main when the owner ruled (chat, 2026-12-20): "leave all the previous lines as they are, they're not
too bad. I don't ever want to rewrite them. Rulings apply to new dialogue going forward."

Each line's key (its words, whitespace folded) is listed once in .claude/skills/dialogue-write/baseline.txt; every
dialogue check (lint.py per line, --set and --phrases; personality gimmicks and lengths; echoes) passes over a listed
line and judges a new or changed one, whose key is new. The list is written once (`lint.py --write-baseline .`) and
never grown, so no line written after the ruling escapes a check.
"""
import functools
import hashlib
import pathlib

BASELINE = pathlib.Path(__file__).resolve().parents[2] / ".claude" / "skills" / "dialogue-write" / "baseline.txt"


def line_key(text: str) -> str:
    return hashlib.sha1(" ".join(text.split()).encode()).hexdigest()[:16]


@functools.lru_cache(maxsize=1)
def baseline() -> frozenset:
    return frozenset(BASELINE.read_text().split()) if BASELINE.exists() else frozenset()


def is_old(text: str) -> bool:
    """A line on main before the 2026-12-20 ruling: never judged by a rule, never sent back to be rewritten."""
    return line_key(text) in baseline()
