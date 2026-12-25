"""Goods that fall in a kit's rooms: where they lie on what is drawn and not solid, and a baked room's solids taken again.

`python -m tools.places.kit_baked spots <place> <points.json>` lets every loose thing of the place's rooms down (`placing borne`) and
writes, for each made model a falling one is drawn to lie on, the spots in that model's own metres. The kit's
`kits/core/lite/goods_solids.py <meshes> <out> --at <points.json>` gives those models solid boards there, the drawn faces untouched.

The placing run reads what is solid in a room from the kit checkout (`work/<City>/atlas/rooms/<Room>/atlas/city.json`,
`hulls`), never from the game's models. A model whose solids were made again on the game's side leaves the old ones there, and
goods find no shelf where the game now has one. `kit_intake swap` calls this for each model it is about to set in. A room our own
intake wrote (no `surfaces`) is `kit_intake`'s to make again whole; here only the solids move, the drawn faces are as they were.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

OFF = 0.75      # m: how far a piece's solids may reach past its old ones, a board on a ledge outside among them; more, and the two are not one piece in one frame


def reach(hulls: list) -> np.ndarray:
    """The lowest and highest corner of boxes given as middle, size and axes."""
    h = np.asarray(hulls, float)
    half = (np.abs(h[:, 6:].reshape(-1, 3, 3)) * h[:, None, 3:6]).sum(2) / 2
    return np.array([(h[:, :3] - half).min(0), (h[:, :3] + half).max(0)])


def solids(models: Path, rooms: Path) -> tuple[list[str], list[str]]:
    """(the rooms given their models' solids again, the pieces left because the model does not stand where the piece does).
    `models` holds the made models, `rooms` the kit's baked rooms."""
    from tools.navmesh.nif import collision
    from tools.places.kit_intake import solid_boxes
    made = {re.sub(r"^ARG[A-Z][a-z]{2}", "", f.stem): f for f in models.rglob("*.nif") if f.parent.name != "solids" and "_lod_" not in f.name}
    got, changed, left = {}, [], set()
    for f in sorted(rooms.glob("*/atlas/city.json")):
        city, new = json.loads(f.read_text()), 0
        for key, piece in city["pieces"].items() if city.get("surfaces") is not None else ():
            if key not in made or not piece["hulls"]:
                continue
            if key not in got:
                c = collision(made[key].read_bytes(), whole=True)
                got[key] = solid_boxes(c.tris, c.parts)
            if not got[key] or np.abs(reach(got[key]) - reach(piece["hulls"])).max() > OFF:
                left.add(key)
            elif piece["hulls"] != got[key]:
                piece["hulls"], new = got[key], new + 1
        if new:
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(city))
            tmp.replace(f)
            changed.append(f.parents[1].name)
    return changed, sorted(left)


def bare(beside: Path, live: Path) -> int:
    """The collision-only copy of each model beside that has one in the live folder: in a street block's square the copy is what
    stands, so a piece made solid is solid there too. The count written beside."""
    from tools.kits.economy import nifs
    todo = [(f, f.parent / "solids" / f.name) for f in beside.rglob("*.nif") if f.parent.name != "solids"
            and (live / f.relative_to(beside)).parent.joinpath("solids", f.name).is_file()]
    if todo:
        nifs.write_solids(todo, 1)
    return len(todo)


def spots(place: str) -> tuple[dict[str, list], int]:
    """({model: [[x, y, z], ...] in its own metres}, the falling things that lie on nothing drawn within half a metre)."""
    from tools.places import kit_table, xform
    from tools.places.draft_bundle import catalogue
    from tools.places.kit_intake import KIT_FILE, UNITS
    from tools.places.look import outline
    from tools.places.placing import borne
    from tools.places.placing.geom import Rays
    cat, ours = catalogue(), kit_table.read(KIT_FILE)
    out, lost = defaultdict(list), 0
    for f in sorted((Path(__file__).resolve().parents[2] / "newworld/places" / place / "spaces").glob("*/refs.jsonl")):
        if f.parent.name == "exterior":
            continue
        rows = [r for r in map(json.loads, f.read_text().splitlines()) if r.get("pos") and r.get("base") and not r.get("removed")]
        falls = [r for r, _ in borne.unborne(rows)]
        if not falls:
            continue
        stands = []
        for r in rows:
            model = (cat.get(r["base"]) or {}).get("model")
            t = outline.model_tris(model) if r["base"] in ours and model else None
            if t is not None and len(t):
                M = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale") or 1.0), float)
                stands.append((ours[r["base"]]["model"], M, np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]))
        for r in falls:
            o, best = np.asarray(r["pos"], float), (35.0, None)
            for model, M, p in stands:
                t = p.reshape(-1, 3, 3)
                t = t[(t[:, :, :2].min(1) < o[:2] + 1).all(1) & (t[:, :, :2].max(1) > o[:2] - 1).all(1)] - o
                if len(t) and (d := float(Rays(t).cast(np.array([[0, 0, 6.0]]), np.array([0, 0, -1.0]))[0][0])) < best[0]:
                    best = d, (model, M)
            if best[1] is None:
                lost += 1
                continue
            model, M = best[1]
            at = np.linalg.solve(M[:3, :3], o + [0, 0, 6.0 - best[0]] - M[:3, 3]) / UNITS
            out[Path(model.replace("\\", "/")).stem].append(at.round(3).tolist())
    return dict(out), lost


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "spots":
        sys.exit(__doc__)
    found, off = spots(sys.argv[2])
    Path(sys.argv[3]).write_text(json.dumps(found))
    print(f"{sys.argv[2]}: {sum(map(len, found.values()))} spots on {len(found)} models; {off} things fall from what is no kit's or from nothing drawn")
