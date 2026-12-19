#!/usr/bin/env python3
"""The places a quest change itself touches, from a list of changed paths on stdin: a place counts only where a file
a quest reads or places into was changed (its quest spots, promises, people, a room's references, its stock). A
place changed in other ways (its walks, its plan, its ground) is another lane's place work, judged by
check_my_place.sh, and the quest check takes it from the shared test's plans.

    git diff --name-only ... | python3 tooling/quest_places.py      prints the place ids, one line, space separated
"""
from __future__ import annotations

import re
import sys

QUEST_FILES = re.compile(
    r"^newworld/places/(?P<place>[^/]+)/(quests\.jsonl|promises\.jsonl|people\.jsonl|states\.jsonl"
    r"|spaces/[^/]+/refs\.jsonl|stock[^/]*)$")


def quest_places(paths) -> list[str]:
    return sorted({m["place"] for p in paths if (m := QUEST_FILES.match(p.strip()))})


if __name__ == "__main__":
    print(" ".join(quest_places(sys.stdin)))
