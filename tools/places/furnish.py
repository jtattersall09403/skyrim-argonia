"""python -m tools.places furnish <place>: a place's rooms and streets furnished and dressed, resumed where it stopped.

    python -m tools.places furnish <place> [--from <the builder's folder of room folders>] [--part rooms|streets]          what was never furnished yet
    python -m tools.places furnish <place> --rooms A | --spaces "<street>" --things a,b --write "<why>"                    those rows of its list, and nothing else of it
    python -m tools.places furnish <place> --rooms A,B | --spaces "<street>,<street>" --again --write '... "<his words>" ...'      the whole of it anew, which he asked for
                                   [--write "<why>"] [--dry] [--step <step> | --only <step> | --why | --fill | --spot <piece>] [--by "<agent>"]

A room or street once furnished stays as it is. A call that says no names works on those never furnished. One that stands is changed by the
thing: write, change or take out the rows of its list, and say them in `--things`; those alone are placed, with what they carry, among all the
rest, which keeps every byte. A thing that only moves is `thing <place> move`. `--again` lays a whole room or street anew, and runs only
on his ask for that very room or street, his words quoted in `--write`.

`--why` says why each room is under its mark, from its last run. `--fill` brings each written list that is short to its count: the rows the run refused go
out, and stores, stands and hangings of that household's trade and kind come in on free wall. The steps, each kept under what it reads, so a second call goes on from where the first stopped. A step that wants something of its author stops
the call and its last line says the one thing to do; the same call then goes on from there:

    targets   each room measured, and what Skyrim's rooms of its kind hold on so much floor and wall, into newworld/sources/furnish/<place>/targets.json
    lists     a brief for each room that is short, and each list read against it: a thin list, an unknown word and a room much like another stop here
    place     every room in one run, by relation, into the place files (--dry: worked out and measured, nothing written)
    move      each thing nobody could open, lie on or pass goes to the nearest free place, with all that lies on it
    follow    what follows every written run: stock rows, lamps, things that would fall or hang on nothing, empty shelves, beds, the programme
    count     the rooms measured again: each at nine tenths of Skyrim's middle, or named with what to add; the place's figure stated
    ground    every street and space has a row in newworld/places/<place>/outdoors.json, none bare by its use; a thin row stops here beside Skyrim's number for it
    streets   every space filled in one run, and what follows it: written, its casks and chests stocked, its sellers behind their stalls
    view      a walker's look along each street and space against Skyrim's own; the figure stated
    check     the place's own check, and each list kept where the next run will find it
    sample    at the place's end alone: stills of one room in eight and one space in eight, at least three of each, drawn by the place's name
    read      the sample's one cold read, each fault in it answered

`lists` needs no game file: it runs in a cloud session from targets.json and the kit's shape table. `place`, `follow`, `count`, `streets` and `view` run where the
game's files are. A room of a kit-built place is furnished by its builder's furnish.json (`--from`, remembered); any other by its list in
newworld/sources/furnish/<place>/<Room>.json (placing/carried.py). No still is taken before `sample`, and none decides whether a room is done.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from tools.places import finish as F

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "out/places/furnish"
HEAVY = Path.home() / ".argonia/bin/heavy"
STEPS = ("targets", "lists", "place", "move", "follow", "count", "ground", "streets", "view", "check", "sample", "read")
ROOMS, STREETS = STEPS[:6], STEPS[6:9]
NEXT = "NEXT: "
ALIKE = 0.8         # two rooms whose lists share so much of their words are one room twice
ONE_IN, AT_LEAST = 8, 3
VIEWS = 3           # of a room in the sample


# ---- a place's rooms and where each one's list is ---------------------------------------------------------------------

def spaces(place: str) -> Path:
    return ROOT / "newworld/places" / place / "spaces"


def rows_of(f: Path) -> list:
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def lists_dir(place: str) -> Path:
    return ROOT / "newworld/sources/furnish" / place


def targets_of(place: str) -> dict:
    f = lists_dir(place) / "targets.json"
    return json.loads(f.read_text()) if f.exists() else {}


def is_kit(place: str) -> bool:
    return bool(json.loads((ROOT / "newworld/places" / place / "place.json").read_text()).get("kit"))


def left_alone(place: str) -> bool:
    """Whether the owner leaves the place as it is."""
    f = ROOT / "docs/place-progress/places.json"
    return f.exists() and any(r["id"] == place and r.get("as_is") for r in json.loads(f.read_text()))


def builders(place: str, given: str | None, home: Path) -> Path | None:
    """The builder's folder of room folders, as it was last said."""
    f = home / "from"
    if given:
        home.mkdir(parents=True, exist_ok=True)
        f.write_text(str(Path(given).expanduser().resolve()))
    return Path(f.read_text()) if f.exists() else None


def rooms_of(place: str, only: str | None, src: Path | None) -> tuple[list, list]:
    """(the rooms their builder furnishes, those with a list of ours) among the rooms asked for."""
    here = sorted(d.name for d in spaces(place).iterdir() if d.name != "exterior" and (d / "refs.jsonl").exists()) if spaces(place).is_dir() else []
    here = here or sorted(targets_of(place))
    if only:
        lost = [r for r in only.split(",") if r not in here]
        if lost:
            raise SystemExit(f"furnish: {place} has no room {', '.join(lost)}; it has {', '.join(here)}")
        here = only.split(",")
    kit = [r for r in here if src and (src / r / "room.json").exists()]
    return kit, [r for r in here if r not in kit]


def list_of(place: str, room: str, src: Path | None) -> Path:
    return src / room / "furnish.json" if src and (src / room / "room.json").exists() else lists_dir(place) / f"{room}.json"


def said(step: str, line: str) -> int:
    """The step stops, and its last line is the one thing to do."""
    print(f"{NEXT}{line}", flush=True)
    return 1


def run(*cmd, heavy: bool = False) -> int:
    print(f"  $ {' '.join(map(str, cmd))[:260]}", flush=True)
    return subprocess.run([*([str(HEAVY)] if heavy and HEAVY.exists() else []), *map(str, cmd)], cwd=ROOT).returncode


def tool(*words, heavy: bool = False) -> int:
    return run(sys.executable, "-m", *words, heavy=heavy)


# ---- the rooms --------------------------------------------------------------------------------------------------------

def room_key(place: str, room: str) -> str:
    f = spaces(place) / room / "refs.jsonl"
    return hashlib.sha1(f.read_bytes()).hexdigest()[:16] if f.exists() else "-"


# a room's use in the programme, as the kind of room its list is written for
USE = {"home": "home", "player home": "home", "shop": "shop", "workshop": "works", "store": "store", "inn": "inn", "lodging": "lodge", "office": "office", "hall": "hall", "temple": "temple", "watch": "guard", "ship": "hold", "hideout": "home"}


