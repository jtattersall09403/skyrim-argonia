"""What stands fixed in a place's streets, drawn a square of ground at a time: racks, crates, benches, dead trees, a small
kit's own walls, everything that no street block of the kit already draws (tools/places/kit_blocks.py).

The game draws every thing by itself, once for each of its materials, and those draws are what a city view costs (kit
repository, docs/cost.md). Skyrim ships its fixed clutter in one model with what it stands against. The build does it
here for every place built from a kit (a carried place stays as its maker joined it), with nothing for a place's agent to make, keep or land: the fixed things of a square of SIDE
metres, or of four such where few lamps reach, become one model, a shape for each material, every face and colour as its maker gave it, and each thing stays where it
stands as its own collision. A model is named by what is in it, made once, and kept in ~/.argonia/derived/argonia-joined, a
derived folder like a kit's, never committed. The place's own rows never change.

Each solid thing is cut once as the kit's own streets are (tools/kits/economy/blocks.py, `cut`), to what a walker NEAR to it can tell: a rack or
a brush modelled for the hand has many times the faces a street shows. Leaves, cloth and other cut-out cards stay as they were made.

A plant whose row says `still` (the weeds a tool sets by the hundred at the foot of a wall, and a street's small trees, four draws each) is joined too, and stands
without swaying, as Skyrim's own ivy and moss do; every other plant that sways stays its own.

Left as it is: whatever moves, opens, is taken, named, scripted, lit or switched; a picture that is blended, swayed by
the wind or exchanged by its record; a thing alone in its square or over GREAT units long; and all of it, with a note, where this machine lacks a model."""
from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.places.kit_blocks import DERIVED, solid_model
from tools.places.kit_intake import UNITS, load, pose_key

CUT = "cut2"      # how the things are cut: a new way takes a new word, and every model is made anew
SIDE = 20.0       # metres a side where more than LAMPS reach the ground of four squares; those four are one elsewhere, at half the draws
LAMPS = 8         # what reaches one block of the kit's own streets on the average (docs/design/skyrim-asset-methods.md, section 4)
HOME = "Argonia/Joined"
STREET_TREE = 720.0      # units: a still plant's own height as it stands; a taller tree is seen from beyond the squares that are loaded, by its far model
NEAR = 2.0        # metres: how near a walker's eye is taken to be to a thing he passes
LOW = 0.008       # metres: how far off its face may come to lie, whatever the distance (a street wall may 12 mm: these are smaller)
FEW = 64          # a shape of fewer faces is left as it is
GREAT = 512.0     # units: a larger thing is drawn far off too, by its own far model, so it stays its own
KINDS = {"static", "clutter", "rock", "plant", "furniture", "tree"}       # a kit's planted pot is a `tree` row too: what sways is told by its model
KNOWN = {"id", "base", "kind", "pos", "rot", "scale", "layer", "flags", "seat", "why", "tier", "layout", "src", "need", "space",
         "cell", "fk", "edid", "persistent", "disabled", "visible_when_distant", "dont_havok_settle", "kit", "group", "set", "note", "still"}
TREE_WIND, MODEL_SPACE, SKIN, DECAL = 1 << 29, 1 << 12, 1 << 1, (1 << 26) | (1 << 27)
MOVES = (b"NiControllerManager", b"NiSwitchNode", b"NiBillboardNode", b"BSTreeNode", b"NiParticle", b"BSEffectShaderProperty",
         b"BSValueNode", b"BSMultiBound", b"BSBehaviorGraphExtraData", b"NiTransformController", b"BSOrderedNode")


def fixed(row: dict) -> bool:
    """A row that is only a thing standing there."""
    return (row.get("kind") in KINDS or rests(row)) and not (set(row) - KNOWN) and not row.get("persistent") and not row.get("disabled") \
        and not row.get("visible_when_distant") and not row.get("flags") and not (row.get("kit") or {}).get("sign")


def rests(row: dict) -> bool:
    """A row drawn without swaying, whatever its plant does elsewhere: one that says so, and every plant and tree our own code planted out of
    doors (the kit's plants, a street's growth). How tall it may be is `squares`' to say: the kit's own trees say nothing and stay their own."""
    return row.get("still") is True or bool((row.get("kit") or {}).get("plant")) and (row.get("kind") == "plant" or row.get("kind") == "tree" and bool(row.get("layout")))


