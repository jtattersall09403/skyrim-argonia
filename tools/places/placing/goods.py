"""As many things set down on a street or a yard as Skyrim's has: what a space's own row and its houses' fronts leave
short is drawn from the place's list of common goods.

    "goods": {"casks": 3, "wood store": 2, "cargo": 1}      in outdoors.json's defaults, or in a row for a space of its own kind

The number beside a set is its share. What stands on the ground already is counted, and what the row asks for; the rest is
drawn by the space's seed, each set as often as its share and never the same one twice running, and finds its own place
along a wall like any other. The same is then done for what a player can open (openable.py): where the sets a space has bring too
few casks, sacks and lidded jars, more are drawn of the goods that have them. Most of Skyrim's door goods are casks, wood and crates in small groups
(sources/life, street_life.STOOD)."""
from __future__ import annotations

from .lay import number

STANDS = 0.7        # the part of a set's things that find room, as Gideon's runs left them


def size(s: dict) -> float:
    return (1 + len(s.get("parts") or [])) * STANDS


def short(rate: float, area: float, standing: int, asked: float) -> float:
    return rate * area / 100 - standing - asked


def opens(s: dict, roles: dict, can: set) -> float:
    """The things of a set that can be given as containers and find room. `can`: the bases that have a container of the same model."""
    n = 0.0
    for p in [s["anchor"], *(s.get("parts") or [])]:
        got = roles.get(p.get("role")) or []
        got = [q["base"] if isinstance(q, dict) else q for q in (got if isinstance(got, list) else [got])]
        n += sum(q in can for q in got) / max(1, len(got)) * float(p.get("chance", 1.0))
    return n * STANDS


def draw(want: float, share: dict, sets: dict, seed: str, size=size) -> list:
    """The sets, in the order drawn, whose things make up `want`. `size`: what of a set counts."""
    out, given = [], dict.fromkeys(share, 0)
    while want > 1.0 and share:
        n = len(out)
        k = min((q for q in share if len(share) == 1 or not out or q != out[-1]), key=lambda q: ((given[q] + number(seed, q, given[q], "goods")) / share[q], q))
        given[k] += 1
        out.append(k)
        want -= size(sets[k])
        if n > 60:
            break
    return out


def standing(place: str, area, own: str, project, opening: bool = False) -> int:
    """The things set down within three metres of the ground (`area`, in the kit's own metres), or those of them that open (`opening`), this
    space's own layout left out."""
    import json
    from pathlib import Path

    from tools.places.draft_bundle import catalogue
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    return stood((json.loads(x) for x in f.read_text().splitlines() if x.strip()), area, project, own, catalogue(), opening)


def stood(rows, area, project, own: str, cat: dict, opening: bool = False) -> int:
    """How many of the rows are set down there. `project`: where the kit's own metres begin in the world, in game units."""
    import shapely as sh

    from .street_life import KIT_LIFE, NOT_LIFE, SETS_DOWN, UNITS
    near, n = area.buffer(3.0), 0
    for r in rows:
        if str(r.get("layout") or "").lower() == own.lower() or r.get("removed") or not sh.contains_xy(near, *((r["pos"][k] - project[k]) / UNITS for k in (0, 1))):
            continue
        b = cat.get(r["base"]) or {}
        name = str(b.get("edid"))
        if opening and (b.get("kind") or r.get("kind")) != "container":
            continue
        n += bool(KIT_LIFE.search(name) if r.get("kit") else (b.get("kind") or r.get("kind")) in SETS_DOWN and not NOT_LIFE.search(name))
    return n


def ground(lay: dict, place: str) -> tuple:
    """The space's ground in its own measure, where that measure begins in the world, and whether Skyrim's streets or its yards are its like."""
    from pathlib import Path

    import shapely as sh

    from tools.places import layout

    from . import drafted, outdoors
    if draft := outdoors.draft_of(place, lay):
        rows = draft.rows(lay.get("zones") or [])
        return sh.union_all([draft.zone(r) for r in rows]), draft.project, "street" if all(r.get("use") in drafted.OPEN for r in rows) else "space"
    site = layout.kit_site(place)
    return outdoors.outline_of(lay, outdoors.zones_of(Path(site["dir"]))), site["project"], "street" if lay.get("street") else "space"


def add(lay: dict, place: str) -> dict:
    """The description with the goods its ground is short of."""
    if not lay.get("goods"):
        return lay
    from . import compose
    from .openable import TWINS
    from .street_life import STOOD
    sets = compose.sets()
    lost = [k for k in lay["goods"] if k not in sets]
    if lost:
        raise SystemExit(f"goods: no set called {lost}")
    (area, project, kind), name = ground(lay, place), str(lay.get("name") or lay.get("space"))
    things = list(lay.get("things") or [])
    asked = sum(size(sets[t["set"]]) for t in things if t.get("set") in sets)
    want = short(STOOD[kind]["things"], area.area, standing(place, area, name, project), asked)
    drawn = draw(want, lay["goods"], sets, name)
    roles, can = compose.palette(lay["palette"]), {f"ware:{k}" for k in TWINS}
    holds = {k: v for k in sets if (v := opens(sets[k], roles, can)) > 0}
    want = short(STOOD[kind]["opens"], area.area, standing(place, area, name, project, True), sum(holds.get(k, 0) for k in [*(t.get("set") for t in things), *drawn]))
    drawn += draw(want, {k: v for k, v in lay["goods"].items() if k in holds}, sets, f"{name}, opened", lambda q: opens(q, roles, can))
    for n, k in enumerate(drawn):
        things.append({"set": k, "id": f"goods{n + 1}", "optional": True, "why": f"{sets[k]['about']} (common goods of the place)"})
    return dict(lay, things=things)