def settled(place: str, room: str, src: Path | None) -> str | None:
    """The kind of Skyrim's rooms a room is read against, by its builder's list or its use in the programme: never by its name while either is there."""
    from tools.places.placing import enough
    if not (src and (src / room / "room.json").exists()):
        return None
    f = src / room / "furnish.json"
    his = json.loads(f.read_text()) if f.exists() else {}
    if not his.get("kind"):
        if not (use := USE.get(record_of(place, room).get("use"))):
            return None
        his = dict(his, kind=use)
    return enough.like(place, room, json.loads((src / room / "room.json").read_text()), his)


def measure(place: str, rooms: list, src: Path | None = None) -> None:
    """The rooms' figures as they stand, those alone whose files changed since they were last read."""
    was = targets_of(place)
    owed = [r for r in rooms if was.get(r, {}).get("rows") != room_key(place, r) or not was[r].get("floor_m2")]       # a room no floor was found in is read again
    runs = as_run(place, owed)
    if runs:            # what its run measured of these very rows is not measured again
        from tools.places.placing import density
        density.keep(place, {r: dict(m) for r, m in runs.items()}, {r: k for r in runs if (k := settled(place, r, src))})
        owed = [r for r in owed if r not in runs]
        state = json.loads((Path.home() / ".argonia/state" / f"furnish-density-{place}.json").read_text())
        write_targets(place, {r: state[r] for r in runs})
    if owed:
        kinds = ",".join(f"{r}={k}" for r in owed if (k := settled(place, r, src)))
        tool("tools.places.placing.density", place, "--rooms", ",".join(owed), *(["--kinds", kinds] if kinds else []), heavy=True)      # its exit says only that a room is short
        state = json.loads((Path.home() / ".argonia/state" / f"furnish-density-{place}.json").read_text())
        write_targets(place, {r: state[r] for r in owed if r in state})


def with_ways(place: str, rooms: list) -> None:
    """Rooms measured before their doors and spots were kept get them, without being measured again."""
    from tools.places.placing import known
    now = targets_of(place)
    if owed := [r for r in rooms if r in now and "ways" not in now[r]]:
        for r in owed:
            now[r]["ways"] = known.read(place, r)
        keep_targets(place, now)


def as_run(place: str, rooms: list) -> dict:
    """{room: its figures} for the rooms whose rows are still, to the byte, what their last run wrote and measured."""
    base = Path.home() / ".argonia/scratch/furnish" / place
    last = {d["room"]: d for d in rows_of(base / "rooms.jsonl")}
    return {r: got for r in rooms if last.get(r, {}).get("rows", "") == room_key(place, r) and (f := base / r / "taken.json").exists() and (got := json.loads(f.read_text()).get("much"))}


def write_targets(place: str, got: dict) -> None:
    from tools.places.placing import carried, known
    now, cat = targets_of(place), None
    for r, d in got.items():
        rows = rows_of(spaces(place) / r / "refs.jsonl")
        if cat is None:
            from tools.places.draft_bundle import catalogue
            cat = catalogue()
        now[r] = {"kind": d["like"], **{k: d.get(k) for k in ("floor_m2", "wall_m", "floor_bare", "wall_used")}, "under": d["under"],
                  "holds": sorted(carried.standing_kinds(rows, cat)), "ways": known.read(place, r) if any(q.get("kit") for q in rows) else {}, "rows": room_key(place, r)}
    keep_targets(place, now)


def keep_targets(place: str, now: dict) -> None:
    f = lists_dir(place) / "targets.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(now.items())) + "\n}\n")


def do_targets(a) -> int:
    measure(a.place, a.kit + a.own, a.src)
    with_ways(a.place, a.kit)
    lost = [r for r in a.kit + a.own if not targets_of(a.place).get(r, {}).get("floor_m2")]
    if lost:
        return said("targets", f"the count found no floor in {', '.join(lost)}: its shell is read wrongly in tools/places/placing/density.py (carried_shell, shell); cure it there with a test")
    return 0


def record_of(place: str, room: str) -> dict:
    from tools.places import serves
    with contextlib.suppress(OSError, ValueError, KeyError, SystemExit):
        return next((r for r in serves.rows(place) or [] if r["room"] == room), {})
    return {}


def stood_by(place: str, room: str) -> list:
    """What a kit's room holds before its list is placed, each thing by its own word and spot: which work place it is, and where."""
    from tools.places.draft_bundle import catalogue
    from tools.places.placing.density import kits_own_furniture
    cat, out = catalogue(), []
    for r in rows_of(spaces(place) / room / "refs.jsonl"):
        b = cat.get(r.get("base")) or {}
        if r.get("removed") or r.get("layout") or not r.get("pos") or r.get("kind") in ("light", "door", "actor", "marker", "sound") or r.get("kind") == "static" and not kits_own_furniture(str(b.get("model"))):
            continue
        out.append(f"{b.get('name') or b.get('edid')} at {', '.join(f'{v / 70:.1f}' for v in r['pos'])}")
    return out


def in_the_shell(built: dict) -> list:
    """What the room's shell has built for a thing or a person: the berth to fill, the counter to lay goods on, the parts to put things in."""
    spots = [f"{q['id']} ({q['extent'][0]:.1f} by {q['extent'][1]:.1f} m, {q['position'][2]:.1f} m up)" for q in built.get("reserves") or [] if len(q.get("extent") or ()) > 1 and "access" not in str(q["role"]).lower()]
    parts = [str(q["use"]) for q in built.get("uses") or []]
    return [*([f"Built or kept by the shell, a bed, a counter or a chest there `{{\"fills\": \"<its name>\"}}`, goods straight on it: {', '.join(spots)}."] if spots else []),
            *([f"Its parts, for `in` and `middle`: {', '.join(parts)}."] if parts else [])]


def brief(place: str, room: str, t: dict, src: Path | None, home: Path) -> Path:
    """What the author of one room is told before the first word of its list."""
    from tools.places.placing import enough, household, known
    kit, f = bool(src and (src / room / "room.json").exists()), list_of(place, room, src)
    built = json.loads((src / room / "room.json").read_text()) if kit else {}
    his = json.loads(f.read_text()) if f.exists() else {}
    his = his if isinstance(his, dict) else {}
    row, who = record_of(place, room), {}
    with contextlib.suppress(Exception, SystemExit):
        who = household.facts(place, room, built)
    lines = [f"# {place} {room}", "", f"The list: {f}", f"It is written as {'docs/furnish-while-building.md of the kit says' if kit else 'tools/places/placing/carried.py says, in its first lines'}.", "",
             f"Whose room: {who.get('does') or built.get('about') or 'nobody on record: say whose in `about`'}",
             f"People {who.get('race') or '?'}, wealth {who.get('wealth') or '?'}, {who.get('people', 0)} live here.",
             f"What it is for: {row.get('use') or 'no row in the programme'}; it gives the player {'; '.join(g.get('what') or g['kind'] for g in row.get('gives') or []) or 'nothing on record'}.", "",
             f"Stands already: {', '.join(stood_by(place, room) if kit else t.get('holds') or []) or 'nothing'}; floor covered {1 - (t.get('floor_bare') or 0):.0%}, walls used {t.get('wall_used') or 0:.0%}.",
             *in_the_shell(built),
             *([f"Its people walk to, and nothing may stand in the way of: {ways}."] if kit and (ways := known.told(place, room)) else []),
             f"To the count of Skyrim's rooms of its kind: {enough.told(t['kind'], t['floor_m2'], t['wall_m'], built, his)}"]
    out = home / "briefs" / f"{room}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    return out


