"""The small files a cloud session needs in place of this machine's own folders (~/.argonia/state/cloud-movable-jobs.md).

    ~/.argonia/bin/heavy python -m tools.cloud_inputs walk gideon,giovesse     # a kit-built place's walking mesh
    ~/.argonia/bin/heavy python -m tools.cloud_inputs land gideon,giovesse     # the world's land round a place
    python -m tools.cloud_inputs map                                           # what build_db reads of the map's extraction
    ~/.argonia/bin/heavy python -m tools.cloud_inputs walk thorn=<a built plugin>  # from a lane's own build
    python -m tools.cloud_inputs goods                                         # the bases our stock lists and places stand on
    python -m tools.cloud_inputs ids                                           # the records our quests and people name

Each is written to tools/cloud_data/ from what stands on this machine, and holds our own data or bare facts: the walking
mesh and the land are ours, the map's extraction is made from the maps in newworld/sources/maps, and `ids` gives the type,
editor id, name (and, in `goods`, keywords) of the records our own files name already. No model, picture or text of a game or a mod is in any
(docs/decisions/0003). A place carried from a source has its source's walking mesh, so `walk` refuses it.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tools" / "cloud_data"
ROUND = 12           # cells of land round a place's own things: what the kit's ground tools read past its walls
MAP = ("symbols.json", "cell_region.json", "margin_cells.json", "roads.json", "borders.json", "water_classified.json",
       "water_classified.png", "raster/water.png", "terrain/build.json")
KEY = re.compile(r"\b[0-9A-F]{6}:[\w' .&()+-]+?\.es[mpl]\b")


def kit_built(place: str) -> bool:
    kits = {f.stem for f in (ROOT / "newworld/sources/own/kit_statics").glob("*.json")}
    own = {b["key"] for k in kits for b in _statics(k)}
    refs = ROOT / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    return any(json.loads(ln).get("base") in own for ln in refs.open() if ln.strip())


def _statics(kit: str) -> list[dict]:
    d = json.loads((ROOT / f"newworld/sources/own/kit_statics/{kit}.json").read_text())
    rows = d.get("statics", d) if isinstance(d, dict) else d
    return [r if isinstance(r, dict) else {} for r in rows] if isinstance(rows, list) else [{"key": k} | v for k, v in rows.items() if isinstance(v, dict)]


def walk(place: str, plugin: str = "") -> Path:
    """The walking triangles `economy.blocks.ways` reads of the built plugin, game units: V (n, 3) float32, T (m, 3), and
    where each walking mesh's triangles end (`ends`), and when that plugin was built (`built`)."""
    from tools.kits.economy import blocks as K
    made = datetime.fromtimestamp((Path(plugin) if plugin else K.built()).stat().st_mtime, UTC).isoformat()[:16]
    if not kit_built(place):
        raise SystemExit(f"{place} is carried from a source: its walking mesh is its maker's, and is not written")
    V, T, ends, n = [], [], [], 0
    for tri in K.ways([place], Path(plugin) if plugin else None):
        v, at = np.unique((tri.reshape(-1, 3) * K.UNITS).astype("f4"), axis=0, return_inverse=True)
        V.append(v)
        T.append(at.reshape(-1, 3) + n)
        n += len(v)
        ends.append(sum(map(len, T)))
    out = DATA / "walk" / f"{place}.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, V=np.concatenate(V), T=np.concatenate(T).astype("u4"), ends=np.array(ends, "u4"), built=np.array(made))
    return out


def land(place: str) -> Path:
    """The limited heights (`Land.heights` over the step, int16) of the cells round a place, with their south-west cell."""
    from tools.navmesh import world
    from tools.places.build import WORLD_DIR
    from tools.newworld.world import units as nwu
    L = world.Land.load(WORLD_DIR)
    at = np.array([json.loads(ln)["pos"][:2] for ln in (ROOT / "newworld/places" / place / "spaces/exterior/refs.jsonl").open() if ln.strip()])
    x0, y0 = np.floor(at.min(0) / 4096).astype(int) - ROUND
    x1, y1 = np.floor(at.max(0) / 4096).astype(int) + ROUND
    g, H = L.grid, L.heights()
    top, left = (g.cy_top - y1) * 32, (x0 - g.cx0) * 32
    h = H[top:top + (y1 - y0 + 1) * 32 + 1, left:left + (x1 - x0 + 1) * 32 + 1] / nwu.VHGT_STEP_UNITS
    if not np.array_equal(h, np.round(h)) or abs(h).max() > 32767:
        raise SystemExit("the land's heights are not whole steps")
    out = DATA / "land" / f"{place}.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, steps=h.astype("i2"), cell=np.array([x0, y0, x1, y1]), water=float(g.water), step=float(nwu.VHGT_STEP_UNITS))
    return out


def the_map() -> Path:
    for n in MAP:
        f = DATA / "map" / n
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes((ROOT / "out/newworld" / n).read_bytes())
    return DATA / "map"


def ids() -> Path:
    from tools.questform import baseindex
    named: set[str] = set()
    for d in ("story", "newworld/story", "newworld/sources", "tools/questform"):
        for f in (ROOT / d).rglob("*"):
            if f.suffix in (".yaml", ".json", ".jsonl", ".py", ".md") and f.is_file():
                named |= set(KEY.findall(f.read_text(encoding="utf-8", errors="replace")))
    idx = baseindex.new_world()
    if isinstance(idx, baseindex.Kept):
        raise SystemExit("this machine has no game: the table would be written from itself. Run it on the build machine")
    out = DATA / "ids.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps({"key": k, **idx[k]}, ensure_ascii=False) + "\n" for k in sorted(named) if k in idx), encoding="utf-8")
    return out


def goods() -> Path:
    """What the stock rules read of the asset catalogue: type, keywords and the like of each base a stock list, or a place's
    refs that hold goods, names. Asked of the rules' own reader, so the table holds what they read and no more."""
    from tools.places.draft import io
    from tools.places.stock import rules
    if not io.CATALOGUE.exists():
        raise SystemExit(f"this machine has no {io.CATALOGUE}: the table would be written almost empty. Run it on the build machine")
    want: set[str] = set()
    for f in sorted((ROOT / "newworld/sources/stock/places").glob("*.json")):
        if (ROOT / "newworld/places" / f.stem).is_dir():
            P = rules.Place(f.stem)
            want |= {i["item"] for _, i in P.held} | {r["base"] for r in P.refs.values() if r.get("base")}
    out = DATA / "goods.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    keep = ("key", "edid", "name", "type", "keywords", "teaches", "source")
    out.write_text("".join(json.dumps({k: b[k] for k in keep if b.get(k) not in (None, [], "")}, ensure_ascii=False) + "\n"
                           for _, b in sorted(io.catalogue_bases(want).items())), encoding="utf-8")
    return out


def main(argv: list[str]) -> int:
    each = {"walk": walk, "land": land}
    if argv[:1] and argv[0] in ("map", "ids", "goods") and len(argv) == 1:
        made = [{"map": the_map, "ids": ids, "goods": goods}[argv[0]]()]
    elif argv[:1] and argv[0] in each and len(argv) == 2:
        made = [each[argv[0]](*p.split("=", 1)) for p in argv[1].split(",") if p]
    else:
        print(__doc__)
        return 2
    for f in made:
        print(f.relative_to(ROOT), f"{sum(x.stat().st_size for x in f.rglob('*') if x.is_file()) if f.is_dir() else f.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
