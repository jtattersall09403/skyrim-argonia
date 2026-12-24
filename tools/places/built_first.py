"""What a place already has is given out first, in the cast's order (skill place-design, Built things first).

    python -m tools.places built_first <place>            the faults, else PASS, and the count of each class
    python -m tools.places built_first beds <place> <dir> each room's built beds, from the kit's rooms at <dir>
                                                          (cities/<city>), into the place's programme (`rooms`, `beds`)
    python -m tools.places built_first settle <place>     the cast is made from the rooms as they stand: say so

A cast is made from the built place, never from the record's number of people, and a city is filled in the cast's order:
whoever is needed first, plain householders last into the beds still free. So the check fails:
- a person with no `cast`, their class in the order the built things are given out (CLASSES, first first), or with a
  class their own row contradicts: who gives a service is no later than `service`, a guard no later than `guard`, a
  person a quest record casts (the people source's `cast`, `npc.<line>.<name>`) is `quest`;
- a person in an added bed while a built bed is free or held by someone of a later class, and more people in a
  building asleep at one hour than it has built beds (two guards share one over the two shifts);
- a city with fewer guards than Skyrim's cities of its size keep for their people (populations.guards_wanted);
- a cast made before its rooms, or from other rooms than the place has now: the people source's `cast_from` is the
  mark of the rooms it was made from (each room, its use and its beds), written by `settle`.

A built bed is a ref the source or the kit placed (a ref key of a source plugin, a row with `src`, `source` or `kit`,
or one laid at a spot the kit reserved, or an open shelter's bed its builder furnished it with), and in a kit's room every bed up to the room's `beds`. Every other bed is an
added one. A bed a room gives the player (GUEST) is nobody's to live in, so it is never counted free.
A place drafted before this check is a row of OWED until its cast is settled; the row goes with that change.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
CLASSES = ("quest", "faction", "service", "guard", "gameplay", "colour", "householder")
RANK = {c: i for i, c in enumerate(CLASSES)}
GUEST = {"inn-room", "free-bed", "player-home"}
OWED = "newworld/sources/cast_owed.json"
SPOT = re.compile(r"kit's (reserve\b|\w+ spot\b)")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _json(p: Path) -> dict:
    return json.loads(p.read_text()) if p.exists() else {}


def owed(places: Path = PLACES) -> dict[str, str]:
    return _json(places.parents[1] / OWED)


def building(space: str) -> str:
    """A kit's rooms of one building are its key and its key with the floor's number (`Canal12`, `Canal12_1`)."""
    return re.sub(r"[._]\d+$", "", space)


def _refs(pdir: Path) -> dict[str, dict]:
    # a thing its builder furnished an outdoor space with (a tent in a yard) stands in that space, the ref's `layout`
    return {r["id"]: {**r, "space": (f.parent.name == "exterior" and r.get("layout")) or f.parent.name} for f in (pdir / "spaces").glob("*/refs.jsonl") for r in _jsonl(f)}


def rooms(place: str, places: Path = PLACES) -> list[dict]:
    from tools.places import serves
    return serves.rows(place, places.parents[1]) or []


def mark(place: str, places: Path = PLACES) -> str:
    """The rooms a cast is made from: each room with its use and its beds; a place no programme speaks of, its spaces."""
    said = sorted([r["room"], r["use"], r.get("beds")] for r in rooms(place, places)) \
        or sorted(p.name for p in (places / place / "spaces").glob("*") if p.is_dir())
    return hashlib.sha256(json.dumps(said).encode()).hexdigest()[:12]


def _built(ref: str, refs: dict[str, dict]) -> bool:
    r = refs.get(ref)
    if r is None:
        return ".esp:" in ref or ".esm:" in ref     # a source's own ref, carried by its key
    if r.get("layout") and r.get("space") == "exterior":
        return True                                 # an open shelter's bed, placed as the shelter's own builder furnished it
    return bool(r.get("kit") or r.get("src") or r.get("source") or SPOT.search(r.get("why") or ""))


def added(people: list[dict], refs: dict[str, dict], beds: dict[str, int]) -> set[str]:
    """The added beds people sleep in: those neither built by their own row nor within their room's built beds."""
    used = sorted({(p.get("bed") or {}).get("ref") or "" for p in people} - {""})
    out, seen = set(), Counter(refs.get(b, {}).get("space") for b in used if _built(b, refs))
    for b in used:
        if _built(b, refs):
            continue
        s = refs.get(b, {}).get("space")
        seen[s] += 1
        if seen[s] > beds.get(s, 0):
            out.add(b)
    return out


