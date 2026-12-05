#!/usr/bin/env python3
"""Mark a step of the work pile done (or open again) in docs/work-status.jsonl, which the time-left dashboard reads.

    python3 tooling/work_status.py start <item> --evidence "<the lane or job>"   when the step begins (its real
                                                    duration, start to done, then times its kind)
    python3 tooling/work_status.py done <item> --evidence "<what shows it: a commit, a job, a walk sheet>"
    python3 tooling/work_status.py open <item> --evidence "<why it is open again>"
    python3 tooling/work_status.py list [category]      each item of the pile with its state

Item ids are those of tooling/work_pile.json, expanded (quest:MN01:built, station:pg05, talk:helstrom:seen).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import projection as P  # noqa: E402


def mark(item: str, state: str, evidence: str, repo: Path = P.ROOT, at: str | None = None) -> dict:
    ids = {i["id"] for i in P.load_pile(repo)["items"]}
    if item not in ids:
        raise SystemExit(f"work_status: no pile item {item!r} (python3 tooling/work_status.py list)")
    if not evidence.strip():
        raise SystemExit("work_status: name the evidence")
    row = {"item": item, "state": state, "evidence": evidence.strip(),
           "at": at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with (repo / "docs" / "work-status.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("start", "done", "open", "list"))
    ap.add_argument("item", nargs="?")
    ap.add_argument("--evidence", default="")
    a = ap.parse_args(argv)
    if a.verb == "list":
        pile = P.load_pile(P.ROOT)
        done = P.pile_done(P.ROOT, pile)
        for i in pile["items"]:
            if not a.item or i["category"] == a.item:
                print(f"{'done' if i['id'] in done else 'open':5} {i['category']:9} {i['id']:28} {i['what']}")
        return 0
    if not a.item:
        ap.error("name the item")
    print(json.dumps(mark(a.item, a.verb, a.evidence)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