def alike(lists: dict) -> list:
    """The pairs of rooms that say nearly the same things: no two rooms of a place are near copies."""
    words = {r: Counter(str(q.get("piece")) for q in d.get("things") or [] if q.get("piece")) for r, d in lists.items()}
    out, names = [], sorted(r for r, w in words.items() if sum(w.values()) >= 8)
    for n, r in enumerate(names):
        for q in names[n + 1:]:
            if sum((words[r] & words[q]).values()) >= ALIKE * max(sum(words[r].values()), sum(words[q].values())):
                out.append((r, q))
    return out


def stale_table(src: Path) -> str:
    """What stands between a builder's checkout and a run: that it is one, and the shape table as the kit's main branch has it."""
    kit = next((p for p in (src, *src.parents) if (p / "kits/core/furnish/put.py").exists()), None)
    if kit is None:
        return f"{src} lies in no checkout of the city kit (kits/core/furnish/put.py is in none of its parents)"
    from tools.places.kit_intake import KIT_REPO
    main = subprocess.run(["git", "-C", str(KIT_REPO), "show", "origin/main:kits/core/furnish/table.json"], capture_output=True, text=True)
    if main.returncode == 0:
        lacks = set(json.loads(main.stdout)["pieces"]) - set(json.loads((kit / "kits/core/furnish/table.json").read_text())["pieces"])
        if lacks:
            return f"{kit}'s shape table lacks {len(lacks)} pieces its main branch has ({', '.join(sorted(lacks)[:4])}): merge the kit's main branch"
    return ""


def do_lists(a) -> int:
    from tools.places.placing import carried, enough
    place, goals = a.place, targets_of(a.place)
    lost = [r for r in a.kit + a.own if r not in goals]
    if lost:
        return said("lists", f"{', '.join(lost)} not measured: `--step targets` where the game's files are")
    if a.src and a.kit and (bad := stale_table(a.src)):
        return said("lists", bad)
    if is_kit(place) and not a.src and (built := [r for r in a.own if any(q.get("kit") for q in rows_of(spaces(place) / r / "refs.jsonl"))]):
        return said("lists", f"{len(built)} rooms were built by the city's kit: give its folder of room folders, --from <kit checkout>/cities/<city>/.../rooms")
    want = [r for r in a.kit + a.own if r in a.open and (goals[r]["under"] or list_of(place, r, a.src).exists() and r in a.own)]
    briefs = {r: brief(place, r, goals[r], a.src, a.home) for r in want}
    unwritten = [r for r in want if not list_of(place, r, a.src).exists()]
    print(f"{place}: {len(a.kit + a.own)} rooms, {len(a.kit + a.own) - len(a.open)} furnished and left as they are, {len(want)} to furnish, {len(unwritten)} with no list yet; a brief for each in {a.home / 'briefs'}")
    if unwritten:
        return said("lists", f"write {len(unwritten)} lists, each from its brief, all before the first is placed: {', '.join(unwritten)}")
    kit = [r for r in want if r in a.kit]
    mine = {r: json.loads(list_of(place, r, None).read_text()) for r in want if r in a.own}
    filled = json.loads((a.home / "filled.json").read_text()) if (a.home / "filled.json").exists() else {}       # what the run itself wrote it has counted by the room as it stood
    thin = {**(enough.of(place, a.src, [r for r in kit if filled.get(r) != F._sha(list_of(place, r, a.src))]) if kit else {}), **carried.unready(place, mine, goals)}
    read = list(dict.fromkeys([*kit, *(due(a)[0] if a.src else ())]))         # a list changed after its room came to the figure is read as any other
    words = bool(read) and tool("tools.places.placing", "check-words", place, "--from", a.src, "--rooms", ",".join(read))
    if ours := enough.made_up(place, a.src, [r for r in thin if r in kit]) if a.src else []:      # their authors wrote what each is known by: the amounts are not theirs to hunt walls for
        thin = {r: w for r, w in thin.items() if r not in ours}
        print(f"{', '.join(ours)}: short of amounts alone, which this command makes up by itself once every list's words are cured", flush=True)
    for r, w in thin.items():
        print(f"{r}: {briefs[r]}\n" + "\n".join(f"  {q}" for q in w))
    if words:           # told in one reading with what each list is short of, so that both are cured in one writing
        return said("lists", "cure each line told above in its room's furnish.json" + (f", and add what is told to {len(thin)} lists: {', '.join(thin)}" if thin else ""))
    if thin:
        return said("lists", f"add what is told above to {len(thin)} lists: {', '.join(thin)}")
    if ours and not a.dry:
        from tools.places.placing import topup
        topup.main(place, Path(a.src), ours)
        print(f"THE LISTS OF {', '.join(ours)} ARE ADDED TO: read one again before writing in it", flush=True)
        filled_by_us(a, ours)
    for r, q in (pairs := alike({**mine, **{r: json.loads(list_of(place, r, a.src).read_text()) for r in kit}})):
        print(f"  {r} and {q} say nearly the same things")
    if pairs:
        return said("lists", f"make one of each pair its own household's: {', '.join(f'{r} and {q}' for r, q in pairs)}")
    return 0


def filled_by_us(a, rooms: list) -> None:
    """These lists stand as the command itself wrote them: what they come to is not asked again."""
    f = a.home / "filled.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({**(json.loads(f.read_text()) if f.exists() else {}), **{r: F._sha(list_of(a.place, r, a.src)) for r in rooms}}))


def due(a) -> tuple[list, list]:
    """The rooms the run is asked for that have a list (rooms.py passes over one whose list is as it was placed)."""
    asked = [r for r in a.kit + a.own if r in a.open and list_of(a.place, r, a.src).exists()]
    return [r for r in asked if r in a.kit], [r for r in asked if r in a.own]


def its_own(place: str, rooms: list, src=None) -> list:
    """The rooms just placed that the run can finish by itself: each is clear and only an amount is wanting, or what must stand was kept out by what need not."""
    from tools.places.placing import topup
    def kept_out(n):
        f, g = Path.home() / ".argonia/scratch/furnish" / place / n / "taken.json", (Path(src) / n / "furnish.json" if src else None)
        if not (g and f.exists() and g.exists()):
            return False
        his, got = json.loads(g.read_text()), json.loads(f.read_text())
        return bool(topup.make_way(his, got))
    last = {r["room"]: r for r in rows_of(Path.home() / ".argonia/scratch/furnish" / place / "rooms.jsonl")}
    return [n for n in rooms if (r := last.get(n)) and (r.get("verdict") == "clear" and r.get("short") or kept_out(n))]


