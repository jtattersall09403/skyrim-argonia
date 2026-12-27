"""The Owing as the people of our places show it (docs/design/the-owing.md): one `owing` field on a person's row of
`newworld/sources/people/<place>.json`, read by the talk brief (`talk_place`), by the store check (`talk_check`) and here.

  side     works     working one off now          finished  has served one
           owed      the person it is served for   owns      has bought or inherited somebody's debt
           judges    sets it, takes the toll it comes from, or hears a case about it
  state    fair | bent | abused, by where it is (the note's table)
  harm     what was done (theirs alone in the world), or "none of their own ..." for one inherited or taken over
  set, now days of labour first set, and owed today (null where nobody can say)
  judged, owed_first, owed_to, added, work     who judged, whom it was first owed, who holds it, what was added, the job
  tells    what their answer to `talk.owing` says, a fact a row
  rumour   how they came to hear of the Chainbreakers: they answer `talk.chainbreakers`

  python3 -m tools.argonia_world.owing table            everyone, by place
  python3 -m tools.argonia_world.owing check [place]    exit 1 on a finding
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIDES = ("works", "finished", "owed", "owns", "judges")
STATES = ("fair", "bent", "abused")
KEYS = {"side", "state", "harm", "set", "now", "judged", "owed_first", "owed_to", "added", "work", "tells", "rumour"}
MOST = 7000   # the gravest band of the sentence table (labour-and-bondage.md, section 7); never for life
TOPIC, RUMOUR = "talk.owing", "talk.chainbreakers"


def people(root: Path = ROOT) -> dict[str, list[dict]]:
    """{place: its people with an `owing` field}."""
    out = {}
    for f in sorted((root / "newworld/sources/people").glob("*.json")):
        got = [p for p in json.loads(f.read_text()).get("people", []) if p.get("owing")]
        if got:
            out[f.stem] = got
    return out


def row_faults(p: dict) -> list[str]:
    """What is wrong with one person's `owing` field."""
    o, why = p["owing"], []
    why += [f"owing has no such key: {k}" for k in sorted(set(o) - KEYS)]
    if o.get("side") not in SIDES:
        why.append(f"owing side is one of {', '.join(SIDES)}")
    if o.get("state") not in STATES:
        why.append(f"owing state is one of {', '.join(STATES)}")
    if o.get("side") in ("works", "finished"):
        why += [f"owing says no {k}" for k in ("harm", "owed_to", "work") if not o.get(k)]
    for k in ("set", "now"):
        n = o.get(k)
        if n is not None and not (isinstance(n, int) and 0 <= n <= MOST):
            why.append(f"owing {k} is a whole number of days up to {MOST}, never for life")
    if o.get("state") == "fair" and o.get("set") and (o.get("now") or 0) > o["set"]:
        why.append("a fair Owing never grows")
    if o.get("state") == "fair" and o.get("rumour"):
        why.append("the rumour of the Chainbreakers is told by somebody whose Owing is bent or abused")
    return why


def talk_faults(p: dict, topics: set[str], said: str) -> list[str]:
    """What the person's talk lacks for their `owing` field, or says without one."""
    o, why = p.get("owing"), []
    if not o:
        return [f"answers {t} with no `owing` on their row" for t in (TOPIC, RUMOUR) if t in topics]
    if o.get("tells") and TOPIC not in topics:
        why.append(f"has an Owing to tell of and never tells it ({TOPIC})")
    if bool(o.get("rumour")) != (RUMOUR in topics):
        why.append(f"{RUMOUR} goes with `owing.rumour`: one is there without the other")
    if o.get("side") in ("works", "finished") and "Owing" not in said:
        why.append("is under an Owing and never says the word")
    return why


# what plays labour to the eye: the idle markers `tools.places idles --labour` stands, the sweeping one, and any seat or bench worked at
AT_WORK = {"Skyrim.esm:10CD33", "Skyrim.esm:08B82C", "Skyrim.esm:08F17B", "Skyrim.esm:064106", "Skyrim.esm:08B832"}
LONG = 3      # hours: a stop of work this long is one a player passes


