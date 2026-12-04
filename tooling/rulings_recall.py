#!/usr/bin/env python3
"""Put the owner's standing rulings in front of an agent at the moment it gives or receives an order.

    tooling/rulings_recall.py "<order text>"   the up to 6 live rulings whose trigger words the text hits
    tooling/rulings_recall.py --hook           Claude Code hook: reads the hook's stdin JSON (an Agent or
                                               SendMessage call, or the owner's prompt) and returns the matches
                                               as additional context; one ruling is not repeated to a session
                                               within 30 minutes; nothing printed when nothing matches
    tooling/rulings_recall.py --audit          fails if a ruling section of docs/owner-rulings.md is dated on or
                                               after the index's last date and no index row carries its date

The index is docs/rulings-index.jsonl, one row per standing ruling: id, date, words (the owner's own), rule,
tags, triggers, source, status ("live" or "superseded: ..."). A ruling is indexed the day it is recorded.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "docs" / "rulings-index.jsonl"
RULINGS_MD = ROOT / "docs" / "owner-rulings.md"
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "rulings-recall-seen.json"
MAX, WORDS, REPEAT_S, MIN_SCORE = 6, 30, 30 * 60, 2


def load(path: Path = INDEX) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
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


def _seen_filter(session: str, rows: list[dict], now: float) -> list[dict]:
    try:
        seen = json.loads(STATE.read_text())
    except (OSError, ValueError):
        seen = {}
    seen = {s: {i: t for i, t in d.items() if now - t < REPEAT_S} for s, d in seen.items()}
    seen = {s: d for s, d in seen.items() if d}
    mine = seen.setdefault(session, {})
    fresh = [r for r in rows if r["id"] not in mine]
    for r in fresh:
        mine[r["id"]] = now
    try:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(seen))
    except OSError:
        pass
    return fresh


def hook_text(event: dict) -> str:
    ti = event.get("tool_input") or {}
    parts = [event.get("prompt"), ti.get("prompt"), ti.get("message"), ti.get("description"), ti.get("summary")]
    return "\n".join(p if isinstance(p, str) else json.dumps(p) for p in parts if p)


def hook(stdin: str, now: float | None = None) -> str:
    try:
        event = json.loads(stdin or "{}")
        text = hook_text(event)
        if not text:
            return ""
        rows = _seen_filter(event.get("session_id") or "none", recall(text), now or time.time())
    except Exception:  # a hook never stops the order
        return ""
    note = render(rows)
    if not note:
        return ""
    name = event.get("hook_event_name") or "PreToolUse"
    return json.dumps({"hookSpecificOutput": {"hookEventName": name, "additionalContext": note}})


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
    if argv[:1] == ["--hook"]:
        out = hook(sys.stdin.read())
        if out:
            print(out)
        return 0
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
