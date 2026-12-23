# The placing package's contract

What `assets.py` and `assemblies.py` write and what every other module of `tools/places/placing/` reads. A change
to this page is a change to both sides, made in one commit. The design is in the placing tool's state file; this
page is only the formats, the paths, the keys and the calls.

## Frames and units, everywhere in the package

- Lengths in metres (game units / 70), angles in degrees, counter-clockwise seen from above.
- A model's frame is its own: its origin where its mesh has it, +Z up, as the model file gives it at scale 1.
  Nothing is re-centred. A base's scale is applied by the reader of the record, never baked into it.
- A side is `+x`, `-x`, `+y`, `-y`, `+z`, `-z` of that frame. A polygon is a list of `[x, y]` rings, the first the
  outline, the rest holes, counter-clockwise outline.
- Every measured property carries `conf` (0 to 1) and `from` (`mesh`, `collision`, `marker`, `record`, `makers`
  with the count seen, `override`). A property that could not be measured is absent, never guessed.
- The package runs in the kit's interpreter (it imports our `tools.places` modules and has Embree and shapely).
  Nothing is installed there and nothing is written in the kit's repo.

## The asset library

Path: `~/.argonia/cache/placing/assets/v<ASSETS_VERSION>/`

- `models/<key>.json` and `models/<key>.npz`: one per model. `<key>` is the converted model's content key, the
  one `tools/places/shape.py` keys its cache by, so a changed model file is a new record and an unchanged one is
  never read again.
- `bases.jsonl`: one row per held base. Rebuilt for a base when its record hash or its model's key changes.
- `excluded.jsonl`: one row per base not offered: `{base, edid, model, reason}`. `reason` is one of `no model`,
  `model unreadable: <why>`, `editor marker only`, `effect`, `not a thing a room holds: <kind>`,
  `override: <why>`. No base is left out without a row.
- `summary.json`: `{models, bases, excluded: {reason: count}, unread: [...], seconds, version}`.
- Hand corrections: a file `overrides` (JSON) beside this page, written with the first correction and committed,
  keyed by model path or base id; a field given there replaces the measured one and is marked `from: override`.

### `models/<key>.npz`

| Array | Shape | What |
| --- | --- | --- |
| `render` | (n, 3, 3) float32 | The drawn triangles |
| `collision` | (m, 3, 3) float32 | The solid triangles the game gives it (`tools/places/seat._collision_tris`); absent when it has none |

### `models/<key>.json`

```json
{
 "key": "…", "model": "clutter/common/chair01.nif", "version": 1,
 "lo": [x, y, z], "hi": [x, y, z],
 "collision": "own" | "none" | "unreadable",
 "feet": [{"at": [x, y, z], "patch": [[x, y], …], "area": m2}],
 "bed": {"z": lowest, "outline": polygon, "kind": "feet" | "slab" | "rim"},
 "tops": [{"id": "t0", "z": height, "outline": polygon, "area": m2, "head": clear metres above,
           "lip": metres of rim round it, "kind": "top" | "board" | "seat" | "floor of a vessel"}],
 "sides": {"front": {"side": "-y", "conf": 0.9, "from": "marker"}, "back": {…}},
 "wall": {"side": "+y", "plane": y, "patches": [polygon in that plane], "conf": …, "from": …} ,
 "hang": [{"at": [x, y, z], "kind": "top" | "ring" | "chain"}],
 "rests": [{"name": "upright", "turn": [rx, ry, rz], "bed_z": …},
           {"name": "on its side", …}, {"name": "leaning", "foot": …, "head": …}],
 "markers": [{"at": [x, y, z], "heading": deg, "kind": int, "entry": int,
              "use": "sit" | "sleep" | "work" | "lean" | "other"}],
 "moves": [{"kind": "lid" | "door" | "drawer", "sweep": polygon, "z": [lo, hi], "side": "-y"}],
 "void": [{"lo": [x, y, z], "hi": [x, y, z], "what": "under the top"}]
}
```

- `feet`: where the mesh comes down, each a contact patch; a thing stands when its feet stand (a chair's four
  feet, never the air between them). `bed.kind` `slab` is one flat underside.
- `tops`: every upward surface a thing can rest on, lowest to highest, a cupboard's boards each one with its
  `head`. `outline` is the usable surface, holes and all, never a box.
- `wall`: the side made to meet a wall and the patches of it that touch; absent for a free-standing piece.
- `rests`: the stable ways it can lie. `upright` is always first. Others only where measured or seen used so by
  makers (`from: makers`).
- `markers`: the mesh's own `BSFurnitureMarkerNode` rows (`tools/places/use_space.markers`), with the use read
  from the kind.
