#!/usr/bin/env python3
"""The places a quest change itself touches, from a list of changed paths on stdin: a place counts only where a file
a quest reads or places into was changed (its quest spots, promises, people, a room's references, its stock), or where
a changed quest record's placements point (an anchor's place, a place ref's form key). A
place changed in other ways (its walks, its plan, its ground) is another lane's place work, judged by
check_my_place.sh, and the quest check takes it from the shared test's plans.

    git diff --name-only ... | python3 tooling/quest_places.py      prints the place ids, one line, space separated
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PLACES = Path("newworld/places")

QUEST_FILES = re.compile(
    r"^newworld/places/(?P<place>[^/]+)/(quests\.jsonl|promises\.jsonl|people\.jsonl|states\.jsonl"
    r"|spaces/[^/]+/refs\.jsonl|stock[^/]*)$")


QUEST_RECORD = re.compile(r"^newworld/story/quests/[^/]+/[^/]+\.yaml$")


def placed_in(record: str) -> set[str]:
    """The places a changed quest record's placements point at: each anchor's place and each place ref's form key
    prefix (`<place>:<kind>:<key>`); a record that cannot be read points at none."""
    import yaml
    try:
        rec = yaml.safe_load(open(record, encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return set()
    out = set()
    for p in rec.get("placements") or []:
        place = (p.get("anchor") or {}).get("place")
        if place:
            out.add(place)
        fk = str(p.get("formKey") or "")
        if fk.count(":") >= 2 and not fk.split(":")[0].endswith((".esp", ".esm")):
            out.add(fk.split(":")[0])
    return out


def quest_places(paths, places: Path = PLACES) -> list[str]:
    """A record's placement into a place with no draft yet (no place.json) counts for nothing: there is nothing of it to
    build, and refresh cannot make it."""
    paths = [p.strip() for p in paths]
    found = {m["place"] for p in paths if (m := QUEST_FILES.match(p))}
    for p in paths:
        if QUEST_RECORD.match(p):
            found |= {pid for pid in placed_in(p) if (places / pid / "place.json").exists()}
    return sorted(found)


if __name__ == "__main__":
    print(" ".join(quest_places(sys.stdin)))
