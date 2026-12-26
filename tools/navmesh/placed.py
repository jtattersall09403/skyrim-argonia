"""Placed-object collision for the navmesh job: references as the triangles of their meshes' own collision, in
world units.

Each reference's base is looked up in its own plugin (esm.py: MODL and OBND) unless the reference names its mesh. The
mesh is found as the game finds it (meshes.py: the laid mod stack's loose files, then BSAs) and its Havok collision
read (nif.py: compressed mesh, packed strips, convex hulls, boxes, capsules; the solid layers only). The triangles
are scaled, turned by the reference's rotation and moved to its position. A mesh with no solid collision (a fern, a
reed, a mist effect) adds nothing, as in game: that, never the producer or the kind of thing, is the rule for what
can cut the navmesh.

The new world's scatter (nw-02 step 8: trees, plants, rocks, cliffs, logs, road dressing, mist; every producer's
shards under `<plugin>/refs/<producer>/cy<+NNN>.jsonl`) only stands in the way: each reference is reduced to the
voxel columns its solid blocks (solid.py), a cell row at a time and cached by row, and ArgoniaNav lays no mesh there. What Skyrim's own navmesh does round
such things is measured by vanilla.py (docs/research/world/nw-02-walk5-navmesh.md): it is cut round whatever rises above
stepping height, whatever its width, and left whole over what stays below.

A built place's references (the old intermediate, out/build/argonia.json: `place:` layers and the route
infrastructure's persistent references) are one array, and carry an actor where a face is level enough. There a
reference with a `box` (a collision marker's primitive, half extents round its origin) is that box, and a base whose
mesh is not on the VM falls back to its OBND box, counted.

    write_rows(refs_dir, data, out, box, heights, frame) -> tally   the new world's refs shards as blocked columns, a file a cell row
    blocked_columns(tris, heights, frame) -> (runs, faces)          the voxel columns one thing blocks (solid.py)
    collidable_count(refs_dir, data) -> int                         the shards' references that can cut the navmesh
    footprint(tris, ground) -> Footprint | None                     what of a collision stands in an actor's way
    from_shards(refs_dir, data) -> ((n, 3, 3), tally)               the shards as one array (a small world)
    triangles(data) -> ((n, 3, 3) float64 world units, tally)       the old intermediate's references
"""
from __future__ import annotations

import functools
import json
import re
import struct
from pathlib import Path

import numpy as np

from tools.navmesh import esm, nif, params

ROOT = Path(__file__).resolve().parents[2]
INTERMEDIATE = ROOT / "out" / "build" / "argonia.json"
CELL = 4096.0
REACH_ROWS = 3  # a shard this many cell rows outside the box can still reach into it (the largest scaled mesh, a mountain cliff at 1.15, reaches 8,073 units: under three cells)
SOLID = {b"STAT", b"ACTI", b"DOOR", b"CONT", b"FURN", b"MSTT", b"TREE", b"FLOR"}  # items (MISC, BOOK) move: left out
MESHLESS = {b"SOUN"}  # bases with no mesh at all (a sound marker): found, they collide with nothing
NO_MESH = "<no mesh>"  # the model of a base found as a MESHLESS record


def bases(data: Path, keys: set[str]) -> dict[str, tuple[str, tuple[int, ...] | None]]:
    """FormKey -> (MODL, OBND or None) for the keys found in their own plugin as a solid type, the plugin read where the
    game loads it (meshes.plugin_file: Data, else the laid stack's mod)."""
    out: dict[str, tuple[str, tuple[int, ...] | None]] = {}
    by_plugin: dict[str, set[int]] = {}
    for k in keys:
        local, plugin = k.split(":", 1)
        by_plugin.setdefault(plugin, set()).add(int(local, 16))
    from tools.navmesh.meshes import plugin_file
    for plugin, ids in sorted(by_plugin.items()):
        path = plugin_file(plugin, data)
        if path is None:
            continue
        own = len(esm.masters(path)) << 24
        want = {own | i for i in ids}
        for r in esm.records(path, SOLID, groups=SOLID):
            if r.fid in want:
                modl, ob = "", None
                for sig, p in esm.subrecords(r.data):
                    if sig == b"MODL":
                        modl = p.rstrip(b"\0").decode("cp1252")
                    elif sig == b"OBND" and len(p) == 12:
                        b = struct.unpack("<6h", p)
                        if b[3] > b[0] and b[4] > b[1] and b[5] > b[2]:
                            ob = b
                out[f"{r.fid & 0xFFFFFF:06X}:{plugin}"] = (modl, ob)
    return out


from tools.navmesh.pose import BAND, Footprint, blocked_columns, footprint, rotation, world_tris  # noqa: F401,E402  (pose.py owns them)

