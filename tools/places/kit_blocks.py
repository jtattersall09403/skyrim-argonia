"""A kit-built place's street blocks in its game files: every fixed kit piece in a square of ground drawn as one model,
as Skyrim ships its own streets (docs/design/skyrim-asset-methods.md, 2.8), each piece left as its collision alone.

The place's `kit_blocks.json` lists its blocks as tools/kits/economy made them: {"namespace", "blocks": [{"name", "pos",
"model", "bounds", "far", "members": {row id: pose key}}]}. The place's own rows never change. `apply` runs in the build
after the walking mesh and before the bases are made: a block whose members all stand as they stood when it was made
becomes one static of ours, and each member's base its collision-only copy. A block with a member moved, added to its
square by the kit or taken away, or whose model is newer than the block's, is left out and its pieces are drawn as they are: right, only dearer, until the blocks
are made again."""
from __future__ import annotations

import json
from pathlib import Path

from tools.places.kit_intake import DERIVED, load, pose_key

FILE = "kit_blocks.json"
SQUARE = 40.0        # metres of ground a side: Gideon's 13,526 draws come to about 860 (20 m: 1,993; 30 m: 1,167)


def solid_model(model: str) -> str:
    """Where a piece's collision-only copy stands: beside the kit's models, in `solids`."""
    head, _, name = model.rpartition("/")
    return f"{head}/solids/{name}"


def member(row: dict) -> bool:
    """A fixed piece of the kit's own that a block may draw: never a door, a piece with a state, or one of ours."""
    k = row.get("kit") or {}
    return bool(k) and not k.get("sign") and row.get("kind") == "static" and not row.get("removed") and not row.get("disabled") \
        and not (row.get("door") or row.get("enable_parent") or row.get("name"))


def drawing(row: dict) -> bool:
    """A street block of `apply`'s: a picture with no collision. What stands there is its members, each with its own
    collision, so no check of what a body meets reads the block (its box is 40 m of open street)."""
    return ".block." in str(row.get("id") or "") and row.get("rot") == [0, 0, 0] and not row.get("kit")


def on_disk(model: str) -> bool:
    """A model path as a base names it (`Argonia/Gideon/...` under a kit's derived folder)."""
    ns = model.removeprefix("meshes/").split("/")[1].lower()
    return (DERIVED / f"argonia-{ns}" / "meshes" / model.removeprefix("meshes/")).is_file()


def made(model: str) -> float:
    ns = model.removeprefix("meshes/").split("/")[1].lower()
    f = DERIVED / f"argonia-{ns}" / "meshes" / model.removeprefix("meshes/")
    return f.stat().st_mtime if f.is_file() else 0.


def apply(refs: list[dict], place_dir: Path, ids, by_cell: dict, cell_of) -> tuple[list[dict], list[str]]:
    """The blocks put into a plan's refs (changed in place). Returns (the statics to add to the plan's own bases, notes)."""
    f = place_dir / FILE
    if not f.exists():
        return [], []
    table, own, notes, out = load(), [], [], []
    pid = place_dir.name
    by_id = {r["id"]: r for r in refs if r.get("id") and r.get("space") == "exterior"}
    solids: dict[str, str] = {}
    for b in json.loads(f.read_text())["blocks"]:
        rows = [by_id.get(i) for i in b["members"]]
        why = next((f"{i} is gone" if r is None else f"{i} has moved or changed" for (i, key), r in zip(b["members"].items(), rows)
                    if r is None or not member(r) or pose_key(r) != key), None)
        models = {table[r["base"]]["model"] for r in rows if r} if why is None else set()
        lost = [m for m in [b["model"], *map(solid_model, sorted(models))] if not on_disk(m)] if why is None else []
        if why is None and not lost:     # a model taken in again under its old name: the block still draws the old one
            newer = [m for m in sorted(models) if made(m) > made(b["model"]) + 1]
            why = f"{newer[0]} was made again after it" if newer else None
        if why or lost:
            notes.append(f"kit block {b['name']} is not used, its pieces are drawn one by one: {why or f'no file {lost[0]}'}")
            continue
        for r in rows:
            k = r["base"]
            if k not in solids:
                solids[k] = ids(f"stat:solid:{k}")
                t = table[k]
                own.append({"kind": "modelstatic", "fk": solids[k], "edid": f"{t['edid']}_Solid_{pid.replace('-', '')}",
                            "model": solid_model(t["model"]), "bounds": t["bounds"]})
            r["base"] = solids[k]
        key = f"{pid}:{b['name']}"
        base = ids(f"stat:block:{key}")
        own.append({"kind": "modelstatic", "fk": base, "edid": f"ArgoniaBlock_{pid.replace('-', '')}_{b['name'].replace('-', 'm')}",
                    "model": b["model"], "bounds": b["bounds"]})
        cell = tuple(cell_of(*b["pos"][:2]))
        out.append({"id": f"{pid}.block.{b['name']}", "edid": None, "base": base, "kind": "static", "pos": b["pos"],
                    "rot": [0, 0, 0], "scale": 1.0, "layer": "place", "fk": ids(f"ref:block:{key}"), "space": "exterior",
                    "cell": list(cell if cell in by_cell else rows[0]["cell"]), "persistent": False, "disabled": False,
                    "visible_when_distant": False, "dont_havok_settle": False,
                    # its windows take their night from the reference that draws them, now the block's
                    **next(({"emittance": r["emittance"]} for r in rows if r.get("emittance")), {})})
    refs += out
    return own, notes