def plain(data: bytes, still: bool = False) -> list | None:
    """The model's shapes when all of it can be drawn joined; else None. `still`: a swaying plant may, and is stilled."""
    from tools.places.assets import nifglb
    if any(w in data for w in MOVES):
        return None
    shapes = nifglb.dump(data)["shapes"]
    for s in shapes:
        sh = s.get("shader") or {}
        if s["hidden"] or not s["tris"]:
            return None
        if s["block"] != "BSTriShape" or s["skinned"] or s["moves"] or s["posed"] or s["N"] is None or s["UV"] is None \
                or sh.get("type") != "BSLightingShaderProperty" or (sh["flags2"] & TREE_WIND and not still) or sh["flags1"] & (MODEL_SPACE | SKIN | DECAL) \
                or (s.get("alpha") or {}).get("flags", 0) & 1 or not s["tex"][0]:
            return None
    return shapes or None


def model_of(base: str, table: dict, rows: dict, still: bool = False) -> str | None:
    """The model of a base that is a plain static, as its record names it; of a TREE too where it is to stand still."""
    t = table.get(base)
    if t:
        return t["model"] if t["sig"] == "STAT" else None
    r = rows.get(base)
    return r["model"] if r and r.get("type") in (("STAT", "TREE") if still else ("STAT",)) and r.get("model") and not r.get("alt_tex") else None


def read(model: str, table_model: bool) -> bytes | None:
    from tools.places.assets import resolve
    m = model.replace("\\", "/").removeprefix("meshes/")
    if table_model:
        f = DERIVED / f"argonia-{m.split('/')[1].lower()}" / "meshes" / m
        return f.read_bytes() if f.is_file() else None
    data = resolve.default().read("meshes\\" + m.lower().replace("/", "\\"))
    if data is None:
        data = next(((d / "meshes" / m).read_bytes() for d in sorted(DERIVED.glob("argonia-*")) if (d / "meshes" / m).is_file()), None)
    return data


def leaner(f: Path, made: list) -> dict[int, tuple]:
    """{a shape's number: (P, U, N, I, C)} of each solid shape of a model that comes to fewer faces, cut to LOW and to what is seen at NEAR."""
    from scipy.spatial import cKDTree

    from tools.kits.economy import blocks as E, mesh as M
    from tools.places.assets import nifglb
    cards = [(s.get("alpha") or {}).get("flags", 0) & 513 for s in nifglb.dump(f.read_bytes())["shapes"] if not s["hidden"] and s["tris"]]
    out = {}
    for k, (((picture, _), _, P, U, _, I, C), card) in enumerate(zip(made, cards, strict=True)):
        if card or len(I) < FEW:
            continue
        W, T, J = M.unwrap(P, U, I)
        W, T, J = E.cut(W, T, J, np.full(len(J), NEAR, "f4"), Path(picture).stem, E.SET | {"low": LOW})
        if 0 < len(J) < 0.9 * len(I):
            W, T, N, J = M.finish(W, T, J)
            out[k] = (W, T, N, J.astype("i4"), C[cKDTree(P).query(W)[1]])
    return out


def cut(f: Path) -> list:
    """A model's drawn shapes as the street draws them (tools/kits/economy/blocks.py `as_made`, each solid one `leaner`); kept beside the model."""
    from tools.kits.economy import blocks as E
    kept = f.with_name(f"{f.stem}-{CUT}.npz")
    made = E.as_made(f)
    if not kept.is_file():
        arr = {f"{q}{k}": x for k, v in leaner(f, made).items() for q, x in zip("PUNIC", v)}
        with open(tmp := kept.with_suffix(f".{id(arr)}"), "wb") as h:
            np.savez(h, **arr)
        tmp.replace(kept)
    with np.load(kept) as z:
        return [(key, donor, *(z[f"{q}{k}"] for q in "PUNIC")) if f"P{k}" in z else (key, donor, *rest) for k, (key, donor, *rest) in enumerate(made)]