def do_place(a) -> int:
    kit, own = due(a)
    rc, why = 0, [*(["--again"] if a.again else []), *([] if a.dry else ["--write", a.write or f"{a.place} furnished to Skyrim's amounts and kinds"])]
    why += ["--things", a.things] if a.things else ["--first", ",".join(a.first)] if a.first else []
    if kit:
        rc |= tool("tools.places.placing", "rooms", a.place, "--from", a.src, "--rooms", ",".join(kit), *why)
        if not a.things and not a.dry and (more := its_own(a.place, kit, a.src)):
            print(f"{', '.join(more)}: what must stand is given room, what is short is filled, and each is placed once more in this run. THEIR LISTS ARE CHANGED: read one again before writing in it", flush=True)
            from tools.places.placing import topup
            topup.main(a.place, Path(a.src), more)
            filled_by_us(a, more)
            rc = tool("tools.places.placing", "rooms", a.place, "--from", a.src, "--rooms", ",".join(kit), "--as-written", *(w for w in why if w != "--again"))
    if own:
        rc |= tool("tools.places.placing", "carried", a.place, "--rooms", ",".join(own), *why)
    if rc:
        return said("place", "`--why` says what each room wants; write what it is known by, `--fill` for the rest, and give the command again; "
                             "a refusal that comes in a second room is the tool's own: cure it in tools/places/placing with a test, and give the call again")
    return 0


def beds_given(place: str, cat: dict | None = None) -> list:
    """Whoever's bed is gone given one that stands in the same room and nobody has, in the cast's order (place-npcs: beds), written to people.jsonl; what was done."""
    from tools.places import rehouse
    f = ROOT / "newworld/places" / place / "people.jsonl"
    people, stands, done = rows_of(f), {}, []
    if cat is None:
        from tools.places.draft_bundle import catalogue
        cat = catalogue()
    has = Counter(b["ref"] for p in people if (b := p.get("bed") or {}).get("ref"))
    for p in people:
        b = p.get("bed") or {}
        if not (b.get("ref") and b.get("space")):
            continue
        room = b["space"]
        if room not in stands:
            stands[room] = dict(rehouse.beds_of([r for r in rows_of(spaces(place) / room / "refs.jsonl") if not r.get("removed")], cat))
            stands[room, "ids"] = {r["id"] for r in rows_of(spaces(place) / room / "refs.jsonl") if not r.get("removed")}
        if b["ref"] in stands[room, "ids"]:
            continue
        free = next((i for i, n in stands[room].items() if has[i] < n), None)
        if free:
            has[free] += 1
            p["bed"] = dict(b, ref=free)
            done.append(f"{p.get('name') or p['id']} sleeps in {free} in {room}")
    if done:
        from tools.places import hands
        hands.write_rows(f, people)
    return done


def lost_beds(place: str) -> list:
    """Whoever sleeps in a bed that no longer stands."""
    stood: dict = {}
    out = []
    for p in rows_of(ROOT / "newworld/places" / place / "people.jsonl"):
        b = p.get("bed") or {}
        if b.get("ref") and b.get("space"):
            if b["space"] not in stood:
                stood[b["space"]] = {r["id"] for r in rows_of(spaces(place) / b["space"] / "refs.jsonl") if not r.get("removed")}
            if b["ref"] not in stood[b["space"]]:
                out.append(f"{p.get('name') or p['id']}'s bed in {b['space']}")
    return out


OPEN_FLAME = re.compile(r"fxfirewithembers|campfire\d*burning", re.I)


def ours_in(place: str, room: str) -> list:
    """The things of ours that stand in a room: the city's own models and the lights are none."""
    return [r for r in rows_of(spaces(place) / room / "refs.jsonl") if r.get("pos") and r.get("base") and r.get("kind") != "light" and not r.get("removed") and not (r.get("kit") or {}).get("room")]


def made_full(word: str, said: dict) -> bool:
    """A rack or shelf that is never bare: its own model has its goods in it (a shelf of folded cloth, a weapon rack with fixed weapons), or it has nowhere to lay
    any (a cloth rack, the end piece of a run of shelves)."""
    from tools.places.placing.table import kept
    if re.search(r"\bof (folded cloth|cloth bolts)|open sack stand", word) or "fixed" in str(said.get("for") or ""):
        return True
    try:
        return said.get("kind") != "over" and not kept(word, said)["tops"]
    except (Exception, SystemExit):  # noqa: BLE001 - a piece no archive here holds is not judged
        return False


def out_of_place(place: str, rooms: list, cat: dict | None = None, shape=None) -> dict:
    """{what is wrong: [the things]} of the rooms as they stand, by the pieces' real triangles: shelves and racks with nothing on them, beds over an open
    flame, things under the room's water that nobody said lie there."""
    import numpy as np

    from tools.places import interiors, layout
    from tools.places.placing import hung
    from tools.places.placing.geom import Rays
    from tools.places.placing.table import words
    if cat is None:
        from tools.places.draft_bundle import catalogue
        cat = catalogue()
    shape, shelf = shape or hung.measured, re.compile(r"shelf|shelves|rack|peg|rail of hooks")
    holds = {b: w for w, d in words().items() if (d.get("kind") == "shelf" or shelf.search(w)) and not made_full(w, d) for b in [d.get("base"), *(d.get("makes") or {}).values()] if b}
    out: dict = {"shelves with nothing on them": [], "beds over a flame": [], "things under water": []}
    for room in rooms:
        rows, f = ours_in(place, room), spaces(place) / room / "space.json"
        water = (json.loads(f.read_text()).get("water") or {}).get("height") if f.exists() else None
        at, named = np.array([r["pos"] for r in rows], float).reshape(-1, 3) / 70, [f"{(cat.get(r['base']) or {}).get('edid')} {(cat.get(r['base']) or {}).get('model')}" for r in rows]
        flames = at[[bool(OPEN_FLAME.search(n)) for n in named]] if rows else at
        for n, r in enumerate(rows):
            bed = interiors.BED_WORDS.search(named[n]) and not interiors.BED_NOT.search(named[n])
            low = water is not None and r.get("layout") and at[n, 2] * 70 < water
            if r["base"] not in holds and not low and not (bed and len(flames)):
                continue
            try:
                q = np.asarray(layout.world_tris(dict(r, rot=r.get("rot") or [0, 0, 0], scale=r.get("scale") or 1.0), shape(r["base"])), float)
            except (Exception, SystemExit):  # noqa: BLE001 - a shape no archive here holds is not judged
                continue
            lo, hi, who = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0), f"{room} {r['id'].split('.')[-1]} {named[n].split()[0]}"
            if r["base"] in holds:
                on = (at[:, :2] > lo[:2] - 0.08).all(1) & (at[:, :2] < hi[:2] + 0.08).all(1) & (at[:, 2] > lo[2] - 0.6) & (at[:, 2] < hi[2] + 0.1)
                on[n] = False
                if not any(rows[k]["base"] not in holds for k in np.flatnonzero(on)):
                    out["shelves with nothing on them"].append(who)
            if bed and len(flames) and np.isfinite(Rays(q).cast(flames, (0.0, 0.0, 1.0), 2.0)[0]).any():
                out["beds over a flame"].append(who)
            if low and hi[2] * 70 < water and not re.search("water|drown|sunk|flood", str(r.get("why") or ""), re.I):
                out["things under water"].append(who)
    return {k: v for k, v in out.items() if v}


