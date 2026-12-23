"""What stands before each house of a street: chosen from who lives there, for every door of the space, by one table.

A street's description says `"fronts": true` and lists no house. The space's doors are read from the kit's own record of
them, each door's household from the place's people (household.facts, as indoors), and fronts.json turns those facts into
sets: what the trade leaves at its door first, then what any house has, drawn so that no two neighbours start alike. Each
set finds its own place along its own house's wall (`within` keeps it there), so nothing here holds a distance along it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .household import facts, holds
from .lay import number

HERE = Path(__file__).parent
REACH = 5.5         # how far from its door a house's own things may stand
UNITS = 70.0


def room_of(slot: str, rooms: set) -> str | None:
    """The room a kit door opens on, by the kit's own name for the building: `Tenement 34/entry.1` is Home34,
    `Upper gate eel seller/entry.1` HomeUpperGateEelSeller. None for a door with no room of ours behind it."""
    name = slot.split("/")[0]
    words = "".join(w[:1].upper() + w[1:] for w in re.split(r"[ _-]+", name))
    for r in (words, "Home" + words, "Home" + re.sub(r"\D", "", name) if name.startswith("Tenement") else ""):
        if r in rooms:
            return r
    return None


def doors_of(place: str, work: Path) -> list:
    """[(room, [x, y, z] in the world)]: each house door of the city at its foot."""
    f = Path(work) / "ProjectDraft" / "interactions.json"
    spaces = HERE.parents[2] / "newworld" / "places" / place / "spaces"
    rooms = {p.name for p in spaces.iterdir()} if spaces.exists() else set()
    out = []
    for d in json.loads(f.read_text()) if f.exists() else []:
        slot = str(d.get("slot") or "")
        if "/entry" in slot:
            r = room_of(slot, rooms)
            if r:
                out.append((r, [float(v) for v in d["pos"]]))
    return out


def rows_of(f: dict, table: dict, seed: str, before: str | None) -> list:
    """The sets of one house front, its trade's first. `before`: what the last house's common things began with."""
    own = [r for r in table["trades"] if holds(r.get("when"), f)]
    had = {r.get("like") for r in own} - {None}         # cloth hangs there for the trade already
    pool = [r for r in table["common"] if holds(r.get("when"), f) and r.get("like") not in had]
    pool.sort(key=lambda r: number(seed, f["seed"], r["set"], "front"))
    if before and len(pool) > 1 and pool[0]["set"] == before:
        pool.append(pool.pop(0))
    lo, hi = table["each"]
    n = lo + int(number(seed, f["seed"], "how many") * (hi - lo + 1))
    return own + pool[:max(1, n - len(own))]


def add(lay: dict, place: str, houses: list, sets: dict, table: dict | None = None) -> dict:
    """The description with every house's front written out as sets by word, each kept to its own house's wall."""
    table = table or json.loads((HERE / "fronts.json").read_text())
    things, last = list(lay.get("things") or []), None
    seed = str(lay.get("space"))
    for room in houses:
        f = facts(place, room, {})
        rows = rows_of(f, table, seed, last)
        common = [r["set"] for r in rows if r in table["common"]]
        last = common[0] if common else last
        for r in rows:
            s = sets[r["set"]]["anchor"]["stands"]
            like = {(f"front {room}" if k == "front" else k): w for k, w in (s.get("like") or {}).items()}
            things.append({"set": r["set"], "id": f"{room}-{r['set'].replace(' ', '')}", "optional": not r.get("must"),
                           "why": f"{f['seed']}, {f['trade'] or 'who lives there'}: {r.get('why') or sets[r['set']]['about']}",
                           "stands": {"like": like, "within": [f"front {room}", REACH]}})
    return dict(lay, things=things)