def _refs(intermediate: Path, recs: list[dict] | None = None) -> list[dict]:
    """The built places' exterior references plus the route infrastructure's persistent ones (the WRLD override's
    `persistentRefs`: gates, landings, bridges; routes/infra.py), each with the same keys."""
    if recs is None:
        recs = json.loads(intermediate.read_text(encoding="utf-8"))["records"]
    out = [x for r in recs if r.get("layer", "").startswith("place:") and r["type"] == "CELL" and r.get("worldspace")
           for x in r.get("refs", []) if not x.get("actor") and not x.get("disabled")]
    out += [x for r in recs if r["type"] == "WRLD" for x in r.get("persistentRefs", [])
            if not x.get("actor") and not x.get("disabled") and x.get("base") and x.get("pos")]
    return out


def own_models(recs: list[dict]) -> dict[str, str]:
    """FormKey -> MODL of the base records the intermediate itself defines (the infrastructure's gate ACTI, signs,
    new STATs), which no plugin on the VM holds yet."""
    return {r["formKey"]: r["model"] for r in recs if r.get("model") and r.get("formKey") and r["type"] in ("STAT", "ACTI")}


def shard_files(refs_dir: Path) -> list[Path]:
    """Every producer's shards of the new world's placed references (tools/newworld/world/cells.py: the refs hook,
    `<refs_dir>/<producer>/cy<+NNN>.jsonl`), and any laid flat in `<refs_dir>` itself, in a fixed order."""
    return sorted(set(refs_dir.glob("*/cy*.jsonl")) | set(refs_dir.glob("*.jsonl")), key=lambda q: (q.name, q.parent.name))


def shard_row(path: Path) -> int | None:
    """The cell row a shard holds (`cy-150.jsonl` -> -150), or None for a file not named by row."""
    m = re.fullmatch(r"cy([+-]\d+)\.jsonl", path.name)
    return int(m.group(1)) if m else None