def asleep(people: list[dict]) -> int:
    """The most of them asleep at one hour: a day guard and a night guard take one bed between them; who never sleeps
    here (a post kept day and night, a hostile band) takes none."""
    return max((sum(any((h - int(s["start"])) % 24 < s["hours"] for s in p.get("routine") or [] if s["kind"] == "sleep")
                    for p in people) for h in range(24)), default=0)


def _class_faults(people: list[dict], said: dict[str, dict]) -> list[str]:
    bad = []
    for p in people:
        c, n = p.get("cast"), p.get("name")
        if c not in RANK:
            bad.append(f"built_first: {n} has cast {c!r}, not one of {CLASSES} (place-design, The cast)")
            continue
        ref = str((said.get(p["id"]) or {}).get("cast") or "")
        most = "quest" if ref.startswith("npc.") else "service" if p.get("services") else \
            "guard" if p.get("role") == "guard" else CLASSES[-1]
        if RANK[c] > RANK[most]:
            why = {"quest": f"a quest record casts them as {ref}", "service": "they give a service",
                   "guard": "they are a guard"}[most]
            bad.append(f"built_first: {n} has cast {c!r}, but {why}: {most} or earlier")
    return bad


def faults(place: str, places: Path = PLACES) -> list[str]:
    pdir = places / place
    people = _jsonl(pdir / "people.jsonl")
    if not people or place in owed(places):
        return []
    source = _json(places.parents[1] / f"newworld/sources/people/{place}.json")
    bad = _class_faults(people, {r["id"]: r for r in source.get("people") or []})
    people = [p for p in people if p.get("cast") in RANK]
    table = rooms(place, places)
    beds = {r["room"]: r["beds"] for r in table if "beds" in r}
    if any(json.loads(f.read_text()).get("kit") for f in (pdir / "spaces").glob("*/space.json")) and len(beds) < len(table):
        bad.append(f"built_first: {len(table) - len(beds)} rooms of {place}'s programme do not say their built beds: "
                   f"`built_first beds {place} <the kit's cities/<city>>`")
    if source.get("cast_from") != mark(place, places):
        bad.append(f"built_first: {place}'s cast was not made from its rooms as they stand: go through it by "
                   f"place-design, The cast, against the rooms, then `built_first settle {place}`")

    from tools.places import populations
    rule = populations.records(places.parents[1] / "newworld/story/data/db").get(place, {}).get("rule")
    guards = sum(p.get("role") == "guard" for p in people)
    want = populations.guards_wanted(rule.id if rule else None, len(people) - guards)
    if guards < want:
        bad.append(f"built_first: {place} has {guards} guards for {len(people) - guards} other people; Skyrim's cities of its "
                   f"size keep at least {want} for that many (place-law, How many guards)")

    refs = _refs(pdir)
    extra = added(people, refs, beds)
    held: dict[str, list[dict]] = {}
    for p in people:
        held.setdefault(building(str(p.get("home"))), []).append(p)
    room_for = Counter()
    for r in table:
        room_for[building(r["room"])] += r.get("beds") or 0
    free = {}
    for b, n in room_for.items():
        who = held.get(b, [])
        need = asleep(who)
        if len(beds) == len(table) and need > n:
            bad.append(f"built_first: {b} has {n} built beds and {need} people asleep at once: move the latest class to a "
                       f"free built bed; where none is free in the place, the plain householder goes; never a new bed")
        if n > need and not any(g["kind"] in GUEST for r in table if building(r["room"]) == b for g in r["gives"]):
            free[b] = n - need
    on_built = [p for p in people if (p.get("bed") or {}).get("ref") and p["bed"]["ref"] not in extra]
    for p in people:
        if (p.get("bed") or {}).get("ref") not in extra:
            continue
        q = max((q for q in on_built if RANK[q["cast"]] > RANK[p["cast"]]), key=lambda q: RANK[q["cast"]], default=None)
        where = f"{q.get('name')} ({q['cast']}) holds a built one" if q else \
            f"{next(iter(free))} has a built one free" if free else ""
        if where:
            bad.append(f"built_first: {p.get('name')} ({p['cast']}) sleeps in an added bed while {where}: give them the "
                       f"built bed and take the added one away (place-design, Built things first)")
    return bad


