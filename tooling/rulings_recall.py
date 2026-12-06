#!/usr/bin/env python3
"""Put the owner's standing rulings in front of an agent at the moment it gives or receives an order.

    tooling/rulings_recall.py "<order text>"   the up to 6 live rulings whose trigger words the text hits
    tooling/rulings_recall.py --audit          fails if a ruling section of docs/owner-rulings.md is dated on or
                                               after the index's last date and no index row carries its date

The index is docs/rulings-index.jsonl, one row per standing ruling: id, date, words (the owner's own), rule,
tags, triggers, source, status ("live" or "superseded: ..."). A ruling is indexed the day it is recorded.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "docs" / "rulings-index.jsonl"
RULINGS_MD = ROOT / "docs" / "owner-rulings.md"
MAX, WORDS, MIN_SCORE = 6, 30, 2


NEEDED = ("id", "rule", "words", "source")


def load(path: Path = INDEX) -> list[dict]:
    """The index's rows; a row missing a needed field is refused with its line and id."""
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            row = json.loads(line)
            missing = [k for k in NEEDED if not row.get(k)]
            if missing:
                raise SystemExit(f"{path.name}:{n} ({row.get('id', '?')}): no {', '.join(missing)}; "
                                 "every row carries id, rule, words and source")
            rows.append(row)
    return rows


def _rx(trigger: str) -> re.Pattern:
    """A trigger matches at a word start and may take a short ending (script -> scripted, scripts)."""
    words = [re.escape(w) for w in trigger.lower().split()]
    return re.compile(r"(?<![a-z0-9])" + r"[\s\-']+".join(words) + r"[a-z]{0,3}(?![a-z0-9])")


_CACHE: dict[str, re.Pattern] = {}


def score(text: str, row: dict) -> tuple[int, list[str]]:
    """A phrase (two words or more) scores 2, a single word 1; a ruling surfaces at MIN_SCORE."""
    hits, total = [], 0
    for t in row.get("triggers") or []:
        rx = _CACHE.get(t) or _CACHE.setdefault(t, _rx(t))
        if rx.search(text):
            hits.append(t)
            total += 2 if " " in t.strip() else 1
    return total, hits


def recall(text: str, rows: list[dict] | None = None, k: int = MAX) -> list[dict]:
    rows = load() if rows is None else rows
    text = " " + text.lower().replace("’", "'") + " "
    found = []
    for r in rows:
        if not str(r.get("status", "live")).startswith("live"):
            continue
        s, hits = score(text, r)
        if s >= MIN_SCORE:
            found.append((s, r.get("date") or "", r, hits))
    found.sort(key=lambda f: (f[0], f[1]), reverse=True)
    return [f[2] for f in found[:k]]


def _short(s: str, n: int = WORDS) -> str:
    w = s.split()
    return s if len(w) <= n else " ".join(w[:n]) + "..."


def render(rows: list[dict]) -> str:
    if not rows:
        return ""
    out = ["Owner rulings that bear on this order (obey them; full text at the source):"]
    for r in rows:
        out.append(f"- {r['rule']} Owner: \"{_short(r['words'], 20)}\" ({r['source']})")
    return "\n".join(out)


def audit(rows: list[dict] | None = None, md: Path = RULINGS_MD) -> list[str]:
    rows = load() if rows is None else rows
    dates = {r.get("date") for r in rows if r.get("date")}
    last = max(dates) if dates else "0000"
    bad = []
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2})([^\n]*)", md.read_text(encoding="utf-8"), re.M):
        d = m.group(1)
        if d >= last and d not in dates:
            bad.append(f"ruling section '## {d}{m.group(2)[:60]}' has no row in docs/rulings-index.jsonl "
                       "(index it the day it is recorded)")
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] == ["--audit"]:
        bad = audit()
        for b in bad:
            print("FAIL", b)
        print(f"rulings index audit: {'PASS' if not bad else f'{len(bad)} unindexed'}")
        return 1 if bad else 0
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    note = render(recall(" ".join(argv)))
    if note:
        print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
