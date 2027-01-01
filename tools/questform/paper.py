"""A form that waits only on its places, or on blocks that are designed and not built, given stand-in spots so that it can be
walked on paper (`python3 -m tools.questform compile <quest id> --paper --out <dir>`, then `python3 -m tools.playtest reach`).

Each place stands far from every other, and each spot in a place a few steps from the next. A stand-in is for the paper game
alone: it is never built, and no measured spot is ever replaced."""
from __future__ import annotations

from tools.questform import rules, sketch


def waits_only(terms) -> bool:
    return bool(terms) and {t.removeprefix("check:") for t in terms} <= rules.WAITS_ON_PLACE


def stand_ins(form: dict) -> dict:
    places, count = {}, {}
    for r in form["refs"]:
        a = r["placement"].get("anchor") or {}
        # one that stands in the world already, whose own spot this machine can't read, gets a stand-in as well
        place = a.get("place") or ("the world" if r["placement"].get("existing") else None)
        if "at" in r or place is None:
            continue
        i = places.setdefault(place, len(places) + 1)
        n = count[place] = count.get(place, -1) + 1
        r["at"] = {"cell": f"paper:{place}", "interior": False, "x": i * sketch.FAR_STEP, "y": n * sketch.NEAR_STEP, "z": 0.0}
    return form