class Models:
    """Each base's model, read once: its file on disk, its content's name and its shapes, or None where it stays alone."""

    def __init__(self, bases: set[str], still: set[str] = frozenset()):
        from tools.places.draft.io import catalogue_bases
        self.table = load()
        self.rows = catalogue_bases({b for b in bases if b not in self.table})
        self.still, self.got, self.size = still, {}, {}
        self.sways: set[str] = set()       # a base joined only where its row says `still`: another row of it stays its own
        self.kept = Path.home() / ".argonia" / "cache" / "joined"

    def __call__(self, base: str):
        if base not in self.got:
            still = base in self.still
            m = model_of(base, self.table, self.rows, still)
            box = np.array((self.table.get(base) or self.rows.get(base) or {}).get("bounds") or [[0] * 3] * 2, float)
            self.size[base] = float((box[1] - box[0]).max())
            if self.size[base] > (4 * GREAT if still else GREAT):         # a plant set still is measured as it stands (`squares`): a street's palm at half its size
                m = None
            data = read(m, base in self.table) if m else None
            out = None
            if data is not None and plain(data, still):
                if still and not (self.size[base] <= GREAT and model_of(base, self.table, self.rows) and plain(data)):
                    self.sways.add(base)
                sha = hashlib.sha1(data).hexdigest()[:12]
                f = self.kept / f"{sha}.nif"
                if not f.is_file():
                    f.parent.mkdir(parents=True, exist_ok=True)
                    (tmp := f.with_suffix(f".{id(self)}")).write_bytes(data)
                    tmp.replace(f)
                out = (f, sha)
            self.got[base] = out
        return self.got[base]


def models_for(refs: list[dict]) -> Models:
    R = [r for r in refs if r.get("space") == "exterior" and fixed(r)]
    return Models({r["base"] for r in R}, {r["base"] for r in R if rests(r)})


def lamps_of(refs: list[dict]) -> list:
    """(x, y, how far it reaches) of each lamp out of doors."""
    from tools.places.interiors import light_table
    q = [r for r in refs if r.get("kind") == "light" and r.get("space", "exterior") == "exterior" and not r.get("disabled")]
    table = light_table() if q else {}
    return [(*r["pos"][:2], (table.get(r["base"]) or {}).get("radius") or 512) for r in q]


