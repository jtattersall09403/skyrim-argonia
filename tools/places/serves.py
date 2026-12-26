"""What each building of a place gives the player: the check behind place-design's "Every building earns its door".

The rows are the `rooms` of the place's programme (`newworld/sources/programmes/<place>.json`, docs/design/
place-programme.md), one for every room behind a door from outside; a fort or a hamlet built with a city has its rows in
the city's programme under its own `site`:

    {"room": "<space id>", "site": "<place id, where it is not the programme's>", "use": "<one of USES>",
     "gives": [{"kind": "<a give kind or room kind>", "what": "<what the player gets, plainly>",
                "seq": <the record's give it is>, "person": "<who gives it>", "quest": "<quest id>"}],
     "errand": "<what somebody here wants done, where the records already tell of it>"}

A row may also say whose room it is (`whose`, `side`, `whose_owed`: tools/places/whose.py). A `skill-book` give says which held book it is (`item`), one copy of a title across all places. A `treasure` lies behind a
lock unless its give says `"open": true` (things in plain sight, or a container that anybody can open).

A kind is one of newworld/sources/research/give_kinds.json (`kinds`, and the few `room_kinds` only a room gives). When a
room is open and who lives there are never written here: both are read from the place's own files.

    python -m tools.places serves <place> [--owed]   the numbers against the yardsticks, the faults, what is still owed
    python -m tools.places serves <place> --table    the table of its buildings

A fault is a fault of the design (a room with no row, a home too many, a door that gives nothing). A give designed and
not yet in the game (a chest with no stock row, a teacher not yet teaching) is printed as owed and is never a fault.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from tools.places import whose

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld/places"
USES = {
    "home": "a household's home and nothing more", "shop": "someone sells here", "workshop": "a trade is worked here",
    "inn": "a keeper lets beds and sells food", "lodging": "beds for people passing through", "hall": "a public hall or seat",
    "office": "clerks, papers, money or tolls", "temple": "a shrine, a temple or its people's rooms",
    "watch": "a guard house, barracks or jail", "library": "books and papers to read", "store": "goods are kept here",
    "hideout": "a place kept out of sight", "ship": "a boat's hold or cabin", "player home": "a house the player can buy", "ruin": "a ruin or a lair",
}
# The yardsticks (place-design, measured from Skyrim's 183 buildings in 11 settlements): homes a fifth of a city's
# buildings and a third of a town's, six doors in ten open by day, four homes in five holding something. The bar is each
# yardstick with room to differ.
HOMES = {"city": 0.25, "town": 0.40}
OPEN = 0.50
EMPTY_HOMES = 0.20
DAY = range(8, 20)
OPEN_HOURS = 6           # open by day: a player can walk in for at least half of those hours
# what makes a home worth entering; a fire or a pot alone does not
HOME_GIVES = {"skill-book", "trainer", "treasure", "gold-hoard", "unique-item", "spell-tome", "quest", "way-on",
              "knowledge", "free-bed", "inn-room", "law", "arcane-enchanter", "alchemy-lab"}
BY_A_PERSON = ("trader-", "trainer", "fence", "inn-room")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _json(p: Path) -> dict:
    return json.loads(p.read_text()) if p.exists() else {}


def kinds(root: Path = ROOT) -> dict[str, dict]:
    d = _json(root / "newworld/sources/research/give_kinds.json")
    return {k["id"]: k for k in [*d.get("kinds", []), *d.get("room_kinds", [])]}


def rows(place: str, root: Path = ROOT) -> list[dict] | None:
    """The place's room rows; None where no programme speaks of the place at all."""
    folder = root / "newworld/sources/programmes"
    own = _json(folder / f"{place}.json")
    if own:
        return [r for r in own.get("rooms") or [] if (r.get("site") or place) == place]
    return [r for f in sorted(folder.glob("*.json")) for r in _json(f).get("rooms") or [] if r.get("site") == place] or None


def load(place: str, places: Path = PLACES) -> dict:
    """Everything the check reads. `places` may be another tree's (the lane check's merge base): its sources stand
    beside it."""
    from tools.places.stock import doors
    root, base = places.parents[1], places / place
    said = _json(root / f"newworld/sources/people/{place}.json")
    spaces = {f.parent.name: json.loads(f.read_text()) for f in sorted((base / "spaces").glob("*/space.json"))
              if f.parent.name != "exterior"}
    folk = _jsonl(base / "people.jsonl")
    persons = {p["id"]: {"household_id": (p.get("household") or {}).get("id"), "wealth": p.get("wealth")}
               for p in said.get("people") or []}
    households = {h["id"]: {"home_space": h.get("home_space")} for h in said.get("households") or []}
    refs = {s: _jsonl(base / "spaces" / s / "refs.jsonl") for s in ["exterior", *spaces]}
    outer = {r["door"]["to_space"] for r in refs["exterior"] if (r.get("door") or {}).get("to_space") and not r.get("removed")}
    return {"place": place, "rows": rows(place, root), "spaces": spaces, "folk": folk, "refs": refs,
            "outer": outer & set(spaces) or set(spaces), "kinds": kinds(),
            "locks": doors.kinds(folk, households, persons), "runner": _json(base / "runner.json"),
            "stock": _json(root / f"newworld/sources/stock/places/{place}.json"),
            "gives": {g["seq"]: g for g in _jsonl(ROOT / "newworld/story/data/db/place_give.jsonl") if g["place_id"] == place}}


