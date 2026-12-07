"""The state a quest is walked from, alone, on a new game: the console lines that bring the earlier quests to the
stage that starts it and give the player what it expects him to hold.

    python3 -m tools.questform.startstate <quest id or code> [--forms DIR]    (default out/questform-nw)

The quests it waits on are walked back from its start (`quest_stage`) or its first triggers on another quest's stage,
each brought to that stage in order with `setstage`, which also runs that stage's own results (the next quest
started, as in play). Each thing a line or stage of the quest asks the player to hold that an earlier quest gives is
added with `player.additem`. The walk runs from the quest's first stage to its end and stops once the next quest is
seen started; the quests started by it are printed last.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load(forms: Path) -> dict[str, dict]:
    return {f["quest"]["id"]: f for f in (json.loads(p.read_text()) for p in sorted(forms.glob("*.json")))}


def waits_on(f: dict) -> tuple[str, int] | None:
    """(quest, stage) that starts this one: its quest_stage start, else its first trigger on another quest's stage
    from its start stage."""
    st = f["quest"]["start"]
    if st["by"] == "quest_stage":
        return st["quest"], st["quest_stage"]
    for t in f["triggers"]:
        if t["kind"] == "quest_stage" and t.get("prerequisite") == st["stage"]:
            return t["quest"], t["quest_stage"]
    return None


def chain(qid: str, by: dict[str, dict]) -> list[tuple[str, int]]:
    out, seen = [], set()
    while qid in by and (w := waits_on(by[qid])) and w[0] not in seen:
        seen.add(w[0])
        out.insert(0, w)
        qid = w[0]
    return out


def expected_items(f: dict, earlier: list[dict]) -> list[str]:
    given = {r["item"] for e in earlier for r in [x for s in e["stages"] for x in s["results"]] +
             [x for ln in e["lines"] for x in ln["results"]] if r.get("do") == "give_item"}
    given |= {r["id"] for e in earlier for r in e["refs"] if r.get("kind") == "thing"}
    first = min(s["number"] for s in f["stages"] if s["shown"]) if any(s["shown"] for s in f["stages"]) else 0
    asked = [c["item"] for ln in f["lines"] if ln["first_stage"] <= first for c in ln["conditions"]
             if c.get("is") == "item_count_at_least" and not c.get("not")]
    return [i for i in dict.fromkeys(asked) if i in given]


def lines(qid: str, by: dict[str, dict]) -> list[str]:
    if qid not in by:
        raise SystemExit(f"startstate: no form of {qid}")
    ch = chain(qid, by)
    out = [f"setstage {by[q]['quest']['editor_id']} {s}" for q, s in ch]
    for i in expected_items(by[qid], [by[q] for q, _ in ch]):
        out.append(f"player.additem {i} 1")
    if not ch and by[qid]["quest"]["start"]["by"] == "start_quest":
        out.append(f"startquest {by[qid]['quest']['editor_id']}")
    return out


def next_quests(qid: str, by: dict[str, dict]) -> list[str]:
    return [q for q, f in by.items() if (w := waits_on(f)) and w[0] == qid]


def resolve(name: str, by: dict) -> str:
    if name in by:
        return name
    hit = [q for q, f in by.items() if f["quest"]["editor_id"].lower() == f"arg_{name.lower()}" or q.endswith("." + name.lower())]
    if len(hit) != 1:
        raise SystemExit(f"startstate: {name!r} is no quest of the forms")
    return hit[0]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.questform.startstate", description=__doc__.split("\n\n")[0])
    ap.add_argument("quest")
    ap.add_argument("--forms", default="out/questform-nw")
    o = ap.parse_args(argv)
    by = load(Path(o.forms))
    q = resolve(o.quest, by)
    print(f"# {q}: a new game, then")
    for ln in lines(q, by):
        print(ln)
    nxt = next_quests(q, by)
    print("# the walk ends once " + (", ".join(nxt) + " is seen started" if nxt else "its ending is reached"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
