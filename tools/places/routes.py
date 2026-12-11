"""The travel network's routes as they stand at each end, derived from the place records and the drafted places'
people, never kept by hand.

A route is a row of the network (travel_route: a mode, a place it leaves from and one it goes to, its fare) between
two places' stops (travel_stop). A place's build offers a route only as a pair (build.py return_operator): someone
at the far end, a person whose `<mode>-stop` service lists this place (or lists none), sends the player back. So a
route drafted at one end waits on the other; when the second end's operator is drafted, the first end's build key
moves (build.travel_part reads the far end's operator), and the first end is built and checked again in the same
update, with no redraft.

  python -m tools.places routes <place_id>   what the place owes the network (each route that comes here from a place
                                             whose stop lists it and that this place does not serve back yet) and what
                                             waits on other places (its own routes with nobody at the far end yet)
  python -m tools.places routes --owed       every one-ended route of the whole network: one end drafted with its
                                             operator serving it, the other not yet; and each disagreement between a
                                             `travels` tie and the network, listed for the place's agent to settle
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "newworld" / "story" / "data" / "db"
PLACES = ROOT / "newworld" / "places"


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()] if Path(p).exists() else []


def serves(place: str, mode: str, to: str, places: Path = PLACES) -> bool:
    """Whether a person of the drafted place sends the player to `to` by `mode` (build.return_operator's rule)."""
    for n in jsonl(places / place / "people.jsonl"):
        for s in n.get("services") or []:
            if s.get("kind") == f"{mode}-stop" and (not s.get("destinations") or to in s["destinations"]):
                return True
    return False


def drafted(place: str, places: Path = PLACES) -> bool:
    return (places / place / "people.jsonl").exists()


def names(db: Path = DB) -> dict[str, str]:
    return {r["id"]: r.get("name") or r["id"] for r in jsonl(db / "place.jsonl")}


def place_routes(place: str, db: Path = DB, places: Path = PLACES) -> dict[str, list[dict]]:
    """{owed: routes that come here from a place whose stop lists this place, which this place does not serve back;
    waiting: this place's own routes with nobody at the far end yet}, each {mode, other, why}."""
    nm = names(db)
    owed, waiting = [], []
    for r in jsonl(db / "travel_route.jsonl"):
        mode = r["travel_mode_id"]
        if r["to_place_id"] == place and not serves(place, mode, r["from_place_id"], places):
            owed.append({"mode": mode, "other": r["from_place_id"], "why":
                         f"route {mode} {nm.get(r['from_place_id'], r['from_place_id'])} to here: this end's stop, its "
                         f"operator and landing, pointing back; the pair then builds at both ends"})
        if r["from_place_id"] == place and not serves(r["to_place_id"], mode, place, places):
            waiting.append({"mode": mode, "other": r["to_place_id"], "why":
                            f"accepted: waits on {nm.get(r['to_place_id'], r['to_place_id'])} ({r['to_place_id']}): "
                            f"nobody there sends the player back by {mode} yet"})
    return {"owed": owed, "waiting": waiting}


def one_ended(db: Path = DB, places: Path = PLACES) -> list[dict]:
    """Every route of the network built at one end only: its `from` end drafted and serving it, its `to` end not."""
    nm = names(db)
    out = []
    for r in jsonl(db / "travel_route.jsonl"):
        a, b, mode = r["from_place_id"], r["to_place_id"], r["travel_mode_id"]
        if drafted(a, places) and serves(a, mode, b, places) and not serves(b, mode, a, places):
            out.append({"mode": mode, "from": a, "to": b, "line": f"{mode}: {nm.get(a, a)} ({a}) serves {nm.get(b, b)} "
                        f"({b}), which has no {mode} stop pointing back{'' if drafted(b, places) else ' (not drafted)'}"})
    return out


NO_ROUTE = re.compile(r"\bno (boat|raft|carriage|strider|\w+) route\b", re.I)


def disagreements(db: Path = DB, places: Path = PLACES, ties_path: Path | None = None) -> list[str]:
    """Where a `travels` tie and the network say different things: the tie says a route is missing that the network
    has, or the network has none between two places a travel tie joins; and an operator whose destinations name a place
    no route of the network goes to. Listed, never settled here (consistency.md: the place's agent settles it)."""
    from tools.places import ties as T
    routes = {(r["from_place_id"], r["to_place_id"]) for r in jsonl(db / "travel_route.jsonl")}
    linked = routes | {(b, a) for a, b in routes}
    out = []
    stops = {}   # a drafted person's id -> {mode: destinations}
    for f in sorted(places.glob("*/people.jsonl")):
        if "@" in f.parent.name:
            continue
        for n in jsonl(f):
            for s in n.get("services") or []:
                m = re.fullmatch(r"(\w+)-stop", str(s.get("kind") or ""))
                if m:
                    stops.setdefault(n.get("id"), {})[m.group(1)] = s.get("destinations") or []
    for t in T.ties(ties_path):
        if t.get("kind") != "travels":
            continue
        pair = (t.get("home"), t.get("other"))
        if NO_ROUTE.search(t.get("tie") or "") and pair in linked:
            out.append(f"tie {t['id']}: says no route between {pair[0]} and {pair[1]}, but the network has one")
        for who in t.get("people") or []:
            for mode, dests in (stops.get(who) or {}).items():
                if dests and pair[1] not in dests:
                    out.append(f"tie {t['id']}: {t.get('who')} travels from {pair[0]} to {pair[1]}, but the person's "
                               f"{mode} stop lists {', '.join(dests)}")
    for f in sorted(places.glob("*/people.jsonl")):
        pl = f.parent.name
        if "@" in pl:   # a variant of a place: its stops are the place's own
            continue
        for n in jsonl(f):
            for s in n.get("services") or []:
                m = re.fullmatch(r"(\w+)-stop", str(s.get("kind") or ""))
                for d in (s.get("destinations") or []) if m else []:
                    if (pl, d) not in routes:
                        out.append(f"{pl}: {n.get('id')}'s {m.group(1)} stop names {d}, but the network has no "
                                   f"{m.group(1)} route from {pl} to {d}")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places routes", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place_id", nargs="?")
    ap.add_argument("--owed", action="store_true")
    a = ap.parse_args(argv)
    if a.owed:
        rows, dis = one_ended(), disagreements()
        for r in rows:
            print(r["line"])
        for d in dis:
            print(f"disagreement: {d}")
        print(f"routes: {len(rows)} one-ended; {len(dis)} disagreements between the ties, the operators and the network",
              file=sys.stderr)
        return 0
    if not a.place_id:
        ap.print_help()
        return 2
    got = place_routes(a.place_id)
    for r in got["owed"]:
        print(f"owed: {r['why']}")
    for r in got["waiting"]:
        print(r["why"])
    print(f"{a.place_id}: {len(got['owed'])} routes owed here, {len(got['waiting'])} waiting on other places",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
