"""Every thing we set in a room rests on a real surface and cuts into nothing: the rule `rooms` of `draft check`.

The same test the city kit runs on every reserved thing before it accepts a room (its bearing fit and its clearance
against the room's triangles), measured as `interiors check` measures it, from the meshes' real triangles:

- a floater: a thing of ours with no surface under its foot that holds it (interiors.check_space `floaters`);
- a bleeder: a thing of ours cut into another piece, the room's own shell among them (a chest sunk into the bench the
  kit built into the hut), deeper than contact (interiors.bleeders);
- furniture a person cannot use: its use space taken, no way in, or its feet not held (use_space.faults).

Ours: the room's rows the hand placed, moved or swapped (interiors.hand_made), never the kit's own pieces (`kit`
rows: the owner's city kit placed them as built) and never a source room's own arrangement. The cure is the room's
`settle` (tools/places/settle.py), which seats each named thing from the same triangles.
"""
from __future__ import annotations

from pathlib import Path


def room_faults(place_id: str, space: str, places: Path | None = None) -> list[str]:
    from tools.places import interiors
    from tools.places.look.scene import Scene
    sc = Scene(place_id, None, space=space) if places is None else Scene(place_id, None, places=places, space=space)
    kit = {r["id"] for r in sc.refs.values() if r.get("kit")}
    mine = interiors.hand_made(sc) - kit
    if not mine:
        return []
    r = interiors.check_space(sc, mine)
    out = [f"{f['id']} floats in room {space} ({f.get('why') or f.get('fault')}): settle it "
           f"(python -m tools.places interiors {place_id} settle --space {space} --ids {f['id']})"
           for f in r["floaters"] if f["id"] in mine]
    out += [f"{b['id']} ({b.get('edid')}) cuts {b['depth']:.0f} units into {b['into']} ({b.get('into_edid')}) in room "
            f"{space}: settle it (python -m tools.places interiors {place_id} settle --space {space} --ids {b['id']})"
            for b in r["bleeders"]]
    from tools.places import use_space
    out += [f"{p['id']} ({p.get('edid')}) in room {space} cannot be used: {u}: place it again "
            f"(python -m tools.places interiors {place_id} settle --space {space} --ids {p['id']})"
            for p in sc.pieces if p["id"] in mine and p.get("kind") == "furniture"
            for u in use_space.faults(p, sc.pieces)]
    return out


def place_faults(place_id: str, places: Path, spaces: set[str] | None = None) -> list[str]:
    """Every room's findings, or only the rooms in `spaces` (the lane check's: the rooms a branch changed)."""
    sdir = places / place_id / "spaces"
    if not sdir.is_dir():
        return []
    out = []
    for d in sorted(sdir.iterdir()):
        if d.name == "exterior" or not (d / "refs.jsonl").exists() or (spaces is not None and d.name not in spaces):
            continue
        out += room_faults(place_id, d.name, places)
    return out
