"""The journal records every way a person tells (owner, #131 item 18).

A stage that sends the player to another place (`sends`) is told by the topics in `sends.lines`; its journal entry
(`journalText`) writes the route down with the landmarks the line gave. A person who tells a way where no stage sends
(a root-tender at the landing) moves the quest to a `told` stage whose journal carries that way.

    python3 -m tools.questform.journal_ways [record.yaml ...]     exit 1 on a sending stage whose journal has none of
                                                                  the landmarks of the way its lines tell
"""
from __future__ import annotations

import re
import sys

from tools.questform import directions as D

# What a way is told by: a landmark noun a walker meets in order.
LANDMARKS = {
    "road", "lane", "street", "path", "track", "signpost", "bridge", "ford", "fork", "stream", "creek", "river",
    "bank", "ruin", "longhouse", "knoll", "marsh", "gate", "door", "hall", "banner", "platform", "weir", "landing",
    "quay", "shore", "coast", "walkway", "walkways", "square", "tree", "hist", "rootworm", "boat", "coach", "lamps",
    "throne", "market", "pool", "hill", "island", "lantern",
}


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", (text or "").lower()))


def names(text: str) -> set[str]:
    """Capitalised words that do not open a sentence: the places and persons a way passes."""
    out = set()
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]+(?:-[A-Za-z]+)*)", text or ""):
        out.add(m.group(1).lower())
    return out


def landmarks(line: str) -> set[str]:
    return (words(line) & LANDMARKS) | names(line)


def told_lines(q: dict, s: dict, code: str) -> str:
    """The lines whose telling a stage's journal records: a sending stage's `sends.lines`, and for a `told` stage the
    topics whose hearing moves the quest to it."""
    sd = s.get("sends")
    if sd and not sd.get("back"):
        return " ".join(D.line_text(r, code) or "" for r in sd.get("lines") or [])
    if s.get("told") is None:
        return ""
    out = []
    for p in q.get("stages") or []:
        for sc in p.get("successors") or []:
            h = (sc.get("when") or {}).get("topicHeardFrom")
            if sc.get("to") == s["id"] and h:
                out.append(D.line_text(f"{h[0]}@{h[1]}", code) or "")
    return " ".join(out)


def faults(q: dict) -> list[str]:
    code = q.get("code", q["id"])
    out = []
    for s in q.get("stages") or []:
        want = landmarks(told_lines(q, s, code))
        if not want:
            continue
        have = words(s.get("journalText")) | names(s.get("journalText") or "")
        need = min(2, len(want))
        got = want & have
        if len(got) < need:
            out.append(f"{code} stage {s['id']}: the journal has {len(got)} of the landmarks its lines tell "
                       f"(needs {need}; lines have {', '.join(sorted(want)[:12])}): write the route as told")
    return out


def run(paths: list[str]) -> int:
    recs = [D.load(p) for p in D.records(paths)]
    bad = [f for q in recs for f in faults(q)]
    for f in bad:
        print(f)
    print(f"journal_ways: {len(bad)} fault(s) over {len(recs)} record(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
