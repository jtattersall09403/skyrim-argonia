"""Ask around: who would know a place a quest sends the player to (docs/design/blocks.md, "Ask around").

    python3 -m tools.questform.askaround pick <record.yaml> <stage>    the people the rule picks, with their routes

While a stage sends the player to place P (its `sends`), people who would know P hold a topic named for it and tell
their own way there from where they live. The rule, over the drafted places (a place's people exist only once it is
drafted; a place not yet drafted is listed as owed, and its people pick the topic up when it is):

1. places in order: P itself, if its people would talk to the player (not a hostile camp); then the place the player
   is sent from and every stop or place the `sends` routes pass; then the places within ASK_M of P where the line has
   already taken the player, nearest first; then the other places within ASK_M, nearest first;
2. in each place, the travel operators, innkeepers and merchants first, then residents, then guards;

never a person of the quest's cast (their core exchange speaks for them), at most PER_PLACE a place and MOST in all.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.questform import directions as D

PEOPLE = D.REPO / "newworld/sources/people"
ASK_M = 1200.0
PER_PLACE = 2
MOST = 4
FIRST = ("innkeeper", "boatman", "root-tender", "carter", "merchant", "trader")


def people(pid: str) -> list[dict]:
    p = PEOPLE / f"{pid}.json"
    return json.loads(p.read_text(encoding="utf-8"))["people"] if p.exists() else []


def hostile(pid: str) -> bool:
    kind = D.world()[0].get(pid, {}).get("place_kind_id", "")
    return kind.startswith("tribal-camp") or kind in ("bandit-camp", "lair")


def pick(sd: dict, cast: set[str], been: set[str] = frozenset()) -> tuple[list[dict], list[str]]:
    """(the people picked, each {place, person, name, role, metres}; the places within reach not yet drafted)."""
    places = D.world()[0]
    to = sd["to"]
    near = sorted((D.straight(p, to)[0], p) for p in places if p != to and D.straight(p, to)[0] <= ASK_M
                  and places[p].get("population"))
    on_way = [sd["from"]] + [leg["to"] for legs in sd.get("routes") or [] for leg in legs if leg.get("to")]
    order = ([] if hostile(to) else [to]) + [p for p in on_way if p != to and p in places]
    order += [p for _, p in near if p not in order and p in been]   # where the player has been first
    order += [p for _, p in near if p not in order]
    out: list[dict] = []
    for p in order:
        if len(out) >= MOST:
            break
        if not D.drafted(p):
            continue
        folk = [x for x in people(p) if not x.get("cast") and x.get("cast") not in cast]
        folk.sort(key=lambda x: (0 if (x.get("role") or "") in FIRST else 1 if x.get("role") == "resident" else 2,
                                 x["name"]))
        for person in folk[:min(PER_PLACE, MOST - len(out))]:
            out.append({"place": p, "person": person["id"], "name": person["name"], "role": person.get("role") or "",
                        "metres": round(D.straight(p, to)[0]) if p != to else 0})
    last = max((x["metres"] for x in out), default=0)
    owed = [p for m, p in near if not D.drafted(p) and m <= last]
    return out, owed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("pick")
    k.add_argument("record")
    k.add_argument("stage", type=int)
    a = ap.parse_args(argv)
    q = D.load(Path(a.record))
    st = next((s for s in q.get("stages") or [] if s["id"] == a.stage), None)
    if not st or not st.get("sends"):
        print(f"{q.get('code')} stage {a.stage} has no `sends`", file=sys.stderr)
        return 1
    cast = {c["id"] for c in q.get("cast") or []}
    been = {s.get("place") for r in D.VIEWS.glob(f"{Path(a.record).parent.name}/*.yaml")
            if r.stem.split(".")[0] <= Path(a.record).stem for s in D.load(r).get("stages") or []}
    got, owed = pick(st["sends"], cast, been)
    for g in got:
        f = D.facts(g["place"], st["sends"]["to"]) if g["place"] != st["sends"]["to"] else {"at": "lives there"}
        print(json.dumps({**g, "route": f}))
    for p in owed:
        print(f"owed: {D.name(p)} ({p}) is within reach and not drafted: its people pick the topic up when it is")
    return 0


if __name__ == "__main__":
    sys.exit(main())