def open_hours(P: dict, space: str) -> int:
    """How many of the day's hours a player can walk in with no lock picked: a public room, or one nobody keeps and no
    lock shuts, all of them; a home or a shop those its people are in it and awake (its lock list opens it for them)."""
    room = P["locks"].get(space)
    if room and room["kind"] == "public":
        return len(DAY)
    if not room:
        shut = any((r.get("door") or {}).get("to_space") == "exterior" and r.get("lock") for r in P["refs"].get(space, [])) \
            or any((r.get("door") or {}).get("to_space") == space and r.get("lock") for r in P["refs"]["exterior"])
        return 0 if shut else len(DAY)
    inside = {(int(s["start"]) + h) % 24 for p in P["folk"] if p["id"] in room["holders"] for s in p.get("routine") or []
              if s["kind"] != "sleep" and (s.get("at") or {}).get("space") == space for h in range(int(s["hours"]))}
    return len(inside & set(DAY))


def holds(row: dict) -> bool:
    """A home that holds something for the player."""
    return any(g["kind"] in HOME_GIVES or g["kind"].startswith("trader-") for g in row.get("gives") or [])


def measure(P: dict) -> dict:
    """The shares, over the rooms behind an outside door."""
    table = [r for r in P["rows"] or [] if r["room"] in P["outer"]]
    homes = [r for r in table if r["use"] == "home"]
    n, shut_out = len(table) or 1, [r["room"] for r in homes if not holds(r)]
    walk_in = sum(open_hours(P, r["room"]) >= OPEN_HOURS for r in table)
    return {"rooms": len(table), "homes": len(homes), "homes_share": len(homes) / n, "open": walk_in,
            "open_share": walk_in / n, "empty_homes": shut_out, "empty_share": len(shut_out) / (len(homes) or 1),
            "nothing": [r["room"] for r in table if not r.get("gives")]}


def _row_faults(P: dict, r: dict, people: set, lived: set) -> list[str]:
    s, gives, out = r["room"], r.get("gives") or [], []
    if r["use"] not in USES:
        out.append(f"serves: {s}: use {r['use']!r} is none of {', '.join(USES)}")
    if r["use"] == "home" and s not in lived:
        out.append(f"serves: {s} is a home nobody lives in: give it a use of someone who lives in the place")
    if r["use"] != "home" and not gives:
        out.append(f"serves: {s} ({r['use']}) gives the player nothing")
    if r["use"] == "shop" and not any(g["kind"].startswith("trader-") or g["kind"] == "fence" for g in gives):
        out.append(f"serves: {s} is a shop where nobody sells")
    for g in gives:
        k = g["kind"]
        if k not in P["kinds"]:
            out.append(f"serves: {s}: {k!r} is no kind of give: a give is a thing got, a service used or knowledge acted "
                       "on, never scenery")
        if k == "follower":
            out.append(f"serves: {s}: a follower: the owner rules out companions anywhere")
        if len(str(g.get("what") or "").split()) < 3:
            out.append(f"serves: {s}: the {k} does not say what the player gets")
        if g.get("seq") is not None and P["gives"].get(g["seq"], {}).get("give_kind_id") != k:
            out.append(f"serves: {s}: the record's give {g['seq']} is no {k}")
        if g.get("person") and g["person"] not in people:
            out.append(f"serves: {s}: {g['person']} is nobody of the place")
        if k.startswith(BY_A_PERSON) and g.get("seq") is None and not g.get("person"):
            out.append(f"serves: {s}: the {k} has nobody to give it")
        if g.get("quest") and not list((ROOT / "newworld/story/quests").glob(f"*/{g['quest']}.yaml")):
            out.append(f"serves: {s}: {g['quest']} is no quest")
        if k == "skill-book" and not g.get("item"):
            out.append(f"serves: {s}: the skill-book has no `item`: which held book it is")
        if k == "quest" and not g.get("quest"):
            out.append(f"serves: {s}: a quest give names its quest")
    return out


