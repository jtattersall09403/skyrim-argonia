"""As many things set down on a street or a yard as Skyrim's has: what a space's own row and its houses' fronts leave
short is drawn from the place's list of common goods.

    "goods": {"casks": 3, "wood store": 2, "cargo": 1}      in outdoors.json's defaults, or in a row for a space of its own kind

The number beside a set is its share. What stands on the ground already is counted, and what the row asks for; the rest is
drawn by the space's seed, each set as often as its share and never the same one twice running, and finds its own place
along a wall like any other. Most of Skyrim's door goods are casks, wood and crates in small groups
(sources/life, street_life.STOOD)."""
from __future__ import annotations

from .lay import number

STANDS = 0.7        # the part of a set's things that find room, as Gideon's runs left them


def size(s: dict) -> float:
    return (1 + len(s.get("parts") or [])) * STANDS


def short(rate: float, area: float, standing: int, asked: float) -> float:
    return rate * area / 100 - standing - asked


def draw(want: float, share: dict, sets: dict, seed: str) -> list:
    """The sets, in the order drawn, whose things make up `want`."""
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


def standing(place: str, area, own: str) -> int:
    """The things set down within three metres of the ground (`area`, in the kit's own metres), this space's own layout left out."""
    import json
    from pathlib import Path

    from tools.places.draft_bundle import catalogue
    from tools.places.layout import kit_site
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    return stood((json.loads(x) for x in f.read_text().splitlines() if x.strip()), area, kit_site(place)["project"], own, catalogue())


def stood(rows, area, project, own: str, cat: dict) -> int:
    """How many of the rows are set down there. `project`: where the kit's own metres begin in the world, in game units."""
    import shapely as sh

    from .street_life import KIT_LIFE, NOT_LIFE, SETS_DOWN, UNITS
    near, n = area.buffer(3.0), 0
    for r in rows:
        if str(r.get("layout") or "").lower() == own.lower() or r.get("removed") or not sh.contains_xy(near, *((r["pos"][k] - project[k]) / UNITS for k in (0, 1))):
            continue
        b = cat.get(r["base"]) or {}
        name = str(b.get("edid"))
        n += bool(KIT_LIFE.search(name) if r.get("kit") else (b.get("kind") or r.get("kind")) in SETS_DOWN and not NOT_LIFE.search(name))
    return n


def add(lay: dict, place: str) -> dict:
    """The description with the goods its ground is short of."""
    if not lay.get("goods"):
        return lay
    from pathlib import Path

    from tools.places import layout

    from . import compose, outdoors
    from .street_life import STOOD
    sets, zones = compose.sets(), outdoors.zones_of(Path(layout.kit_site(place)["dir"]))
    lost = [k for k in lay["goods"] if k not in sets]
    if lost:
        raise SystemExit(f"goods: no set called {lost}")
    area, name = outdoors.outline_of(lay, zones), str(lay.get("name") or lay.get("space"))
    things = list(lay.get("things") or [])
    asked = sum(size(sets[t["set"]]) for t in things if t.get("set") in sets)
    want = short(STOOD["street" if lay.get("street") else "space"]["things"], area.area, standing(place, area, name), asked)
    for n, k in enumerate(draw(want, lay["goods"], sets, name)):
        things.append({"set": k, "id": f"goods{n + 1}", "optional": True, "why": f"{sets[k]['about']} (common goods of the place)"})
    return dict(lay, things=things)