def stocked(a) -> int:
    """The stock rows of everything that stands: containers, loose things, then the rules over them."""
    tool("tools.places.stock.fill", a.place, "--placed")
    tool("tools.places.placing", "loose", a.place, "--every", "--write")
    return tool("tools.places.stock.rules", a.place)


def do_move(a) -> int:
    if a.open and tool("tools.places.placing", "moved", a.place, "--rooms", ",".join(a.open)):
        return said("move", "each thing told above has no free place near its own: give it another wall in its room's list, or take it out of the list")
    return 0


def do_follow(a) -> int:
    if not a.open:
        return 0
    bad, only = [], ["--rooms", ",".join(a.open)]
    tool("tools.places.placing", "lamps", a.place, *only, "--write", "no more lamps on a spot than Skyrim's rooms have")
    for v, of in (("borne", "things that would fall"), ("hangs", "things that hang on nothing")):
        if tool("tools.places.placing", v, a.place, *only):
            bad.append(of)
    if stocked(a):         # after the last thing is taken up, so that no row is left for one that is gone
        bad.append("the stock rules' breaks")
    if tool("tools.places", "serves", a.place, "--owed"):
        bad.append("the programme's faults")
    if tool("tools.places.placing", "walled", a.place, *only):
        bad.append("things through a wall (`--rooms <room> --things <the row of its list>` places each anew, `thing <place> move` takes it aside)")
    for line in [] if a.dry else beds_given(a.place):
        print(f"  {line}")
    if not a.dry:           # the tables every later check reads are made from what was just written
        tool("tools.newworld.refresh")
    for what, got in {**({"beds that are gone": q} if (q := lost_beds(a.place)) else {}), **out_of_place(a.place, a.open)}.items():
        for line in got:
            print(f"  {what}: {line}")
        bad.append(what)
    return said("follow", f"cure {'; '.join(bad)}, each in its room's list or its record, never by hand in refs.jsonl, where the next run undoes it") if bad else 0


def state(a, item: str, ok: int, of: int, what: str) -> None:
    """The place's figure on the owner's chart, as each count ends: `furnishing` for its rooms, `dressing` for its streets and spaces."""
    if not a.dry and of:
        run(sys.executable, "tooling/place_progress.py", "set", a.place, f"{item}={int(100 * ok / of)}", f"{ok} of {of} {what} at Skyrim's figure for their kind", "--by", a.by, "--measured")


def at_figure(place: str) -> tuple[int, int]:
    """(rooms at the figure, rooms the place has): every room is one of the place's, whether or not this command was ever asked for it."""
    f = Path.home() / ".argonia/state" / f"furnish-density-{place}.json"
    read = {**targets_of(place), **(json.loads(f.read_text()) if f.exists() else {})}          # the last reading of each, by whichever lane
    every = [d.name for d in spaces(place).iterdir() if d.name != "exterior" and (d / "refs.jsonl").exists()]
    return sum(r in read and read[r].get("under") == [] for r in every), len(every)


def do_count(a) -> int:
    from tools.places.placing import enough
    base, rooms = Path.home() / ".argonia/scratch/furnish" / a.place, a.kit + a.own
    if a.dry:
        under = []
        for r in rooms:
            f = base / r / "taken.json"
            got = json.loads(f.read_text()) if f.exists() else {}
            under += [r] * bool(targets_of(a.place)[r]["under"] and (not got.get("much") or enough.short(got["much"], got["like"])))
        ok = len(rooms) - len(under)
    else:
        measure(a.place, rooms, a.src)
        now = targets_of(a.place)
        under = [r for r in rooms if now[r]["under"]]
        ok, of = at_figure(a.place)
        state(a, "furnishing", ok, of, "rooms")
    if under:
        tool("tools.places.placing", "why", a.place, *under)
    print(f"{a.place}: {ok} rooms at the figure, {len(under)} of those asked for under it")
    return said("count", f"add to the lists of {', '.join(under)} all that is told above, in one go, then ask for them: `--rooms {','.join(under)}`") if under else 0


# ---- the streets and spaces ---------------------------------------------------------------------------------------------

def grounds_wrong(table: dict) -> list:
    """What in the outdoor list cannot be filled, in words."""
    out = []
    for r in table.get("spaces") or []:
        name = r.get("space") or "/".join(r.get("zones") or ["?"])
        if r.get("bare") and not str(r.get("of") or "").strip():
            out.append(f"{name}: no ground is bare by its use; `bare` is for ground another place's list holds, and `of` names that place")
        if not str(r.get("why") or "").strip():
            out.append(f"{name}: `why` does not say who uses it and what for")
        if not r.get("bare") and not (r.get("sets") or r.get("things") or r.get("growth") or (table.get("defaults") or {}).get("growth")):
            out.append(f"{name}: nothing is asked for in it")
    return out


def grounds_thin(table: dict, space: dict) -> list:
    """What the outdoor list asks for too little of, before anything is placed. `space`: {a row's name: {want: the things Skyrim sets down on so much ground
    of its kind, stands: those there already, asked: those its own sets and things come to, homes: how many houses open on it}}."""
    out, usual = [], table.get("defaults") or {}
    for r in table.get("spaces") or []:
        name = r.get("space") or "/".join(r.get("zones") or ["?"])
        if r.get("bare"):
            continue
        q = space.get(name) or {}
        grown = r.get("growth", usual.get("growth")) or {}
        if not (grown.get("climb") and grown.get("foot")) and not (grown.get("why") and {"climb", "foot"} <= set(grown)):      # none of one is said, with why
            out.append(f"{name}: `growth` says no `climb` or no `foot`; plants are most of what is seen in a street of Skyrim's")
        if r.get("country"):        # a road through open country has the wild at its verges; what is set down belongs to where people stop
            continue
        if not (r.get("sets") or r.get("things") or q.get("homes") and r.get("fronts", usual.get("fronts"))):
            out.append(f"{name}: nothing in it says whose it is; ask for a set of the people who use it")
        short = q.get("want", 0) - q.get("stands", 0) - q.get("asked", 0)
        if short > 1 and not r.get("goods", usual.get("goods")):
            out.append(f"{name}: thin by about {round(short)} things of the {round(q['want'])} such ground of Skyrim's has; ask for more sets, or give the place its common `goods`")
    return out


