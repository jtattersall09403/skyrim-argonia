"""Words that date something from the moment they are read ("a month ago", "last night", "this morning").

A player hears a line or reads a journal entry whenever they get there, which may be weeks or seasons later, so no
line, journal entry, note, or the intent or claim it is written from, dates a thing from now (owner-bar, "Writing").
A phrase the game itself times, or old history, is listed with its reason in story/data/times_ago_allow.json.

    python -m tools.argonia_world.times_ago check [files]      every text file, or only those named
"""
from __future__ import annotations

import fnmatch
import json
import pathlib
import re
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parents[2]
ALLOW = "story/data/times_ago_allow.json"

_N = r"(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d+|a few|few|some|several|many)"
_UNIT = r"(?:hours?|days?|nights?|weeks?|fortnights?|months?|seasons?)"
PATTERNS = (
    # "long ago" and "years ago" are history, as true next season as today
    r"(?<!\blong )(?<!\byears )(?<!\byear )(?<!\bcenturies )(?<!\bcentury )(?<!\bgenerations )(?<!\bgeneration )(?<!\blong time )(?<!\bsome time )\bago\b",
    r"\byesterday\b",
    r"\blast (?:night|week|month|season|year|spring|summer|autumn|winter)\b(?! of\b)",
    r"\bthis (?:morning|afternoon|week|month|season|year)\b",
    r"\bthe other (?:day|night|morning|evening)\b",
    r"\b(?:these|the) (?:last|past) (?:few )?(?:days|nights|weeks|months)\b",
    rf"\b{_N} {_UNIT} (?:back(?! along)|since)\b",
    rf"\b(?:has|have|'ve)\b[^.?!]{{0,60}}\bfor {_N} (?:days|nights|weeks)\b",
)
TIMED = re.compile("|".join(f"(?:{p})" for p in PATTERNS), re.IGNORECASE)

# The text a player reads or a writer words lines from; every other field of a record is the designer's own.
YAML_KEYS = {"journal", "intent", "claim", "text", "line", "lines", "prompt", "rumour", "rumours", "premise",
             "situation", "said"}
JSONL_KEYS = YAML_KEYS | {"line_text", "prompt_text", "journal_text", "topic_intent"}

# (glob, how it is read): "all" every string, "keys" the strings under the named keys, "plain" every text line.
# A line story under story/design/quests is the designer's account of the truth, dated as it is, and is not read.
SOURCES = (
    ("story/data/quest_lines/*.json", "all"),
    ("newworld/story/quests/*/*.yaml", "keys"),
    ("newworld/story/scenes/*.yaml", "keys"),
    ("newworld/story/talk/*/*.tsv", "plain"),
    ("story/data/db/quest.jsonl", "keys"),
    ("story/data/db/quest_stage.jsonl", "keys"),
    ("story/data/db/quest_topic.jsonl", "keys"),
    ("story/data/db/quest_thing.jsonl", "keys"),
    ("story/design/quests/briefs/*/*.md", "plain"),
)
# Being replaced whole.
SKIP = ("*/quest.main.mn05/*", "story/data/quest_lines/mn05.json", "newworld/story/quests/main/mn05*")


def hits(text: str) -> list[str]:
    """The timed phrases in one piece of text."""
    return [m.group(0) for m in TIMED.finditer(text)]


def mode_of(rel: str) -> str:
    if any(fnmatch.fnmatch(rel, s) for s in SKIP):
        return "none"
    for glob, mode in SOURCES:
        if fnmatch.fnmatch(rel, glob) and rel.count("/") == glob.count("/"):
            return mode
    return "none"


def _strings(node, keys: bool, under: bool = False):
    if isinstance(node, str):
        if under or not keys:
            yield node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from _strings(v, keys, under or k in (JSONL_KEYS if keys else ()))
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v, keys, under)


def texts(path: pathlib.Path, mode: str):
    raw = path.read_text(encoding="utf-8")
    if mode == "plain":
        yield from raw.splitlines()
    elif path.suffix == ".jsonl":
        for row in raw.splitlines():
            if row.strip():
                yield from _strings(json.loads(row), mode == "keys")
    else:
        doc = json.loads(raw) if path.suffix == ".json" else yaml.safe_load(raw)
        yield from _strings(doc, mode == "keys")


def faults(files: list[str] | None = None, root: pathlib.Path = REPO) -> list[str]:
    """`file: "phrase" in "text"` for every timed phrase the allow list does not cover."""
    if files is None:
        files = sorted({str(p.relative_to(root)) for glob, _ in SOURCES for p in root.glob(glob)})
    allow = []
    if (root / ALLOW).is_file():
        allow = json.loads((root / ALLOW).read_text(encoding="utf-8"))["allow"]
    out = []
    for rel in files:
        mode = mode_of(rel)
        if mode == "none" or not (root / rel).is_file():
            continue
        for text in texts(root / rel, mode):
            if not TIMED.search(text):
                continue
            if any(a["file"] == rel and a["text"] in text for a in allow):
                continue
            out.append(f'{rel}: "{", ".join(hits(text))}" in "{text.strip()[:240]}"')
    return list(dict.fromkeys(out))


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "check":
        print(__doc__)
        return 2
    found = faults(argv[1:] or None)
    for f in found:
        print(f)
    print(f"times_ago: {len(found)} timed phrase(s)")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