def seen_faults(place: str, rows: list[dict], root: Path = ROOT) -> list[str]:
    """Those of a drafted place who work an Owing off with nothing to work at: a stop of work of three hours or more with no labour in its ring.
    Such a person walks about or stands with folded arms at "cutting reed", and a player goes by without seeing that anybody labours."""
    base = root / "newworld/places" / place
    if not (base / "people.jsonl").exists():
        return []
    folk = {r["id"]: r for r in map(json.loads, filter(str.strip, (base / "people.jsonl").read_text().splitlines()))}
    refs: dict[str, list[dict]] = {}

    def of(space: str) -> list[dict]:
        if space not in refs:
            f = base / "spaces" / space / "refs.jsonl"
            refs[space] = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
        return refs[space]
    out = []
    for p in rows:
        r = folk.get(p["id"])
        if p["owing"].get("side") != "works" or not r:
            continue
        for s in r.get("routine") or []:
            if s["kind"] != "work" or s["hours"] < LONG:
                continue
            at = s["at"]
            pos = at.get("pos") or next((x["pos"] for x in of(at["space"]) if x["id"] == at.get("ref")), None)
            near = [x for x in of(at["space"]) if x.get("pos") and (x["base"] in AT_WORK or x["kind"] == "furniture")
                    and (pos is None or math.dist(x["pos"][:2], pos[:2]) <= at["radius"])]
            if not near:
                out.append(f"{p['name']} works from {s['start']} with nothing to work at: python -m tools.places idles {place} --labour {p['id']} {s['start']} <kind> <thing> --write")
    return out


def twice(rows: dict[str, list[dict]]) -> list[str]:
    """Two people with the same misdeed: each is one person's alone in the whole world (owner, 11 December 2026)."""
    seen: dict[str, str] = {}
    out = []
    for place, ps in rows.items():
        for p in ps:
            h = " ".join((p["owing"].get("harm") or "").lower().split())
            if not h or h.startswith("none of") or h == "not told":
                continue
            if h in seen:
                out.append(f"{place} {p['name']}: the same misdeed as {seen[h]}")
            seen[h] = f"{p['name']} of {place}"
    return out


def brief(p: dict) -> list[str]:
    """The person's part of the talk brief; [] with neither `owing.tells` nor `owing.rumour`."""
    o = p.get("owing") or {}
    if not (o.get("tells") or o.get("rumour")):
        return []
    L = [f"## The Owing you tell of ({TOPIC}; written by dialogue-write, \"A concept with an approved explanation\")",
         f"- your side of it: {o['side']}; it is {o['state']} here (docs/design/the-owing.md)"]
    names = {"harm": "what was done", "set": "days first set", "now": "days owed today", "judged": "judged by",
             "owed_first": "first owed to", "owed_to": "owed now to", "added": "added since", "work": "the work"}
    L += [f"- {t}: {o[k]}" for k, t in names.items() if o.get(k) is not None]
    if o.get("tells"):
        L += [f"- {t}" for t in o["tells"]]
    else:
        L[0] = "## The Owing you are under: your lines under Yourself and Your work tell it already"
    if o.get("rumour"):
        L += [f"## The rumour you tell ({RUMOUR}, two or three rows)",
              "- there are people who take work rolls and burn them, so that nobody can say who owes what. They are called the "
              "Chainbreakers, and they hang two lamps where they live. A work roll is the paper that says who owes the days and to whom",
              f"- how you came to hear it: {o['rumour']}",
              "- it is a rumour: you have never met one, you know of no place to go, and you promise nothing"]
    return L + [""]


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    rows = people()
    if a[:1] == ["table"]:
        for place, ps in rows.items():
            for p in ps:
                o = p["owing"]
                days = f"{o['set']} days set, {o.get('now')} now" if o.get("set") else ""
                print(f"{place:18} {p['name']:18} {o['side']:9} {o['state']:7} {days:28} {o.get('work') or ''}")
        return 0
    if a[:1] != ["check"]:
        print(__doc__)
        return 2
    bad = twice(rows)
    for place, ps in rows.items():
        if a[1:] and place not in a[1:]:
            continue
        bad += [f"{place} {p['name']}: {w}" for p in ps for w in row_faults(p)]
        bad += [f"{place} {w}" for w in seen_faults(place, ps)]
    print("\n".join(bad + [f"owing: {sum(map(len, rows.values()))} people in {len(rows)} places, {len(bad)} faults"]))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
