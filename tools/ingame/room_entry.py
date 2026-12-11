"""How a walker's stand takes the player into a room, whatever the room's editor id.

The console's `coc` takes a cell's editor id as one word: an id with a dot or a space (our rooms are `ANP_<space id>`,
and a space id can be `01ArgonianHouseinside.3`) is cut or refused, quoted or not. A room whose id the console cannot
type is entered by `player.moveto <form id of a reference inside the room>` instead: moveto crosses cells, and the form
id is a hex number the console always reads. The reference is the room's own door back out (`door:<space>-in` in the
place's form ids), else the first reference the place's form ids hold for the room. Its full id is the places plugin's
load index (loadorder.json, written by each update) over the local id.

    python3 -m tools.ingame.room_entry <place> [<space>]    every room the console cannot type, each with its entry line
                                                             (one room: its entry line, `coc` or `player.moveto`)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tools.places import formids  # noqa: E402

PLACES = REPO / "newworld" / "places"
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
PLUGIN = "ArgoniaNWPlaces.esp"
TYPEABLE = re.compile(r"^[A-Za-z0-9_]+$")


def typeable(edid: str) -> bool:
    """True when the console's `coc` reads the id whole."""
    return bool(TYPEABLE.match(edid))


def edid_of(space: str) -> str:
    return f"ANP_{space}"


def space_of(edid: str) -> str:
    """The space id of a room's editor id (`ANP_<space id>`), or the id itself for a cell not ours."""
    return edid[4:] if edid.startswith("ANP_") else edid


def spaces(place: str, places: Path = PLACES) -> list[str]:
    d = places / place / "spaces"
    return sorted(p.name for p in d.iterdir() if p.is_dir() and p.name != "exterior") if d.is_dir() else []


def untypeable(place: str, places: Path = PLACES) -> list[str]:
    """The place's rooms whose editor id the console cannot type: each one's stand is made by reference."""
    return [s for s in spaces(place, places) if not typeable(edid_of(s))]


def plugin_index(loadorder: Path | None = None) -> int:
    p = loadorder or STATE / "loadorder.json"
    if not p.exists():
        raise ValueError(f"no {p}: the update writes the load order the play machine numbers forms by")
    row = json.loads(p.read_text()).get(PLUGIN)
    if not row or row[1]:
        raise ValueError(f"{PLUGIN} is not a full plugin of the load order in {p}")
    return int(row[0])


def ref_of(place: str, space: str, places: Path = PLACES) -> int:
    """The local form id of a reference inside the room: its door back out, else its first reference."""
    ids = formids.read(places / place)
    if f"door:{space}-in" in ids:
        return ids[f"door:{space}-in"]
    pre = f"ref:{space}/"
    for k in sorted(ids):
        if k.startswith(pre):
            return ids[k]
    raise ValueError(f"{place}/{space}: the form ids hold no reference inside the room to move to")


def entry(place: str, space: str, places: Path = PLACES, loadorder: Path | None = None) -> str:
    """The console line that takes the player into the room."""
    if typeable(edid_of(space)):
        return f"coc {edid_of(space)}"
    return f"player.moveto {(plugin_index(loadorder) << 24 | ref_of(place, space, places)):08X}"


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    place = argv[0]
    try:
        if len(argv) > 1:
            print(entry(place, argv[1]))
        else:
            for s in untypeable(place):
                print(f"{place}/{s}: `coc {edid_of(s)}` cannot be typed; enter by `{entry(place, s)}`")
    except ValueError as e:
        print(f"room_entry: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
