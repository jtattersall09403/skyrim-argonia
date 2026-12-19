"""A spoken gift must give its thing: `python3 -m tools.questform.gifts` (exit 1 on a fault).

A topic whose spoken lines (story/data/quest_lines/*.json) or intent (newworld/story/quests/main/*.yaml) say the
speaker gives the player something must carry a give: giveItem, giveGold, put_item, give_ownership or giveContainer in
its `grants`, in the onEnter/results of a stage the topic sets, or a `gives` list on its written info.
One line per fault: quest, topic, the words.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
GIVES = ("giveItem", "grantAbility", "giveGold", "put_item", "give_ownership", "giveContainer")
GIFT = re.compile(
    r"\b(take this|take these|here is your|here's your|here,? take|i give you|i('ll| will) give you|gives? the player|"
    r"gives you|does: gives|this is yours|these are yours|have this|have these|hands? you|hands? the player)\b", re.I)


def _has_give(obj) -> bool:
    return any(g in json.dumps(obj, default=str) for g in GIVES)


def faults_of(quest: dict, lines: dict | None = None) -> list[str]:
    """Faults of one quest record and its written lines (topic id -> {infos: [{lines, gives}]})."""
    lines = lines or {}
    stages = {s.get("id"): s for s in quest.get("stages", [])}
    out = []
    for t in quest.get("topics", []):
        tid = t["id"]
        spoken = []
        for info in lines.get(tid, {}).get("infos", []):
            spoken += [(ln, info) for ln in info.get("lines", [])]
        words = [w for w, _ in spoken if GIFT.search(w)]
        if GIFT.search(t.get("intent", "")):
            words.append(t["intent"])
        if not words:
            continue
        given = (_has_give(t.get("grants", [])) or any(_has_give(stages.get(n, {})) for n in t.get("stages", []))
                 or any(i.get("gives") for _, i in spoken))
        if not given:
            m = GIFT.search(words[0])
            a = max(0, m.start() - 40)
            out.append(f"{quest.get('id')}: {tid}: gift spoken, nothing given: \"{words[0][a:m.end() + 40]}\"")
    return out


def faults(root: Path = REPO) -> list[str]:
    out = []
    for p in sorted((root / "newworld/story/quests/main").glob("*.yaml")):
        quest = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        lp = root / "story/data/quest_lines" / f"{p.stem}.json"
        lines = json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else {}
        out += faults_of(quest, lines)
    return out


BASELINE = REPO / "story/data/gifts_baseline.json"   # faults found when the check began, owed to the records


def new_faults(root: Path = REPO) -> list[str]:
    """Faults not on the baseline: what the gate fails on."""
    base = set(json.loads(BASELINE.read_text())) if BASELINE.exists() else set()
    return [f for f in faults(root) if f not in base]


def main() -> int:
    found = faults()
    print("\n".join(found) if found else "gifts: every spoken gift gives its thing")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