def grounds_measured(place: str, table: dict) -> dict:
    """Each row's ground beside Skyrim's, for `grounds_thin` and its author."""
    from tools.places import layout
    from tools.places.placing import compose, goods, outdoors, streets
    from tools.places.placing.street_life import STOOD
    sets, out = compose.sets(), {}
    names = [r.get("space") or "/".join(r.get("zones") or ["?"]) for r in table["spaces"] if not r.get("bare")]
    for name, r in zip(names, streets.spaces(place, table), strict=True):
        (area, project, kind), rate = goods.ground(r, place), STOOD
        asked = [q.get("set") for q in r.get("things") or []]
        out[name] = dict(area=round(area.area), want=rate[kind]["things"] * area.area / 100, opens=rate[kind]["opens"] * area.area / 100,
                         stands=goods.standing(place, area, name, project), asked=sum(goods.size(sets[k]) for k in (str(q).split("@")[0] for q in asked) if k in sets),
                         homes=0 if r.get("draft") else len(list(outdoors.homes_in(r, place, layout.kit_site(place)))))
    return out


def do_ground(a) -> int:
    f = ROOT / "newworld/places" / a.place / "outdoors.json"
    if not f.exists():
        tool("tools.places.placing", "stretches", a.place)
        return said("ground", f"write {f}: a row for each street stretch told above and each of the kit's zones (skill place-interiors, references/streets-and-spaces.md)")
    table = json.loads(f.read_text())
    bad = grounds_wrong(table)
    if not bad:
        space = grounds_measured(a.place, table)
        for name, q in space.items():
            print(f"  {name}: {q['area']} m2, {q['homes']} doors; such ground of Skyrim's has {q['want']:.0f} things set down, {q['opens']:.0f} of them open; "
                  f"{q['stands']} stand there, its own sets ask for {q['asked']:.0f}")
        bad = grounds_thin(table, space)
    if bad:
        print("\n".join(f"  {q}" for q in bad))
        return said("ground", f"cure the {len(bad)} rows told above in {f}")
    return 0


def spaces_listed(place: str) -> list:
    """The streets and spaces of the place's outdoor list, by name."""
    f = ROOT / "newworld/places" / place / "outdoors.json"
    if not f.exists():
        return []
    return [r.get("space") or "/".join(r.get("zones") or ["?"]) for r in json.loads(f.read_text()).get("spaces") or [] if not r.get("bare")]


def ops_of(place: str) -> Path:
    return ROOT / "out/places/outdoors" / place / "ops.json"


def saves_of(spaces: list, most: int = 1800) -> list:
    """The spaces' strokes as saves of whole spaces, each no longer than `most` strokes (a space alone may be): a city's whole dressing in
    one save is a file past the size the no-assets guard takes for ours."""
    out = [[]]
    for s in spaces:
        if out[-1] and sum(map(len, out[-1])) + len(s) > most:
            out.append([])
        out[-1].append(s)
    return out if spaces else []


def still_to_do(strokes: list, stands: dict) -> list:
    """A space's strokes without those the files hold already ({id: row} as it stands). A space placed by an earlier call and not
    placed again brings the strokes of that call with it: a thing that stands is not put down twice, and one a hand has moved since stays moved."""
    def same(r):
        w = stands.get(r["id"])
        return w and all(w.get(k) == r.get(k) for k in ("base", "pos", "rot", "scale"))
    out = {o["id"] for o in strokes if o["op"] == "ref.remove"}
    there = {o["ref"]["id"] for o in strokes if o["op"] == "ref.add" and (same(o["ref"]) or o["ref"]["id"] in stands and o["ref"]["id"] not in out)}
    return [o for o in strokes if (o["ref"]["id"] not in there if o["op"] == "ref.add" else o["op"] != "ref.remove" or o["id"] in stands and o["id"] not in there)]


def do_streets(a) -> int:
    how = ["--things", a.things] if a.things else ["--again", "--why", a.write] if a.again else ["--first", ",".join(a.first_spaces)] if a.first_spaces else []
    if tool("tools.places.placing", "streets", a.place, *(a.spaces or a.first_spaces), *how, *([] if a.dry else ["--people"])):
        return said("streets", "each space not clear says why in its log.txt; ground no row holds wants a row; `streets <place> <space> --ground` draws where a thing may stand")
    if a.dry:
        return 0
    from tools.places.placing.streets import slug
    ran = ops_of(a.place).parent
    strokes = [json.loads((ran / slug(k) / "ops.json").read_text()) for k in json.loads((ran / "summary.json").read_text())["spaces"]]       # those this run placed: no other street is written
    if not strokes:
        return 0
    from tools.places.look import verbs
    stands = {r["id"]: r for r in rows_of(ROOT / "newworld/places" / a.place / "spaces/exterior/refs.jsonl")}
    from tools.places.placing import thrift
    if not a.things:
        strokes = thrift.sown(a.place, strokes, stands, ops_of(a.place).parent / "thrift.json", print)       # a street is planted at Skyrim's cost, never cut to it later
    for part in saves_of([t for s in strokes if (t := still_to_do(s, stands))]):
        got = verbs.write_agent_save(a.place, part, a.write or f"{a.place}'s streets and spaces dressed to Skyrim's figure")
        print(f"written: {got['ops']} strokes, {got['save']}")
    new = sorted({t["ref"]["id"] for s in strokes for t in s if t["op"] == "ref.add"})
    if new and tool("tools.places", "draft", "bare", a.place, "--only", ",".join(["goods", "paving", *new])):           # what was set down in the grass gets a trodden patch: no reed through a cask's lid
        return said("streets", "the ground under the goods was not bared: its reason is told above")
    if tool("tools.places.rest", a.place, "--space", "exterior", "--set"):
        return said("streets", "a thing told above still stands on an edge: turn it in its list, or lean it where a wall is")
    if rooted(a.place):
        return said("streets", "what grows there was not read against the ground and the doors: its reason is told above")
    return said("streets", "cure the stock rules' breaks told above") if stocked(a) else 0


def rooted(place: str) -> int:
    """What grows outdoors read once more as the files stand, the spaces kept from an earlier run with them: each plant on the ground of
    today (a shore laid back since lowers it), none on paving, none with its leaves in a door's way."""
    return next((bad for how in ("--ground", "--doorways") if (bad := tool("tools.places.kit_plants", place, how))), 0)


def do_view(a) -> int:
    out = a.home / "view.json"
    a.home.mkdir(parents=True, exist_ok=True)
    rc = tool("tools.places.placing", "bare", a.place, "--out", out, *(["--ops", ops_of(a.place)] if a.dry else []))
    from tools.places.placing import street_life
    rows, bar = json.loads(out.read_text()), street_life.bar()
    under = [r["name"] for r in rows if r["dressed"] < bar[r["kind"]]["dressed"] or r["blank"] > bar[r["kind"]]["blank"]]
    state(a, "dressing", len(rows) - len(under), len(rows), "streets and spaces")
    return said("view", f"more growth, or another trade's set, in the rows of {', '.join(under[:12])}{' and more' if len(under) > 12 else ''}") if rc else 0


# ---- the end ------------------------------------------------------------------------------------------------------------