def squares(refs: list[dict], models) -> dict:
    """{(column, row, metres a side): what is drawn as one there}."""
    out = defaultdict(list)
    for r in refs:
        if r.get("space") == "exterior" and fixed(r) and models(r["base"]) \
                and (rests(r) and getattr(models, "size", {}).get(r["base"], 0) * (r.get("scale") or 1) <= STREET_TREE or r["base"] not in getattr(models, "sways", ())):
            out[tuple(int(v // (SIDE * UNITS)) for v in r["pos"][:2])].append(r)
    wide, lamps, got = 2 * SIDE * UNITS, lamps_of(refs), defaultdict(list)

    def lit(c) -> int:
        return sum(max(c[0] * wide - x, x - (c[0] + 1) * wide, 0) ** 2 + max(c[1] * wide - y, y - (c[1] + 1) * wide, 0) ** 2 < far * far for x, y, far in lamps)
    few = {c: lit(c) <= LAMPS for c in {(k[0] // 2, k[1] // 2) for k in out}}
    for k, v in out.items():
        c = (k[0] // 2, k[1] // 2)
        got[(*c, 2 * SIDE) if few[c] else (*k, SIDE)] += v
    return {k: v for k, v in sorted(got.items()) if len(v) > 1}


def apply(refs: list[dict], pid: str, ids, by_cell: dict, cell_of, models=None, kit: bool = False) -> tuple[list[dict], list[str]]:
    """Joins what stands fixed in a plan's refs (changed in place). Returns (the statics to add to the plan's own bases, notes).
    `kit`: the refs are a part of a place that is built from a kit."""
    if not kit and not any(r.get("kit") for r in refs):
        return [], []
    from tools.kits.economy import blocks as E, nifs
    models = models or models_for(refs)
    home, tag = DERIVED / "argonia-joined" / "meshes", pid.replace("-", "")
    own, out, bare, memo, todo, solids = [], [], {}, {}, [], {}
    before = after = 0
    for sq, rows in squares(refs, models).items():
        mid = np.array([(sq[0] + .5) * sq[2], (sq[1] + .5) * sq[2], round(min(r["pos"][2] for r in rows) / UNITS)])
        name = hashlib.sha1("\n".join([CUT, *sorted(f"{models(r['base'])[1]} {pose_key(r)}" for r in rows)]).encode()).hexdigest()[:16]
        for f in {models(r["base"])[0] for r in rows} - set(memo):
            memo[f] = cut(f)
        groups = E.whole([(models(r["base"])[0], np.array(r["pos"]) / UNITS, E.turn(*r["rot"]) * r["scale"]) for r in rows], mid, memo)
        before += sum(len(memo[models(r["base"])[0]]) for r in rows)
        after += len(groups)
        model = f"{HOME}/{name}.nif"
        if not (home / model).is_file():
            todo.append(dict(path=home / model, name=name, groups=[(models.kept / (d := g[0].split("|"))[0], int(d[1]), *g[1:]) for g in groups.values()]))
        P = np.concatenate([g[1] for g in groups.values()]) * UNITS
        for r in rows:
            f, sha = models(r["base"])
            if r["base"] not in bare:
                bare[r["base"]] = ids(f"stat:bare:{r['base']}")
                m = solid_model(f"{HOME}/{sha}.nif")
                if not (home / m).is_file():
                    solids[home / m] = f
                own.append({"kind": "modelstatic", "fk": bare[r["base"]], "edid": f"ArgoniaBare_{sha}_{len(bare)}_{tag}", "model": m,
                            "bounds": (models.table.get(r["base"]) or models.rows[r["base"]])["bounds"]})
        key = f"{sq[0]}_{sq[1]}" + "_wide" * (sq[2] > SIDE)
        base = ids(f"stat:joined:{pid}:{key}")
        own.append({"kind": "modelstatic", "fk": base, "edid": f"ArgoniaJoined_{tag}_{key.replace('-', 'm')}", "model": model,
                    "bounds": [np.floor(P.min(0)).astype(int).tolist(), np.ceil(P.max(0)).astype(int).tolist()]})
        pos = [round(float(v), 2) for v in mid * UNITS]
        cell = tuple(cell_of(*pos[:2]))
        out.append({"id": f"{pid}.block.joined.{key}", "edid": None, "base": base, "kind": "static", "pos": pos, "rot": [0, 0, 0],
                    "scale": 1.0, "layer": "place", "fk": ids(f"ref:joined:{pid}:{key}"), "space": "exterior",
                    "cell": list(cell if cell in by_cell else rows[0]["cell"]), "persistent": False, "disabled": False,
                    "visible_when_distant": False, "dont_havok_settle": False})
        for r in rows:
            r["base"] = bare[r["base"]]
    nifs.write_blocks(todo)
    nifs.write_solids([(f, o) for o, f in solids.items()])
    refs += out
    return own, [f"fixed things joined: {before} draws made {after} in {len(out)} squares of ground"] if out else []


def own_models(things: list[dict], pdir: Path) -> None:
    """A thing drawn in a square is built on a collision-only copy that no drawn model stands beside: each such thing of a
    read-back takes the base and the model its own row in the place's files gives, the ones the draft check reads, so that
    a rule on a pair of bases (a cooking stone under its pot) knows it in both (changed in place)."""
    from tools.places.build import jsonl
    from tools.places.draft.io import catalogue_bases
    mine = [t for t in things if str(t.get("model") or "").replace("\\", "/").lower().removeprefix("meshes/").startswith(HOME.lower() + "/")
            and ".block." not in str(t.get("id"))]
    if not mine:
        return
    base = {r["id"]: r.get("base") for r in jsonl(Path(pdir) / "spaces" / "exterior" / "refs.jsonl")}
    table = load()
    rows = catalogue_bases({b for t in mine if (b := base.get(t["id"])) and b not in table})
    for t in mine:
        b = base.get(t["id"])
        if model := (table.get(b) or rows.get(b) or {}).get("model"):
            t["model"], t["base"] = model, b