- `void`: space inside its box that is meant to be entered by another thing (a chair under a table).

### A `bases.jsonl` row

```json
{"base": "Skyrim.esm:0002C6F1", "edid": "…", "plugin": "…", "record": "<hash>", "model": "…", "key": "…",
 "kind": "furniture" | "container" | "static" | "misc" | "light" | "activator" | "door" | "flora" | …,
 "scale": 1.0, "use": [...], "wall_made": true|false, "hangs": true|false,
 "seen": count of makers' uses, "held": true}
```

`kind`, `wall_made` and `hangs` come from the record and from `tools/places/settle.on_wall` / `hangs`, never from
where one copy stands. `held` is whether the build carries the base (a base we do not hold is never written by
the tool).

### Calls (`tools.places.placing.assets`)

```python
ASSETS_VERSION: int
def asset(base: str) -> Asset | None          # the base's row with its model's record; None when excluded
def model(key_or_path: str) -> ModelRecord    # one model's record, read once a run
def why_excluded(base: str) -> str | None
def build(bases: list[str] | None = None, workers: int = 2) -> dict   # only what is missing or stale; the summary
def posed(a: Asset, at: [x, y, z], turn: [rx, ry, rz] | float, scale: float = 1.0) -> Posed
```

`Asset` and `ModelRecord` are frozen dataclasses with the fields above; `Posed` gives `render()`, `collision()`,
`feet()`, `tops()`, `markers()` in the world, computed from the record and never from the box.

Command: `python -m tools.places placing assets build [--bases …] [--limit N]`, under `~/.argonia/bin/heavy`,
resumable: a model's files are written whole or not at all, and a second run reads none that stand.

## The assembly library

Path: `~/.argonia/cache/placing/assemblies/v<ASSEMBLIES_VERSION>/<source cell hash>.jsonl`, one file per source
interior, rebuilt only when that cell's bundle or `ASSETS_VERSION` changes; `index.json` beside them maps anchor
base to assembly ids.

### A row

```json
{"id": "<12 hex of sha1(cell + anchor ref id)>", "cell": "src.…/CellEdid", "kind": "dining" | "bed" | "desk" | …,
 "anchor": {"ref": "<source ref id>", "base": "…", "scale": 1.0, "world": [x, y, z, rx, ry, rz]},
 "members": [
   {"ref": "…", "base": "…", "scale": 1.0, "parent": "<ref id of what it is placed by>",
    "local": [x, y, z, rx, ry, rz],
    "relation": "on" | "at" | "hung" | "wall" | "in" | "leans",
    "on": {"top": "t0", "at": [u, v]},
    "at": {"side": "-y", "along": m, "off": m, "faces": "+y"},
    "role": "seat" | "setting" | "stock" | "light" | "soft" | "other", "optional": false}
 ],
 "users": [{"member": "<ref>", "marker": 0, "entry": "left"}],
 "needs": {"floor": polygon in the anchor's frame, "clear": polygon, "height": m},
 "roundtrip": {"pos_m": worst, "turn_deg": worst, "ok": true}}
```

- `local` is the member's full transform in its parent's frame (the anchor's, or another member's for a cup on a
  plate on a table), with the scale it stood at. `relation` and its detail are derived from `local` and the two
  asset records; `local` is the truth and the rest is how to adapt it.
- A member with no parent found is a member of the anchor by `at`, and is marked `conf` low; a hung or
  wall-made member is never read as standing on the floor.
- `roundtrip`: the arrangement rebuilt from the row alone in its source cell, compared with the source refs. An
  assembly is offered to a layout only when `ok` (every member within 0.01 m and 0.5 degrees), and again after the
  whole is turned 37 degrees and moved.
- Ids never depend on the order of reading.

### Calls (`tools.places.placing.assemblies`)

```python
ASSEMBLIES_VERSION: int
def assembly(aid: str) -> Assembly
def like(base: str, kind: str | None = None) -> list[Assembly]   # makers' arrangements round that base, most seen first
def build(cells: list[str] | None = None, workers: int = 2) -> dict
def roundtrip(a: Assembly) -> dict        # {pos_m, turn_deg, ok, worst_member}
def instance(a: Assembly, at, turn, swap: dict[str, str] | None = None) -> list[Posed]
```

`instance` with `swap` (a member's base for another the layout allows) recomputes that member's `local` from its
`relation` against the new asset's record; without `swap` it is exact reuse.

## What the other modules rely on

`survey`, `domains`, `proposal`, `solver` and `validate` read assets and assemblies only through the calls above.
They never open a model file, never measure a front or a top themselves, and never use a box where the record has
a polygon.