def unkept(src: Path | None, rooms: list) -> list:
    """The rooms whose builder's list, as it was placed, is on no branch of the kit's own repository: the next run would start from an older one."""
    kit = next((p for p in (src, *src.parents) if (p / "kits/core/furnish/put.py").exists()), None) if src and rooms else None
    if kit is None:
        return []
    from tools.places.kit_intake import KIT_REPO

    def git(*q):
        return subprocess.run(["git", "-C", str(KIT_REPO), *q], capture_output=True, text=True).stdout
    git("fetch", "-q", "origin")
    base, held = str(src.relative_to(kit)), set()
    for ref in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split():
        held |= {(ln.split()[2], ln.split("\t")[1]) for ln in git("ls-tree", "-r", ref, "--", base).splitlines() if ln.endswith("furnish.json")}
    out = []
    for r in rooms:
        f = src / r / "furnish.json"
        if f.exists():
            blob = hashlib.sha1(b"blob %d\0" % f.stat().st_size + f.read_bytes()).hexdigest()
            out += [r] * ((blob, f"{base}/{r}/furnish.json") not in held)
    return out


def do_check(a) -> int:
    if gone := unkept(a.src, a.kit):
        return said("check", f"push the lists of {', '.join(gone)}, as they were placed ({a.src}), to the city's branch of the kit's repository")
    if run("bash", "tooling/check_my_place.sh", a.place):
        return said("check", "cure each red row told above at the list, the record or the tool that made it")
    return 0


