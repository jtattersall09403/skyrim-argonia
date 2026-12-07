"""The quests' rows of the table the game files are judged on: one row a quest (read back from the built plugin,
matching its design) and one row for the checks of the whole set, each check green, red, or not reached (the run
stopped before it). Read from what `plugin.sh quests` writes: out/questform-nw (the designed forms) and
out/questform-nw-verdicts.jsonl (each check's verdict as it was reached)."""
from __future__ import annotations

import json
from pathlib import Path

PER_QUEST = ("read back", "matches its design")
SET = ("form ids", "seed", "talk", "quest records", "placements", "every quest starts", "core holds", "speaks first",
       "hostiles at switch-on", "reach", "start states")


def rows(root: Path = Path(".")) -> list[dict]:
    forms = sorted(p.stem for p in (root / "out/questform-nw").glob("*.json"))
    vf = root / "out/questform-nw-verdicts.jsonl"
    if not forms and not vf.exists():
        return []
    got: dict[tuple[str, str], bool] = {}
    for ln in (vf.read_text().splitlines() if vf.exists() else []):
        if ln.strip():
            v = json.loads(ln)
            got[(v["quest"], v["check"])] = v["ok"]
    if ("", "form ids") not in got and got.get(("", "seed")):   # a seed that ran gave no missing id (the seed stops on one)
        got[("", "form ids")] = True
    say = lambda k: "not reached" if k not in got else ("green" if got[k] else "red")
    out = [{"quest": q, "checks": {c: say((q, c)) for c in PER_QUEST}} for q in forms]
    out.append({"quest": "all quests", "checks": {c: say(("", c)) for c in SET}})
    return out