def judge(P: dict, kind: str | None) -> list[str]:
    """The faults of a loaded place of a kind (city, town, ...); the shares are asked of cities and towns alone."""
    if P["rows"] is None:
        return []
    table = P["rows"]
    named = Counter(r["room"] for r in table)
    out = [f"serves: {s} has two rows or more" for s, n in named.items() if n > 1]
    out += [f"serves: {s} ({P['spaces'][s].get('name')}) has no row: say what it gives the player "
            f"(place-design, Every building earns its door)" for s in sorted(P["outer"] - set(named))]
    yards = {r.get("layout") for r in P["refs"].get("exterior", [])}      # a tent or an open hall, furnished out of doors
    out += [f"serves: {s} is no room of the place" for s in sorted(set(named) - set(P["spaces"]) - yards)]
    people, lived = {p["name"] for p in P["folk"]}, {p.get("home") for p in P["folk"]}
    out += [f for r in table if r["room"] in P["spaces"] for f in _row_faults(P, r, people, lived)]
    out += whose.faults(table, P["refs"], P.get("runner") or {})
    if kind in HOMES and table:
        m = measure(P)
        if m["homes_share"] > HOMES[kind]:
            out.append(f"serves: homes are {m['homes_share']:.0%} of the buildings, over {HOMES[kind]:.0%} for a {kind}")
        if m["open_share"] < OPEN:
            out.append(f"serves: doors open by day are {m['open_share']:.0%} of the buildings, under {OPEN:.0%}")
        if m["empty_share"] > EMPTY_HOMES:
            out.append(f"serves: homes that hold nothing for the player are {m['empty_share']:.0%}, over {EMPTY_HOMES:.0%}: "
                       + ", ".join(m["empty_homes"]))
    return out


def faults(place: str, places: Path = PLACES) -> list[str]:
    P = load(place, places)
    if P["rows"] is None:
        return []
    from tools.places import life
    return judge(P, life.place_kind(place)[0])


def owed(P: dict) -> list[str]:
    """Each give designed and not yet in the place's files, by the step that delivers it."""
    out: list[str] = []
    books = {i["id"] for i in _json(ROOT / "newworld/sources/stock/items.json").get("items") or []
             if i.get("item_kind_id") == "skill-book"}
    held: dict[str, list] = {}
    yard = {r["id"]: r["layout"] for r in P["refs"].get("exterior", []) if r.get("id") and r.get("layout")}      # a tent's chest is an exterior row
    for c in P["stock"].get("containers") or []:
        held.setdefault(yard.get(c.get("ref"), c["space"]), []).append(c)
    # the law's chest of stolen goods is filled by the game, so it has a lock in the place's files and no stock row
    law = {s for s, rs in P["refs"].items() for r in rs if r.get("kind") == "container" and r.get("lock") and not r.get("removed")
           and str(r.get("owner") or "").endswith(".crime")}
    lie = {(c["space"], c.get("item")) for c in P["stock"].get("loose") or []}
    does = {(p["name"], s.get("kind")) for p in P["folk"] for s in p.get("services") or []}
    for r in P["rows"] or []:
        s = r["room"]
        for g in r.get("gives") or []:
            k = g["kind"]
            if k == "treasure" and g.get("open"):
                if not any(sp == s for sp, _ in lie) and not any(c.get("items") and not c.get("lock") for c in held.get(s, [])):
                    out.append(f"{s}: stock: something loose worth taking ({g['what']})")
            elif k == "treasure" and s not in law and not any(c.get("lock") for c in held.get(s, [])):
                out.append(f"{s}: stock: a locked container ({g['what']})")
            book = {g["item"]} if g.get("item") else books
            if k == "skill-book" and not any(sp == s and i in book for sp, i in lie) \
                    and not any(i["item"] in book for c in held.get(s, []) for i in c.get("items") or []):
                out.append(f"{s}: stock: a skill book ({g['what']})")
            if g.get("person") and k.startswith(BY_A_PERSON) and (g["person"], k) not in does:
                out.append(f"{s}: people: {g['person']} as {k} ({g['what']})")
    return out


def table_page(P: dict) -> str:
    """The table of the place's buildings, for a person or a kit's builders."""
    said = [f"| {P['spaces'][r['room']].get('name') or r['room']} | `{r['room']}` | {r['use']} | {_who(P, r['room'])} | "
            f"{_open(P, r['room'])} | {'; '.join(g['what'] for g in r.get('gives') or []) or 'nothing'} |"
            for r in P["rows"] or [] if r["room"] in P["spaces"]]
    return "\n".join(["| Name on the door | Space | What it is | Who lives or works there | Open by day | "
                      "What it gives the player |", "|---|---|---|---|---|---|", *said])


def _who(P: dict, s: str) -> str:
    return ", ".join(p["name"] for p in P["folk"] if p.get("home") == s or (p.get("work") or {}).get("space") == s) or "-"


def _open(P: dict, s: str) -> str:
    h = open_hours(P, s)
    return "yes" if h == len(DAY) else "no" if h < OPEN_HOURS else "while its people are in"


def main(argv: list[str]) -> int:
    rc = 0
    for place in [a for a in argv if not a.startswith("-")]:
        P = load(place)
        if P["rows"] is None:
            print(f"{place}: no programme speaks of its rooms")
            continue
        if "--table" in argv:
            print(table_page(P))
            continue
        bad, m, late = faults(place), measure(P), owed(P)
        for line in bad:
            print(line)
        print(f"{place}: {m['rooms']} buildings; homes {m['homes']} ({m['homes_share']:.0%}); open by day {m['open']} "
              f"({m['open_share']:.0%}); homes holding nothing {len(m['empty_homes'])} ({m['empty_share']:.0%}); "
              f"buildings giving nothing {len(m['nothing'])}; {len(bad)} faults; {len(late)} gives owed")
        if "--owed" in argv:
            print("\n".join("  owed " + x for x in late))
        rc |= bool(bad)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