class Cleared:
    """World references a place switches off (its clear rows), known by where they stand: the shards carry no form
    id, and no two placed things stand within a metre. `pos in cleared` is true for a reference standing within
    `tol` units of one of them; `found` holds the ones met."""

    def __init__(self, positions, tol: float = 1.0):
        self.tol, self.found = float(tol), set()
        self.at: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
        for q in positions:
            q = (float(q[0]), float(q[1]), float(q[2]))
            self.at.setdefault((int(q[0] // 64), int(q[1] // 64)), []).append(q)

    def __len__(self) -> int:
        return sum(len(v) for v in self.at.values())

    def __contains__(self, pos) -> bool:
        x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
        for i in {int((x - self.tol) // 64), int((x + self.tol) // 64)}:
            for j in {int((y - self.tol) // 64), int((y + self.tol) // 64)}:
                for q in self.at.get((i, j), ()):
                    if (q[0] - x) ** 2 + (q[1] - y) ** 2 + (q[2] - z) ** 2 <= self.tol ** 2:
                        self.found.add(q)
                        return True
        return False


# what the world writer places from folders of its own, never from the refs shards (NewWorld.cs: Dressing, Critters,
# the ecology harvest): none of it is read by the navmesh, so a place's clear row on one of them is never in a shard
UNSHARDED = ("dressing", "ecology/harvest", "ecology/critters", "ecology/landing")


def unsharded(plugin_dir: Path, positions) -> set:
    """The positions of `positions` (a place's clear rows) where the world writer places a reference of one of its own
    folders (UNSHARDED) and not from the refs shards: the cleared ones the shards cannot hold. Only the cell rows the
    positions stand in are read."""
    want = Cleared(positions)
    rows = {int(float(q[1]) // CELL) for q in positions}
    for sub in UNSHARDED:
        for r in sorted(rows):
            f = plugin_dir / sub / f"cy{r:+04d}.jsonl"
            if not f.exists():
                continue
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    x = json.loads(ln)
                    pos = x.get("pos") or [x.get("x"), x.get("y"), x.get("z")]
                    if None not in pos:
                        pos in want   # noqa: B015 - marks the clear row met (Cleared.found)
    return want.found


@functools.cache
def shard_bases(d: Path) -> dict[str, str]:
    """A producer's own bases (its bases.json, as the signposts write it): each shard name's model, for references
    whose base is a record of ours the shards name, not a FormKey or a held editor id."""
    f = d / "bases.json"
    if not f.exists():
        return {}
    return {b["ref"]: b["named"]["model"] for b in json.loads(f.read_text(encoding="utf-8")).get("bases", [])
            if (b.get("named") or {}).get("model")}


def read_shard(path: Path, exclude: Cleared | None = None) -> list[dict]:
    """One shard's references, one JSON object a line, each given the keys collide() reads whatever its producer
    wrote: `base` (the FormKey `XXXXXX:Plugin`, from `key` when `base` names an editor id as `Plugin:EditorID`,
    else `edid`), `pos` and `rot` (from x, y, z and rx, ry, rz when not given), `scale`, optional `model` (its MODL).
    Disabled ones and those standing where `exclude` holds one are left out; the order is by position, so a shard
    rewritten in another order reads the same."""
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        x = json.loads(ln)
        if x.get("disabled") or x.get("floor"):   # a deck is walked on: floors() feeds it, it blocks nothing
            continue
        pos = x.get("pos") or [x.get("x"), x.get("y"), x.get("z")]
        if x.get("key"):
            base, edid = x["key"], None
        elif FORMKEY.fullmatch(str(x.get("base", ""))):
            base, edid = x["base"], None
        else:
            base, edid = None, x.get("base")
        if None in pos or not (base or edid):
            continue
        if exclude is not None and pos in exclude:
            continue
        model = x.get("model") or (edid and shard_bases(path.parent).get(edid))
        out.append({"base": base, "edid": edid, "pos": pos, "rot": x.get("rot") or [x.get("rx", 0.0), x.get("ry", 0.0), x.get("rz", 0.0)],
                    "scale": x.get("scale"), "model": model, "box": x.get("box")})
    out.sort(key=lambda r: (r["pos"], r["base"] or r["edid"]))
    return out


def shard_refs(refs_dir: Path) -> list[dict]:
    return [x for f in shard_files(refs_dir) for x in read_shard(f)]


FORMKEY = re.compile(r"[0-9A-Fa-f]{6}:.+")


def models_by_edid(data: Path, names: set[str]) -> dict[str, str]:
    """`Plugin:EditorID` -> MODL for bases a producer names by editor id (the mist's effects), read from the plugin;
    NO_MESH for a MESHLESS one (the shore's sound markers)."""
    from tools.navmesh.meshes import plugin_file
    out: dict[str, str] = {}
    by_plugin: dict[str, set[str]] = {}
    for k in names:
        plugin, edid = k.split(":", 1)
        by_plugin.setdefault(plugin, set()).add(edid)
    for plugin, edids in sorted(by_plugin.items()):
        path = plugin_file(plugin, data)
        if path is None:
            continue
        for r in esm.records(path, SOLID | MESHLESS, groups=SOLID | MESHLESS):
            sub = dict(esm.subrecords(r.data))
            e = sub.get(b"EDID", b"").rstrip(b"\0").decode("cp1252")
            if e not in edids:
                continue
            if r.sig in MESHLESS:
                out[f"{plugin}:{e}"] = NO_MESH
            elif b"MODL" in sub:
                out[f"{plugin}:{e}"] = sub[b"MODL"].rstrip(b"\0").decode("cp1252")
    return out


class Models:
    """Each reference's mesh and its solid collision, looked up once a base: the rule for what can cut the navmesh
    is the mesh's own collision (meshes.Resolver.collision), never the producer or the kind of thing."""

    def __init__(self, data: Path, resolver=None):
        from tools.navmesh import meshes
        self.data = data
        self.res = resolver or meshes.shared(data)
        self.modl: dict[str, str] = {}
        self.tris: dict[str, np.ndarray | None] = {}

    def learn(self, refs: list[dict]) -> None:
        for x in refs:
            if x.get("model") and (x["base"] or x["edid"]):
                self.modl.setdefault(x["base"] or x["edid"], x["model"])
        keys = {x["base"] for x in refs if x["base"] and x["base"] not in self.modl}
        if keys:
            got = bases(self.data, keys)
            self.modl.update({k: got[k][0] if k in got else "" for k in keys})
        names = {x["edid"] for x in refs if x["edid"] and x["edid"] not in self.modl}
        if names:
            got = models_by_edid(self.data, names)
            self.modl.update({k: got.get(k, "") for k in names})

    def collision(self, x: dict) -> np.ndarray | None:
        """The reference's base's solid collision triangles in mesh units (empty: the mesh has none), or None when
        its mesh is not found or not readable."""
        k = x["base"] or x["edid"]
        if k not in self.tris:
            m = self.modl.get(k, "")
            if m == NO_MESH:
                self.tris[k] = np.zeros((0, 3, 3))
                return self.tris[k]
            c = self.res.collision(m) if m else None
            self.tris[k] = None if c is None or c.tris is None else c.tris
        return self.tris[k]


ROW_CODE = (Path(__file__).with_name("solid.py"), Path(__file__).with_name("pose.py"), Path(__file__))  # the code that makes a row's blocked columns


def row_code_key(legacy: bool = False) -> str | None:
    """The code part of every row's key: `_part_job` (with `_row_job`) and `row_key` and every definition they reach (codekey.defs_code),
    so an edit to code that makes no row (reading shards, the floors) keeps every row. `legacy`: the older key over
    ROW_CODE's whole bytes at memo.LEGACY_REV, whose rows are proven the same; a row kept under it is taken and its
    key rewritten (the rekey path)."""
    import hashlib
    if not legacy:
        from tools.newworld import codekey
        from tools.newworld import edited
        return edited.kept_code("navmesh-rows", "defs1:" + codekey.defs_code(__name__, ("_part_job", "row_key")))
    from tools.navmesh.memo import legacy_bytes
    h = hashlib.sha256()
    for f in ROW_CODE:
        b = legacy_bytes(f.name)
        if b is None:
            return None
        h.update(f.name.encode() + b"\0" + hashlib.sha256(b).digest())
    return h.hexdigest()


_JOB: dict = {}  # what a row's worker reads (set before the pool forks)



def _row_job(s: int):
    """One cell row's references reduced to the columns they block: (row, runs, the row's record)."""
    from tools.navmesh import solid
    J = _JOB
    h, frame, (i_lo, i_hi, j_lo, j_hi) = J["h"], J["frame"], J["window"]
    x0u, ytop, step = frame
    got, probe = [], []
    rec = {"fed": 0, "triangles": 0, "band_triangles": 0, "producers": {}}
    for x in J["rows"][s]:
        w = world_tris(J["tris"][x["k"]] if x.get("box") is None else nif._box_tris(-np.array(x["box"], float), np.array(x["box"], float)), x)
        rr, band = blocked_columns(w, h, frame)
        rec["triangles"] += len(w)
        rec["band_triangles"] += band
        if len(rr):
            got.append(rr)
        if x["inside"]:
            rec["fed"] += 1
            rec["producers"][x["who"]] = rec["producers"].get(x["who"], 0) + 1
            if rec["fed"] % J["sample"] == 0:
                gz = float(h[min(max(int(round((ytop - x["pos"][1]) / step)), 0), h.shape[0] - 1), min(max(int(round((x["pos"][0] - x0u) / step)), 0), h.shape[1] - 1)])
                f = footprint(w, gz)
                if f is not None:
                    probe.append([float(f.stand[0]), float(f.stand[1]), f.radius, f.top])
    runs = np.zeros((0, 3), np.int32)
    if got:  # one raster over what the row's things reach of the box, so columns two things block are held once
        rr = np.concatenate(got)
        ja, jb = max(int(rr[:, 0].min()), j_lo), min(int(rr[:, 0].max()), j_hi - 1)
        if jb >= ja:
            mask = np.zeros((jb - ja + 1, i_hi - i_lo), bool)
            solid.paint(mask, i_lo, ja, rr)
            runs = solid.runs(mask, i_lo, ja)
    rec["columns"] = int((runs[:, 2] - runs[:, 1] + 1).sum()) if len(runs) else 0
    rec["probe"] = probe
    return s, runs, rec


def row_key(code: str, window, frame, h: np.ndarray, sample: int, s: int, xs: list[dict], digest: dict) -> str:
    """The digest one row of references (cell row `s`) is kept under: the code key, the rule's numbers, the box's frame,
    the height samples the row's things can reach (the relief's too, as `h` is base + relief) and each thing with its
    base's collision digest. Nothing outside the row's own content enters it."""
    import hashlib
    x0u, ytop, step = frame
    cs = params.CELL_SIZE
    hk = hashlib.blake2b(digest_size=16)
    hk.update(json.dumps([code, cs, params.AGENT_CLIMB, params.AGENT_HEIGHT, list(window), [x0u, ytop, step], list(h.shape), sample]).encode())
    far_s = max(x["reach"] for x in xs)
    ra = max(int((ytop - ((s + 1) * CELL + far_s)) // step) - 1, 0)
    rb = min(int((ytop - (s * CELL - far_s)) // step) + 3, h.shape[0])
    ca = max(int((window[0] * cs - x0u) // step) - 2, 0)
    cb = min(int((window[1] * cs - x0u) // step) + 3, h.shape[1])
    hk.update(np.ascontiguousarray(h[ra:rb, ca:cb]).tobytes())
    for x in xs:
        hk.update(json.dumps([x["k"], x["pos"], x["rot"], x["scale"], x["box"], x["inside"], x["who"]]).encode())
        hk.update(digest.get(x["k"], b""))
    return hk.hexdigest()


class _Packed(dict):
    """Each cell row's things as pickled runs, opened a row at a time: a million references held as dicts are over a
    gigabyte, and every forked worker that walked them copied its share."""

    def add(self, s: int, xs: list[dict]) -> None:
        import pickle
        self.setdefault(s, []).append(pickle.dumps(xs, protocol=5))

    def __getitem__(self, s: int) -> list[dict]:
        import pickle
        return [x for b in super().__getitem__(s) for x in pickle.loads(b)]


def _kept_runs(path: Path) -> np.ndarray:
    """A kept row's runs, read from its file as they are asked for (an empty one cannot be mapped)."""
    try:
        return np.load(path, mmap_mode="r")
    except ValueError:
        return np.load(path)


PART = 8   # cells: a row that is made again is made in stretches this long, each kept under its own things and ground


def _part_job(s: int):
    """`_row_job`'s answer, to the byte, for a row whose key moved, made from stretches of PART cells: a stretch whose
    own things, their collision and the ground they reach stand is taken from the row's kept stretches
    (`<cache>/parts/cy<+NNN>.npz`). A road's bed moves the ground of a few cells of a row 212 long. The probes are
    picked by a thing's place in the whole row, so they are measured here, never kept."""
    from tools.navmesh import solid
    J = _JOB
    if J.get("parts") is None:
        return _row_job(s)
    h, frame, (i_lo, i_hi, j_lo, j_hi) = J["h"], J["frame"], J["window"]
    x0u, ytop, step = frame
    file = J["parts"] / f"cy{s:+04d}.npz"
    try:
        with np.load(file) as z:
            meta = json.loads(str(z["meta"]))
            kept = {m["key"]: (z[f"b{k}"], m["band"]) for k, m in meta.items()}
    except (OSError, ValueError, KeyError):
        kept = {}
    rec = {"fed": 0, "triangles": 0, "band_triangles": 0, "producers": {}}
    parts: dict[int, list[dict]] = {}
    probe = []

    def tris(x):
        return world_tris(J["tris"][x["k"]] if x.get("box") is None else nif._box_tris(-np.array(x["box"], float), np.array(x["box"], float)), x)
    for x in J["rows"][s]:
        parts.setdefault(int(x["pos"][0] // (PART * CELL)), []).append(x)
        rec["triangles"] += len(J["tris"][x["k"]]) if x.get("box") is None else 12
        if x["inside"]:
            rec["fed"] += 1
            rec["producers"][x["who"]] = rec["producers"].get(x["who"], 0) + 1
            if rec["fed"] % J["sample"] == 0:
                gz = float(h[min(max(int(round((ytop - x["pos"][1]) / step)), 0), h.shape[0] - 1), min(max(int(round((x["pos"][0] - x0u) / step)), 0), h.shape[1] - 1)])
                f = footprint(tris(x), gz)
                if f is not None:
                    probe.append([float(f.stand[0]), float(f.stand[1]), f.radius, f.top])
    got, meta, arrays, made = [], {}, {}, 0
    cs = params.CELL_SIZE
    for b in sorted(parts):
        xs = parts[b]
        far = max(x["reach"] for x in xs)
        reach = (int((b * PART * CELL - far) // cs), int(((b + 1) * PART * CELL + far) // cs) + 1)   # what its things reach, in columns
        key = row_key(J["code"], reach, frame, h, J["sample"], s, xs, J["digest"])
        if key in kept:
            runs, band = kept[key]
        else:
            made += 1
            rr, band = [], 0
            for x in xs:
                a, n = blocked_columns(tris(x), h, frame)
                band += n
                if len(a):
                    rr.append(a)
            runs = np.concatenate(rr) if rr else np.zeros((0, 3), np.int32)
        rec["band_triangles"] += int(band)
        meta[b], arrays[f"b{b}"] = {"key": key, "band": int(band)}, runs
        if len(runs):
            got.append(runs)
    runs = np.zeros((0, 3), np.int32)
    if got:
        rr = np.concatenate(got)
        ja, jb = max(int(rr[:, 0].min()), j_lo), min(int(rr[:, 0].max()), j_hi - 1)
        if jb >= ja:
            mask = np.zeros((jb - ja + 1, i_hi - i_lo), bool)
            solid.paint(mask, i_lo, ja, rr)
            runs = solid.runs(mask, i_lo, ja)
    rec["columns"] = int((runs[:, 2] - runs[:, 1] + 1).sum()) if len(runs) else 0
    rec["probe"] = probe
    tmp = file.with_suffix(".tmp")
    with open(tmp, "wb") as fh:
        np.savez_compressed(fh, meta=np.array(json.dumps(meta)), **arrays)
    tmp.replace(file)
    return s, runs, rec, made, len(parts)


def write_rows(refs_dir: Path, data: Path, out: Path, box, heights: np.ndarray, frame, cache: Path | None = None, resolver=None,
               sample: int = 8, workers: int | None = None, exclude: Cleared | None = None, dry: bool = False) -> dict:
    """The new world's placed collision for the cells of `box`, reduced to the voxel columns it blocks (solid.py):
    `out/cy<+NNN>.runs.i32` for each cell row that holds any, rows of (j, first i, last i) over the row's cells and
    the border ArgoniaNav reads round them. `heights` is the ground raster (row 0 north), `frame` the world x and y
    of its first sample and the sample spacing.

    The work is done a row of references at a time and kept under `cache` (`cy<+NNN>.npy` with `.json`), each row
    (made again in stretches of its own, `_part_job`) under the digest of what it is made from: its references, their bases' collision, the ground they can reach,
    the box, the rule's numbers and the code that reduces them (ROW_CODE). A row whose digest stands is not built
    again. References standing where `exclude` holds one (a place's cleared world plants) are not read, and
    `tally.json` then says how many of them the shards held (`cleared`).

    `out/tally.json`: `refs` (in the box), `collidable` (those whose base's mesh has solid collision: counted by
    base), `fed` (those reduced to columns: counted by the rows as they do it), `no_collision`, `unresolved` (mesh
    not found or not readable: a fault), `triangles` (the collision instanced), `band_triangles` (the faces that
    reach the band of some column: what is cut to columns), `columns` (blocked), and per producer the counts.
    `out/probe.npy`: every `sample`-th fed reference of a row whose collision stands in an actor's way (footprint()
    over the ground under it): x, y of a point on its collision, footprint radius, the collision's top above the
    ground; the built navmesh is checked against these (checks.py: a hole where each stands)."""
    import hashlib
    import multiprocessing as mp
    import os
    import shutil
    from tools.navmesh import solid
    x0, y0, x1, y1 = box
    x0u, ytop, step = (float(v) for v in frame)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    cs = params.CELL_SIZE
    per, bcols = int(round(CELL / cs)), int(round(params.BORDER_SAMPLES * step / cs))
    window = (x0 * per - bcols, (x1 + 1) * per + bcols, y0 * per - bcols, (y1 + 1) * per + bcols)  # i, j: first, one past the last
    models = Models(data, resolver)
    tally = {"refs": 0, "collidable": 0, "fed": 0, "no_collision": 0, "unresolved": 0, "triangles": 0, "band_triangles": 0,
             "columns": 0, "producers": {}, "unresolved_models": []}
    per_base: dict[str, int] = {}
    reach: dict[str, float] = {}
    digest: dict[str, bytes] = {}
    rows = _Packed()
    far = 0.0
    for path in shard_files(refs_dir):
        row = shard_row(path)
        if row is not None and not y0 - REACH_ROWS <= row <= y1 + REACH_ROWS:
            continue
        refs = read_shard(path, exclude)
        models.learn(refs)
        name = path.parent.name if path.parent != refs_dir else ""
        who = tally["producers"].setdefault(name, {"refs": 0, "fed": 0})
        mine: dict[int, list[dict]] = {}
        for x in refs:
            inside = x0 <= x["pos"][0] // CELL <= x1 and y0 <= x["pos"][1] // CELL <= y1
            k = x["base"] or x["edid"]
            local = models.collision(x) if x.get("box") is None else nif._box_tris(-np.array(x["box"], float), np.array(x["box"], float))
            if inside:
                tally["refs"] += 1
                who["refs"] += 1
                per_base[k] = per_base.get(k, 0) + 1
            if local is None:
                if inside:
                    tally["unresolved"] += 1
                    if len(tally["unresolved_models"]) < 10 and k not in tally["unresolved_models"]:
                        tally["unresolved_models"].append(k)
                continue
            if not len(local):
                tally["no_collision"] += inside
                continue
            if x.get("box") is None and k not in reach:
                reach[k] = float(np.linalg.norm(local.reshape(-1, 3), axis=1).max())
                digest[k] = hashlib.blake2b(np.ascontiguousarray(local, np.float64).tobytes(), digest_size=16).digest()
            r = (reach[k] if x.get("box") is None else float(np.linalg.norm(x["box"]))) * float(x.get("scale") or 1.0) + cs
            px, py = x["pos"][0], x["pos"][1]
            if px + r < window[0] * cs or px - r > window[1] * cs or py + r < window[2] * cs or py - r > window[3] * cs:
                continue  # it cannot reach a cell of the box
            far = max(far, r)
            mine.setdefault(int(py // CELL), []).append({"k": k, "pos": x["pos"], "rot": x["rot"], "scale": x.get("scale"), "box": x.get("box"),
                                                         "inside": bool(inside), "who": name, "reach": r})
        for s, xs in mine.items():
            rows.add(s, xs)
        del refs, mine
    if far > REACH_ROWS * CELL - bcols * cs:  # then one in a row not read could reach the box as well
        raise ValueError(f"navmesh: a placed thing reaches {far:.0f} units, past the {REACH_ROWS} cell rows of shards read either side of the box")
    # the collidable references counted the other way, by base: every reference of a base whose mesh has collision
    tally["collidable"] = sum(n for k, n in per_base.items() if models.tris.get(k) is not None and len(models.tris[k]))
    if exclude is not None:
        tally["cleared"] = len(exclude.found)
    h = np.ascontiguousarray(heights, np.float32)
    code = row_code_key()
    from tools.navmesh.memo import same_code     # older code proven to make the same rows: a row kept under it is rekeyed
    older = ["defs1:" + c for c in same_code("rows", code.removeprefix("defs1:"))] + [row_code_key(legacy=True)]
    keys = {}
    for s in rows:
        keys[s] = row_key(code, window, (x0u, ytop, step), h, sample, s, rows[s], digest)
    built: dict[int, tuple] = {}
    stale = []
    if cache is not None and not dry:
        cache.mkdir(parents=True, exist_ok=True)
        for f in cache.glob("cy*"):  # a row that holds nothing now
            if shard_row(Path(f.name.split(".")[0] + ".jsonl")) not in rows:
                f.unlink()
    for s in sorted(rows):
        try:
            rec = json.loads((cache / f"cy{s:+04d}.json").read_text())
            if rec["key"] != keys[s]:
                if not any(c is not None and rec["key"] == row_key(c, window, (x0u, ytop, step), h, sample, s, rows[s], digest) for c in older):
                    raise ValueError
                rec["key"] = keys[s]          # kept under an older key of this same code: rekeyed
                (cache / f"cy{s:+04d}.json.tmp").write_text(json.dumps(rec, sort_keys=True) + "\n")
                (cache / f"cy{s:+04d}.json.tmp").replace(cache / f"cy{s:+04d}.json")
            built[s] = (_kept_runs(cache / f"cy{s:+04d}.npy"), rec)
        except (OSError, ValueError, KeyError, TypeError):
            stale.append(s)
    reused = len(built)
    if dry:   # the counter's answer: which rows a build would make again, nothing built or written
        return {"stale_rows": sorted(stale), "rows": len(rows)}
    parts = cache / "parts" if cache is not None else None
    if parts is not None:
        parts.mkdir(exist_ok=True)
        for f in parts.iterdir():
            if shard_row(Path(f.name.split(".")[0] + ".jsonl")) not in rows:
                f.unlink()
    _JOB.update(h=h, frame=(x0u, ytop, step), window=window, rows=rows, tris=models.tris, sample=sample, parts=parts,
                code=code, digest=digest)
    stretches = [0, 0]

    def keep(got) -> None:      # each row kept as it is made: a build cut short takes up where it was, and holds no row's runs
        s, runs, rec, *n = got
        if n:
            stretches[0] += n[0]
            stretches[1] += n[1]
        rec["key"] = keys[s]
        if cache is not None:
            tmp = cache / f"cy{s:+04d}.npy.tmp"
            with open(tmp, "wb") as fh:
                np.save(fh, runs)
            tmp.replace(cache / f"cy{s:+04d}.npy")
            (cache / f"cy{s:+04d}.json.tmp").write_text(json.dumps(rec, sort_keys=True) + "\n")
            (cache / f"cy{s:+04d}.json.tmp").replace(cache / f"cy{s:+04d}.json")
            runs = _kept_runs(cache / f"cy{s:+04d}.npy")
        built[s] = (runs, rec)

    n_proc = workers if workers is not None else min(4, os.cpu_count() or 1)
    try:
        if n_proc > 1 and len(stale) > 2:
            # the parent's objects frozen out of the collector before the fork: a child's collection would otherwise
            # write every tracked object's header and copy the parent's whole heap into each worker (2026-12-20: four
            # workers of a place refresh each grew 400 MB past the pages they shared)
            import gc
            gc.collect()
            gc.freeze()
            try:
                with mp.get_context("fork").Pool(n_proc) as pool:
                    for got in pool.imap_unordered(_part_job, stale):
                        keep(got)
            finally:
                gc.unfreeze()
        else:
            for s in stale:
                keep(_part_job(s))
    finally:
        _JOB.clear()
    probe = []
    for s in sorted(built):
        rec = built[s][1]
        for k in ("fed", "triangles", "band_triangles"):
            tally[k] += rec[k]
        for name, n in rec["producers"].items():
            tally["producers"][name]["fed"] += n
        probe += rec["probe"]
    made = cache / "out" if cache is not None else None     # each cell row's file kept under the keys of the rows that reach it
    if made is not None:
        made.mkdir(exist_ok=True)
    kept_out = set()
    for r in range(y0, y1 + 1):  # each cell row's file: the blocked columns of its cells and their border, from every row that reaches it
        ja, jb = r * per - bcols, (r + 1) * per + bcols
        if made is not None:
            near = [(t, keys[t]) for t in sorted(built) if abs(t - r) <= REACH_ROWS + 1]
            ok = hashlib.sha256(repr((code, window, per, bcols, near)).encode()).hexdigest()
            kf, rf = made / f"cy{r:+04d}.json", made / f"cy{r:+04d}.runs.i32"
            kept_out.add(kf.name)
            kept_out.add(rf.name)
            try:
                rec = json.loads(kf.read_text())
                if rec["key"] == ok:
                    tally["columns"] += rec["columns"]
                    if rec["columns"] or rf.stat().st_size:
                        shutil.copyfile(rf, out / f"cy{r:+04d}.runs.i32")
                    continue
            except (OSError, ValueError, KeyError):
                pass
        parts = [a[(a[:, 0] >= ja) & (a[:, 0] < jb)] for s in sorted(built) if abs(s - r) <= REACH_ROWS + 1 for a in [built[s][0]] if len(a)]
        parts = [a for a in parts if len(a)]
        if not parts:
            continue
        mask = np.zeros((jb - ja, window[1] - window[0]), bool)
        for a in parts:
            solid.paint(mask, window[0], ja, a)
        rr = solid.runs(mask, window[0], ja)
        cols = int(mask[bcols:bcols + per].sum())
        tally["columns"] += cols
        rr.tofile(out / f"cy{r:+04d}.runs.i32")
        if made is not None:
            rr.tofile(rf)
            kf.write_text(json.dumps({"key": ok, "columns": cols}))
    if made is not None:
        for f in made.iterdir():
            if f.name not in kept_out:
                f.unlink()
    np.save(out / "probe.npy", np.array(probe, np.float64).reshape(-1, 4))
    (out / "tally.json").write_text(json.dumps(tally, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"placed rows": {"built": len(stale), "reused": reused, "stretches made": stretches[0], "of": stretches[1]}}), flush=True)
    return tally


def navmesh_box(refs_dir: Path):
    """The cells the province's navmesh is built over, for the refs folder of a world plugin (`<plugin>/refs`): the
    land grid one cell in from its edge (__main__.build's default box). None when there is no land beside it."""
    from tools.navmesh import world
    try:
        b = world.Land.load(refs_dir.parent).box
    except (OSError, ValueError, KeyError):
        return None
    return b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1


def collidable_count(refs_dir: Path, data: Path, box=None, resolver=None) -> int:
    """How many references of the producers' shards can cut the navmesh: those whose base's mesh has solid
    collision, standing in the cells the navmesh is built over (`box`, by default navmesh_box). The build's own
    count of what it fed (build.json placed.objects) must equal this (tools/newworld/world/navobjects.py)."""
    from tools.navmesh import meshes
    if resolver is None:
        meshes.PROFILE = "NewWorld"
    box = navmesh_box(refs_dir) if box is None else box
    models = Models(data, resolver)
    n = 0
    for path in shard_files(refs_dir):
        refs = read_shard(path)
        models.learn(refs)
        for x in refs:
            if box is not None and not (box[0] <= x["pos"][0] // CELL <= box[2] and box[1] <= x["pos"][1] // CELL <= box[3]):
                continue
            t = models.collision(x)
            n += x.get("box") is not None or (t is not None and len(t) > 0)
    return n


def from_shards(refs_dir: Path, data: Path, resolver=None) -> tuple[np.ndarray, dict]:
    """Every shard's collision as one array (a small world, a test): the province is fed by write_rows."""
    refs = shard_refs(refs_dir)
    models = Models(data, resolver)
    models.learn(refs)
    for x in refs:
        x["base"] = x["base"] or x["edid"]
    return collide(refs, data, {k: m for k, m in models.modl.items() if m}, models.res)


def triangles(data: Path, intermediate: Path = INTERMEDIATE, resolver=None) -> tuple[np.ndarray, dict]:
    recs = json.loads(intermediate.read_text(encoding="utf-8"))["records"]
    return collide(_refs(intermediate, recs), data, own_models(recs), resolver)


def collide(refs: list[dict], data: Path, own: dict[str, str], resolver=None) -> tuple[np.ndarray, dict]:
    """The references' collision triangles in world units: own base models first, then each base's MODL/OBND."""
    from tools.navmesh import meshes
    info = bases(data, {x["base"] for x in refs if x["base"] not in own})
    info.update({k: (m, None) for k, m in own.items()})
    res = resolver or meshes.shared(data)
    out: list[np.ndarray] = []
    tally = {"refs": len(refs), "collision": 0, "no_collision": 0, "box_fallback": 0, "no_base": 0, "triangles": 0}
    tally["primitive"] = 0
    for x in sorted(refs, key=lambda r: r.get("formKey", "")):
        modl, ob = info.get(x["base"], ("", None))
        c = res.collision(modl) if modl and x.get("box") is None else None
        if x.get("box") is not None:  # a collision marker: its primitive's box (half extents round its origin) is the solid
            b = np.array(x["box"], float)
            local = nif._box_tris(-b, b)
            tally["primitive"] += 1
        elif c is not None and c.tris is not None:
            local = c.tris
            tally["collision" if len(local) else "no_collision"] += 1
        elif ob is not None:
            local = nif._box_tris(np.array(ob[:3], float), np.array(ob[3:], float))
            tally["box_fallback"] += 1
        else:
            tally["no_base"] += 1
            continue
        if not len(local):
            continue
        m = rotation(*x["rot"]) * float(x.get("scale") or 1.0)
        out.append(local.reshape(-1, 3) @ m.T + np.array(x["pos"], float))
    tris = np.concatenate(out).reshape(-1, 3, 3) if out else np.zeros((0, 3, 3))
    tally["triangles"] = len(tris)
    return tris, tally