def _write(path: Path, doc: dict) -> None:
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")


def level_beds(place: str, city: Path, places: Path = PLACES) -> int:
    """Each room's `beds` in the programme that holds it: the places to sleep the kit says it built there, or, where it
    does not say, the beds its furnishing stands."""
    got: dict[str, int] = {}
    for f in [*city.glob("rooms/*.json"), *city.glob("draft/rooms/*/room.json"), *city.glob("draft/outdoors/*/room.json"), *city.glob("interior/rooms/*/room.json")]:
        doc = json.loads(f.read_text())
        key = (f.parent.name if f.name == "room.json" else f.stem).replace(".", "_")
        laid = f.with_name("furnish.json") if f.name == "room.json" else f.parent / "furnish" / f.name
        n = (doc.get("built") or {}).get("sleeps") if isinstance(doc.get("built"), dict) else None
        got[key] = int(n) if n is not None else sum(t.get("role") == "bed" for t in _json(laid).get("things") or [])
    n = 0
    for path in sorted((places.parents[1] / "newworld/sources/programmes").glob("*.json")):
        doc = json.loads(path.read_text())
        mine = [r for r in doc.get("rooms") or [] if (r.get("site") or doc["place"]) == place and r["room"] in got]
        for r in mine:
            r["beds"] = got[r["room"]]
        if mine:
            _write(path, doc)
            n += len(mine)
    return n


def settle(place: str, places: Path = PLACES) -> list[str]:
    """Write the mark of the rooms the cast was made from; refused while any other fault of this check stands."""
    if place in owed(places):
        return [f"built_first: take {place}'s row out of {OWED} first"]
    path = places.parents[1] / f"newworld/sources/people/{place}.json"
    doc, before = json.loads(path.read_text()), path.read_text()
    out = {k: v for k, v in doc.items() if k not in ("households", "people", "cast_from")}
    _write(path, {**out, "cast_from": mark(place, places), **{k: doc[k] for k in ("households", "people") if k in doc}})
    bad = faults(place, places)
    if bad:
        path.write_text(before)
    return bad


def main(argv: list[str]) -> int:
    if argv[0] == "beds":
        print(f"{level_beds(argv[1], Path(argv[2]).expanduser())} rooms say their built beds")
        return 0
    if argv[0] == "settle":
        bad = settle(argv[1])
        print("\n".join(bad) or f"{argv[1]}: its cast is made from its rooms as they stand")
        return 1 if bad else 0
    bad = faults(argv[0])
    count = Counter(p.get("cast") for p in _jsonl(PLACES / argv[0] / "people.jsonl"))
    late = owed().get(argv[0])
    print("\n".join(bad) or (f"built_first: OWED: {late}" if late else "built_first: PASS"))
    print(", ".join(f"{c} {count[c]}" for c in (*CLASSES, None) if count[c]))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