def sample_of(place: str, names: list) -> list:
    """One in eight, three at the least, the same ones each time a place is asked."""
    names = sorted(names)
    return sorted(random.Random(f"furnish {place}").sample(names, min(len(names), max(AT_LEAST, -(-len(names) // ONE_IN)))))


def sampled(a) -> dict:
    f = a.home / "view.json"
    return dict(rooms=sample_of(a.place, a.kit + a.own), spaces=sample_of(a.place, [r["name"] for r in json.loads(f.read_text())]) if f.exists() else [])


def do_sample(a) -> int:
    from tools.places import look
    from tools.places.placing import rooms
    got, sheet, at = sampled(a), a.home / "sample.jpg", a.home / "stills"
    at.mkdir(parents=True, exist_ok=True)
    made, lost, opened = [], [], not look._alive()
    for r in got["rooms"]:
        rc = tool("tools.places.placing", "cell", a.place, r, "--out", at / r)
        made += [f for n in range(1, VIEWS + 1) if (f := at / r / f"view{n}.jpg").exists() and not rc]
        lost += [r] * bool(rc or not (at / r / "view1.jpg").exists())
    seen = {r["name"]: r.get("look") for r in json.loads((a.home / "view.json").read_text())} if got["spaces"] else {}
    for n in got["spaces"]:
        if not seen[n]:
            continue            # no stand of a walker in it: nothing to look from
        still, bad = rooms.shoot(a.place, None, dict(zip(("eye", "to"), seen[n])), at / f"{re.sub(r'[^a-z0-9]+', '-', n.lower())}.jpg")
        made += [still] if still else []
        lost += [f"{n}: {'; '.join(bad)}"] * (still is None)
    if opened:
        look.kill_daemon()
    if lost:
        print("\n".join(f"  {q}" for q in lost))
        return said("sample", "the stills told above were not made: give the same call again")
    rc = tool("tools.places", "look", a.place, "stills", *made, "--sheet", sheet)
    (a.home / "sample.json").write_text(json.dumps(dict(got, sheet=str(sheet), stills=[str(f) for f in made]), indent=1))
    return rc


def read_wrong(rows: list) -> list:
    """The rows of a cold read that nobody answered."""
    out = []
    for r in rows:
        if not str(r.get("what") or "").strip():
            out.append("a row with no `what`")
        elif not (r.get("check") or r.get("left")):
            out.append(f"{r.get('where')}: {r['what']}")
    return out


def do_read(a) -> int:
    f, sheet = a.home / "read.jsonl", a.home / "sample.jpg"
    if not f.exists():
        return said("read", f"one `inspector` with no brief reads the stills of {a.home / 'sample.json'} ({sheet}) once; its faults go into {f}, "
                            'a row each {"where", "what"}, an empty file when it finds none')
    if owed := read_wrong(rows_of(f)):
        print("\n".join(f"  {q}" for q in owed))
        return said("read", f"answer each fault told above in {f}: `check` (the test or the refusal that now finds it in every room of every place) or `left` (the reason: a matter of taste, or true of Skyrim's own)")
    return 0


# ---- what each step reads -------------------------------------------------------------------------------------------------

def opened(home: Path, named: list, every: list, stand: set, kind: str) -> list:
    """The rooms (or streets) this call works on: those asked for by name, or with none said those never furnished and those an earlier
    call began on and did not end (`<home>/open.json`), so that the same call given again goes on with them."""
    f = home / "open.json"
    half = json.loads(f.read_text()).get(kind) or [] if f.exists() else []
    return list(named) or [r for r in every if r not in stand or r in half]


def began(home: Path, rooms: list, spaces: list, ended: bool = False) -> None:
    """The rooms and streets this call furnishes for the first time, added to (or once it has ended, taken from) those earlier calls began on."""
    f = home / "open.json"
    was = json.loads(f.read_text()) if f.exists() else {}
    now = {k: sorted(set(was.get(k) or []) - set(v) if ended else {*(was.get(k) or []), *v}) for k, v in (("rooms", rooms), ("spaces", spaces))}
    home.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(now))


def laid_now(a) -> set:
    """The ids of what an edit of the things named put down or took out."""
    from tools.places.placing import asked
    from tools.places.placing.streets import slug
    return asked.laid(Path.home() / ".argonia/scratch/furnish" / a.place, a.open if a.rooms else []) | asked.laid(ops_of(a.place).parent, [slug(q) for q in a.open_spaces] if a.spaces else [])


def reads(a, step: str) -> dict:
    """What a step stands on. A list or a place file that moves while its step runs is told, and the step is not kept (finish.chain)."""
    place, rooms = a.place, a.kit + a.own
    # the steps before `place` and it alone read the lists; what comes after reads the files they came to
    got = {"asked": json.dumps([rooms, a.open, a.open_spaces, a.dry, str(a.src), a.things, a.write if a.things or a.again else ""])}
    if step in ("targets", "move", "follow", "count"):
        got |= {f"room {r}": room_key(place, r) for r in rooms}
    if step in ("lists", "place"):
        got |= {f"{F.BY_HAND}list {r}": F._sha(f) for r in rooms if (f := list_of(place, r, a.src)).exists()}
        got |= {f"kind and size of {r}": json.dumps({k: v for k, v in d.items() if k not in ("rows", "under", "floor_bare", "wall_used", "holds")}) for r, d in targets_of(place).items() if r in rooms}
    if step == "follow":
        got |= F._files([ROOT / "newworld/places" / place / "people.jsonl", ROOT / "newworld/sources/stock/places" / f"{place}.json", ROOT / "newworld/sources/programmes" / f"{place}.json"])
    if step in ("ground", "streets", "view"):
        got |= F._files([ROOT / "newworld/places" / place / "outdoors.json"])
    if step == "view":
        got |= {"outdoors": F._sha(f) for f in [spaces(place) / "exterior" / "refs.jsonl", *([ops_of(place)] if a.dry else [])] if f.exists()}
    if step == "check":
        got |= F.place_files(place, ROOT / "newworld/places")
        got |= {f"{F.BY_HAND}list {r}": F._sha(f) for r in a.kit if (f := list_of(place, r, a.src)).exists()}
    if step in ("sample", "read"):
        got["the sample"] = json.dumps(sampled(a))
    if step == "read":
        got |= F._files([a.home / "read.jsonl"])
    return got


def steps_of(a) -> list:
    part = {"rooms": ROOMS, "streets": STREETS}.get(a.part, STEPS)
    if not is_kit(a.place):
        part = [s for s in part if s not in STREETS]        # its streets are its source's, dressed as references/streets-and-spaces.md says
    if a.dry:
        part = [s for s in part if s not in ("move", "follow", "check", "sample", "read")]
    elif a.things:          # a thing changed asks nothing more of its room than that it stands
        part = ["streets" if a.spaces else "place", "check"]
    elif a.spaces and not a.rooms:
        part = [s for s in part if s in STREETS or s == "check"]
    elif a.rooms:
        part = [s for s in part if s not in ("sample", "read") and (a.part or a.spaces or s not in STREETS)]     # the sample is the whole place's, at its end; a room changed asks nothing of the streets
    me = [sys.executable, "-m", "tools.places", "furnish", *a.argv, "--do"]
    return [F.Step(s, [*me, s] if s in part else None, lambda s=s: reads(a, s), heavy=False) for s in STEPS]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places furnish", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place")
    ap.add_argument("--from", dest="given", metavar="FOLDER", help="the kit's folder of room folders; remembered")
    ap.add_argument("--rooms", metavar="A,B", help="those rooms alone")
    ap.add_argument("--spaces", metavar="A,B", help="those streets and spaces alone, by their names in outdoors.json")
    ap.add_argument("--things", metavar="A,B", help="the rows of the list that were written, changed or taken out: only they are placed, among all that stands")
    ap.add_argument("--again", action="store_true", help="the rooms or spaces asked for laid whole anew: only on his ask, quoted in --write")
    ap.add_argument("--part", choices=("rooms", "streets"), help="that half alone")
    ap.add_argument("--write", metavar="WHY", help="the reason kept with what is written")
    ap.add_argument("--dry", action="store_true", help="worked out and measured, nothing of the place written")
    ap.add_argument("--by", default="furnish", metavar="AGENT", help="who states the figure")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--step", choices=STEPS, help="run this step whatever is kept, then go on")
    g.add_argument("--only", choices=STEPS, help="run this step alone")
    ap.add_argument("--do", choices=STEPS, help=argparse.SUPPRESS)
    g.add_argument("--why", action="store_true", help="why each room is under its mark: what its last run came to, what it wants still, each row left out and the reason")
    g.add_argument("--fill", action="store_true", help="each written list that is short brought to its count: refused rows out, stores and hangings in on free wall (placing/topup.py)")
    g.add_argument("--spot", metavar="PIECE", help="where such a piece (`free`: anything) can stand in each room with all its list in it, as relations to write (placing/topup.py)")
    a = ap.parse_args(argv)
    if not (ROOT / "newworld/places" / a.place / "place.json").exists():
        ap.error(f"no place {a.place}")
    if left_alone(a.place):
        ap.error(f"the owner leaves {a.place} as it is (docs/place-progress/places.json, as_is): only what he asked for there is changed")
    a.home = HOME / a.place
    a.src = builders(a.place, a.given, a.home)
    if a.src and not a.src.is_dir():
        ap.error(f"no folder {a.src}: give --from again")
    a.kit, a.own = rooms_of(a.place, a.rooms, a.src)
    a.spaces = [q.strip() for q in (a.spaces or "").split(",") if q.strip()]
    if a.again and not (a.rooms or a.spaces):
        ap.error("--again is for the rooms or spaces asked for by name: --rooms A,B or --spaces A,B")
    from tools.places.placing import asked
    if a.things and not (a.rooms or a.spaces) or a.things and a.rooms and a.spaces:
        ap.error("--things goes with --rooms or with --spaces")
    a.open = opened(a.home, a.rooms.split(",") if a.rooms else [], [] if a.spaces else a.kit + a.own, asked.furnished(a.place), "rooms")
    a.open_spaces = opened(a.home, a.spaces, [] if a.rooms else spaces_listed(a.place), asked.dressed(a.place), "spaces")
    half = json.loads((a.home / "open.json").read_text()) if (a.home / "open.json").exists() else {}
    a.first = [r for r in a.open if r not in asked.furnished(a.place) or r in (half.get("rooms") or [])]
    a.first_spaces = [r for r in a.open_spaces if r not in asked.dressed(a.place) or r in (half.get("spaces") or [])]
    if (a.rooms or a.spaces) and a.only in (None, "place", "streets") and not (a.things or a.dry or a.why or a.fill or a.spot or asked.his_ask(a.write)):
        if stands := [r for r in [*(a.open if a.rooms else []), *(a.open_spaces if a.spaces else [])] if r not in a.first + a.first_spaces]:
            ap.error(f"{', '.join(stands)}: furnished already, and {asked.NOT_HIS}")
    a.argv = [q for n, q in enumerate(argv) if q not in ("--step", "--only") and (n == 0 or argv[n - 1] not in ("--step", "--only"))]
    if a.why:
        from tools.places.placing import enough
        print("\n".join(enough.why(a.place, r) for r in a.kit + a.own))
        return 0
    if a.fill or a.spot:
        if not a.kit:
            ap.error("--fill and --spot are for rooms with a builder's list (--from); a carried room's run goes through its rows again until the room is full")
        from tools.places.placing import topup
        return topup.spot(a.place, a.src, a.kit, a.spot) if a.spot else topup.main(a.place, a.src, a.kit)
    if a.do:
        with contextlib.nullcontext() if a.dry else asked.alone(a.place, a.open, a.open_spaces, ids=(lambda: laid_now(a)) if a.things else None):
            return globals()[f"do_{a.do}"](a)
    with F.alone(a.home):
        if not a.dry:           # what this call works on is remembered until it ends, so that a room half done is not taken for a furnished one
            began(a.home, a.first, a.first_spaces)
        first = a.step or ("place" if (a.again or a.things) and a.rooms else "streets" if a.again or a.things else None)       # asked for, so done
        rc = F.chain(a.place, steps_of(a), a.home / ("dry" if a.dry else "steps"), lambda names: contextlib.nullcontext(), None if a.only else first, a.only, verb="furnish")
        if not rc and not a.dry and not a.only:
            began(a.home, a.first, a.first_spaces, ended=True)
            if a.open or a.open_spaces:
                print(f'the files are as asked; what is built of them is edited by: python -m tools.places built edit {a.place} --changed --why "<why>"')
        return rc


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.exit(main(sys.argv[1:]))
