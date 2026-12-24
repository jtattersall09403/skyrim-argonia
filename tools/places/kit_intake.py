"""Take a place built whole by the owner's city kit into our place files (docs/design/kit-built-places.md, skill
place-kit-intake).

The kit (jtattersall09403/codex-city-kit-builder) stages a city at our coordinates in `work/<City>/ProjectDraft`:
its models under `Data/`, one STAT or DOOR base a model (`bases.json`), the placed references by cell row
(`refs/cy*.jsonl`, or one `refs.jsonl` from a light kit), door slots (`interactions.json`) and reserved spots (`reservations.json`). This tool moves them
into our pipeline:

    python -m tools.places.kit_intake statics <ProjectDraft> --namespace gideon   # bases -> newworld/sources/own/kit_statics.json
    python -m tools.places.kit_intake data <ProjectDraft> --namespace gideon      # Data -> ~/.argonia/derived/argonia-<ns>/
    python -m tools.places.kit_intake sections <ProjectDraft>                     # the sections and their counts
    python -m tools.places.kit_intake refs <ProjectDraft> <place_id> --sections Watch   # refs -> spaces/exterior/refs.jsonl

A kit base is a static of ours keyed `ArgoniaOwn.esp:<6 hex>` in the kit block (KIT_BASE onward), stable for life:
a key once given to a model is never given to another, so a rerun after a kit rebuild keeps every id. The build writes
each as a `modelstatic` record under the place's own form ids (own_bases.plan_own)."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import re
import shutil
from collections import Counter
from pathlib import Path

from tools.places.assets.resolve import remade

ROOT = Path(__file__).resolve().parents[2]
KIT_FILE = ROOT / "newworld" / "sources" / "own" / "kit_statics.json"
KIT_BASE = 0x0E0000          # the kit block of ArgoniaOwn.esp's pseudo keys (pack statics 00C000, banners 00D000)
KIT_END = 0x0EFFFF
OWN_BLOCK = {"townware": (0x0F0000, 0x0F0FFF)}     # a kit made beside the towns' has its own, so two lanes never give one key
PLUGIN = "ArgoniaOwn.esp"
UNITS = 70.0
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))


def load(path: Path = KIT_FILE) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def statics(draft: Path, namespace: str, path: Path = KIT_FILE, bases_file: Path | None = None) -> dict:
    """Every kit base as a row of kit_statics.json: keys kept from the file, a new model given the next free key."""
    bases = json.loads((bases_file or draft / "bases.json").read_text())
    have = load(path)
    by_kit = {(v["namespace"], v["kit"]): k for k, v in have.items()}
    first, last = OWN_BLOCK.get(namespace, (KIT_BASE, KIT_END))
    nxt = max((n for n in (int(k.split(":")[1], 16) for k in have) if first <= n <= last), default=first - 1) + 1
    for kit_key, b in sorted(bases.items()):
        if not b.get("model"):       # a stand-in (a Hist): the held piece goes there, never a base of ours
            continue
        lo, hi = b["obnd"][:3], b["obnd"][3:]
        row = {"edid": f"ArgoniaKit{namespace.title()}_{kit_key}", "model": b["model"].replace("\\", "/"),
               "bounds": [lo, hi], "sig": b["sig"], "kit": kit_key, "namespace": namespace}
        # a usable thing: the held record it copies, whose every field but its model it keeps
        row.update({f: b[f] for f in ("copy", "name") if b.get(f)})
        k = by_kit.get((namespace, kit_key))
        if k is None:
            if nxt > last:
                raise SystemExit("the kit block of ArgoniaOwn.esp is full")
            k = f"{PLUGIN}:{nxt:06X}"
            nxt += 1
        have[k] = row
    path.write_text(json.dumps(dict(sorted(have.items())), indent=1) + "\n")
    return have


def data(draft: Path, namespace: str) -> Path:
    """The kit's models and textures into our derived folder (decision 0014: made on the machine, never committed)."""
    dest = DERIVED / f"argonia-{namespace}"
    for sub in ("meshes", "textures"):
        src = draft / "Data" / sub
        if src.is_dir():
            shutil.copytree(src, dest / sub, dirs_exist_ok=True)
    remade(DERIVED)
    return dest


PIECE = 6000               # triangles: the most any of Skyrim's own building pieces should be matched by, but a landmark's


def dear(rows: list[dict]) -> list[str]:
    """What a kit's models, measured by tools.kits.budgets, say of the setting they were exported with: Gideon's pieces
    stood at 286 of 623 over the most, its bay 24,738 triangles for 3,332, for one word left out of the command."""
    over = sorted((r for r in rows if r["tris"] > PIECE), key=lambda r: -r["tris"])
    if not over:
        return []
    return [f"{len(over)} of {len(rows)} models have over {PIECE:,} triangles, {over[0]['tris']:,} the most: the first kit's "
            "pieces are exported with KIT_PROFILE=game; ask its agents for each left over the most",
            *(f"  {Path(r['k']).stem} {r['tris']:,}" for r in over[:12])]


def cost(folder: Path) -> list[str]:
    """`dear` of every near model under a hand-over's Data."""
    from tools.kits import budgets
    files = [str(f) for f in (folder / "Data" / "meshes").rglob("*.nif") if "_lod_" not in f.name.lower()]
    return dear(budgets.pooled(budgets._file, sorted(files)))


def kit_refs(draft: Path) -> list[dict]:
    out = []
    for f in sorted((draft / "refs").glob("cy*.jsonl")):
        out += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    one = draft / "refs.jsonl"       # a light kit's one file: the base by its kit key, one turn about the upright
    for line in one.read_text().splitlines() if one.exists() else ():
        r = json.loads(line)
        out.append({"base": f"{PLUGIN}:{r['key']}", "rx": 0, "ry": 0, "rz": r["turn"], **r})
    return out


def in_sections(sec: str, prefixes: list[str], exclude: list[str]) -> bool:
    return any(sec.startswith(p) for p in prefixes) and not any(sec.startswith(p) for p in exclude)


def pose_key(r: dict) -> str:
    """A kit ref's pose as the intake wrote it (base, place, turn, scale), as a short hash: stamped on the row at
    intake, so a row still carrying its stamp is provably the kit's own, untouched by us."""
    import hashlib
    q = [r.get("base"), [round(float(v), 1) for v in r.get("pos") or []],
         [round(float(v), 4) for v in r.get("rot") or []], round(float(r.get("scale") or 1.0), 4)]
    return hashlib.sha1(json.dumps(q).encode()).hexdigest()[:12]


def untouched(r: dict) -> bool:
    """Whether an exterior row is the owner's kit ref exactly as the intake placed it (doors and signs the kit
    authored are kept as designed and never judged for fit, seat or gap: owner, 2026-12-19)."""
    k = r.get("kit") or {}
    return bool(k.get("pose")) and not r.get("removed") and k["pose"] == pose_key(r)


HIST_STAND_IN = re.compile(r"Hist(Tree|Trunk|Crown)?s?\d*[A-Za-z]?$")   # a kit's Hist is a stand-in, named so
# the held living Hists (King of the Murkmire), each with its height above its own foot (its bounds' top, origin at the foot)
HELD_HIST = {"King of the Murkmire.esp:035B34": 1612, "King of the Murkmire.esp:035B35": 1031,
             "King of the Murkmire.esp:0D72B7": 1381, "King of the Murkmire.esp:0D72B8": 593,
             "King of the Murkmire.esp:0D72B9": 421}


def held_hist(row: dict, bounds: list) -> dict:
    """The held Hist that stands where a kit's stand-in did (owner, 2026-12-23: every Hist tree is our owned model):
    the one nearest its height, scaled to that height, at its foot and turn. It is ours, not the kit's: no `kit`."""
    tall = bounds[1][2] * float(row.get("scale") or 1.0)
    base = min(HELD_HIST, key=lambda k: abs(math.log(tall / HELD_HIST[k])))
    return {**{k: v for k, v in row.items() if k != "kit"}, "base": base, "kind": "tree",
            "scale": round(tall / HELD_HIST[base], 3),
            "why": f"the held Hist in the place of the kit's stand-in {row['kit']['id']}, {tall / UNITS:.1f} m tall"}


def place_rows(draft: Path, place_id: str, prefixes: list[str], exclude: list[str], namespace: str,
               table: dict | None = None) -> list[dict]:
    """The place's kit refs as exterior rows of ours: an id minted from the kit's identity, the base's kit key, the
    pose as staged (world units, radians), seated free (the kit's heights stand; the ground is patched to them)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    listed = draft / "bases.json"
    stand_ins = {k: b["obnd"] for k, b in json.loads(listed.read_text()).items() if not b.get("model")} if listed.exists() else {}
    rows = []
    for r in kit_refs(draft):
        if not in_sections(r["section"], prefixes, exclude):
            continue
        kit = r["base"].split(":", 1)[1]
        if kit in stand_ins:
            if not HIST_STAND_IN.search(kit):
                raise SystemExit(f"{kit}: has no model and is not a Hist's stand-in; the kit exports it or takes it out")
            o = stand_ins[kit]
            rows.append(held_hist({"id": mint(place_id, "kit", r["id"]), "edid": None,
                                   "pos": [round(v, 3) for v in r["pos"]], "rot": [r["rx"], r["ry"], r["rz"]],
                                   "scale": r["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
                                   "kit": {"id": r["id"], "section": r["section"]}}, [o[:3], o[3:]]))
            continue
        base = keys.get(kit)
        if base is None:
            raise SystemExit(f"{kit}: not in kit_statics.json (run statics first)")
        rows.append({"id": mint(place_id, "kit", r["id"]), "edid": None, "base": base,
                     "kind": "door" if table[base]["sig"] == "DOOR" else "static",
                     "pos": [round(v, 3) for v in r["pos"]], "rot": [r["rx"], r["ry"], r["rz"]], "scale": r["scale"],
                     "layer": "place", "flags": [], "seat": {"mode": "free"},
                     "kit": {"id": r["id"], "section": r["section"]}})
        if HIST_STAND_IN.search(kit):
            rows[-1] = held_hist(rows[-1], table[base]["bounds"])
            continue
        rows[-1]["kit"]["pose"] = pose_key(rows[-1])
    return sorted(rows, key=lambda q: q["id"])


def told(v, became: dict[str, list[str]]):
    """A record that points at a joined model, pointing at the pieces it came apart into."""
    if isinstance(v, dict):
        return {k: told(x, became) for k, x in v.items()}
    if isinstance(v, list):
        return [y for x in v for y in (became[x] if isinstance(x, str) and x in became else [told(x, became)])]
    return became[v][0] if isinstance(v, str) and v in became else v


def changed(work: Path, places: dict[str, tuple[str, ...]], namespace: str, origin: tuple[float, float],
            leave: tuple[str, ...] = ()) -> dict:
    """A change to a taken-in city's own code (the kit's tools/changed.py) brought in alone: its models over ours, its
    new pieces as rows, the rows it took away gone, every other row as it is. `places` gives each place its kit
    sections' beginnings, the place with none taking the rest; `origin` is the city's own 0, 0 in our world; `leave`
    names pieces not taken yet. A joined model whose member changed goes and its members (`of` it) stand apart; where
    we have already moved or taken out the joined model, ours stands and it is told in `ours`."""
    from tools.places.draft.io import mint
    from tools.places.hands import write_rows
    rec = json.loads((work / "changed.json").read_text())
    rec["new"] = [p for p in rec["new"] if not p["mesh"].removeprefix(f"ARG{namespace[:3].title()}").startswith(leave or ("\0",))]
    data(work, namespace)
    table = room_statics(work, namespace, placed=rec["new"]) if rec["new"] else load()
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    at = lambda p: [round(p[0] + origin[0], 3), round(p[1] + origin[1], 3), round(p[2], 3)]   # noqa: E731
    rest = next((p for p, s in places.items() if not s), None)
    home = lambda sec: next((p for p, s in places.items() if s and sec.startswith(s)), rest)   # noqa: E731
    files = {p: ROOT / "newworld" / "places" / p / "spaces" / "exterior" / "refs.jsonl" for p in places}
    rows = {p: [json.loads(line) for line in f.read_text().splitlines() if line.strip()] for p, f in files.items()}
    named = set()
    for p in rec["new"]:         # a ring of one model turned about one spot is as many pieces, each with its own id
        k = f"{namespace}/changed/{p['mesh']}/" + "/".join(str(round(v)) for v in p["position"])
        p["id"] = next(i for i in (k, f"{k}/{math.degrees(p['yaw']) % 360:.0f}", *(f"{k}/{n}#" for n in range(len(rec["new"])))) if i not in named)
        named.add(p["id"])
        p["here"] = k
    there = {(r.get("kit") or {}).get("id"): r for rs in rows.values() for r in rs}
    spot = lambda v: tuple(round(x, 1) for x in v)   # noqa: E731
    done = {spot(p["of"]) for p in rec["new"] if p.get("of") and (p["id"] in there or p["here"] in there)}     # taken apart by an earlier change
    gone, ours = set(), []
    for key, x, y, z, *_ in rec["gone"]:
        q = at([x * UNITS, y * UNITS, z * UNITS])
        hit = {r["id"] for rs in rows.values() for r in rs
               if table.get(r["base"], {}).get("kit", "").startswith(f"ARG{namespace[:3].title()}{key}")
               and max(abs(a - b) for a, b in zip(r["pos"], q)) < 2}
        gone |= hit
        if not hit and not (key == "Fixed" and spot((x, y, z)) in done):
            ours.append((key, x, y, z))
    if rec.get("whole"):         # what an earlier change of ours brought in and this one no longer has
        still = {p["id"] for p in rec["new"]}
        gone |= {r["id"] for rs in rows.values() for r in rs
                 if (k := (r.get("kit") or {}).get("id", "")).startswith(f"{namespace}/changed/") and k not in still}
    apart = {tuple(at([v * UNITS for v in g[1:4]])): [] for g in rec["gone"] if g[0] == "Fixed"}
    joined = {spot(g[1:4]) for g in ours if g[0] == "Fixed"}
    new = {p: [] for p in places}
    for p in rec["new"]:
        if p.get("of") and spot(p["of"]) in joined:
            continue
        place = home(p["section"])
        if place is None:
            raise SystemExit(f"{p['mesh']}: its section {p['section']} belongs to none of {', '.join(places)}")
        kit = p["id"]
        row = {"id": mint(place, "kit", kit), "edid": None, "base": keys[p["mesh"]],
               "kind": "door" if p["type"] == "DOOR" else "static", "pos": at(p["position"]), "rot": [0, 0, p["yaw"]],
               "scale": p["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
               "kit": {"id": kit, "section": p["section"]}}
        row["kit"]["pose"] = pose_key(row)
        old = there.get(kit)
        if old and old["id"] == row["id"] and old["kit"].get("pose") == row["kit"]["pose"]:
            row = old            # taken in before and set the same: ours, with what we have since done to it
        new[place].append(row)
        if p.get("of"):
            apart.setdefault(tuple(at([v * UNITS for v in p["of"]])), []).append(row["id"])
    became = {r["id"]: ids for q, ids in apart.items() if ids for rs in rows.values() for r in rs
              if r["id"] in gone and max(abs(a - b) for a, b in zip(r["pos"], q)) < 2}
    for p, f in files.items():
        ids = {r["id"] for r in new[p]}
        if ids or any(r["id"] in gone for r in rows[p]):
            stay = [r for r in rows[p] if r["id"] not in gone | ids]
            for r in stay:       # a footing course says whose foot it stands under
                for old in (i for i in became if i in (r.get("why") or "")):
                    r["why"] = r["why"].replace(old, became[old][0])
            write_rows(f, stay + new[p])
        kept = ROOT / "newworld" / "places" / p / "promises.jsonl"
        if kept.exists() and became:
            kept.write_text("".join((json.dumps(told(json.loads(line), became), ensure_ascii=False)
                                     if any(i in line for i in became) else line) + "\n" for line in kept.read_text().splitlines()))
    return {"models": len(rec["made"]), "new": {p: len(v) for p, v in new.items()}, "gone": len(gone), "ours": ours}


def room_statics(room: Path, namespace: str, path: Path = KIT_FILE, placed: list[dict] | None = None) -> dict:
    """A kit room's models as kit statics (bounds read from each NIF), keys kept as `statics` keeps them."""
    from tools.navmesh.nif_bounds import bounds
    mesh_dir = room / "Data" / "meshes" / "Argonia" / namespace.title()
    bases = {}
    for p in placed or json.loads((room / "survey" / "placements.json").read_text()):
        b = bounds((mesh_dir / f"{p['mesh']}.nif").read_bytes())
        bases[p["mesh"]] = {"sig": p["type"], "model": f"Argonia\\{namespace.title()}\\{p['mesh']}.nif",
                            "obnd": [*map(math.floor, b["lo"]), *map(math.ceil, b["hi"])]}
    tmp = room / "Review" / "bases.json"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(json.dumps(bases))
    return statics(room, namespace, path, bases_file=tmp)


def room_rows(room: Path, place_id: str, space: str, outside_door: str, namespace: str,
              table: dict | None = None) -> tuple[list[dict], dict]:
    """A kit room as an interior of ours: its pieces as rows in the room's own cell (game units, the room's frame),
    its door the room's hatch or leaf paired with the exterior door `outside_door` (our id) both ways, each arrival
    where the kit set it. Returns (the room's rows, the exterior door's `door` field)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    rec = json.loads((room / "room.json").read_text())
    rows, door_id = [], None
    for i, p in enumerate(json.loads((room / "survey" / "placements.json").read_text())):
        rid = mint(place_id, "kit-room", space, str(i), p["mesh"])
        row = {"id": rid, "edid": None, "base": keys[p["mesh"]], "kind": "door" if p["type"] == "DOOR" else "static",
               "pos": [round(float(v), 3) for v in p["position"]], "rot": [0, 0, float(p["yaw"])], "scale": p["scale"],
               "layer": "place", "flags": [], "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "slot": p.get("slot")}}
        if p["type"] == "DOOR" and door_id is None:
            door_id = rid
            x, y, z, a = rec["arrival"]
            row["door"] = {"to_space": "exterior", "to_ref": outside_door}
            inside = {"to_pos": [round(x * UNITS, 2), round(y * UNITS, 2), round(z * UNITS, 2)], "to_rot": [0, 0, float(a)]}
        rows.append(row)
    if door_id is None:
        raise SystemExit(f"{rec['shell']}: the room has no door")
    return rows, {"to_space": space, "to_ref": door_id, **inside}


def solid_boxes(tris, parts=()) -> list[list[float]]:
    """Each solid of a model's collision (its triangles, game units) as the box the kit's room reader takes: middle
    and size in metres, then its three axes as the columns of a matrix written by rows. `parts` is how many
    triangles each shape has (`Collision.parts`): a doorway's posts and lintel meet at their corners and are three. What
    one shape holds is told apart by the corners it shares. A box, tilted or not, comes back exactly; any other solid is boxed about its longest level
    edge."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if not len(tris):
        return []
    if len(parts) > 1:
        return [b for t in np.split(tris, np.cumsum(parts)[:-1]) for b in solid_boxes(t)]
    pts, ix = np.unique(np.round(tris.reshape(-1, 3), 2), axis=0, return_inverse=True)
    ix = ix.reshape(-1, 3)
    a, b = np.r_[ix[:, 0], ix[:, 1]], np.r_[ix[:, 1], ix[:, 2]]
    _, part = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(pts), len(pts))), directed=False)
    out = []
    for k in np.unique(part):
        q = pts[part == k] / UNITS
        axes = None
        if len(q) == 8:   # a box: three square edges from its first corner reach a neighbour each
            d = q[1:] - q[0]
            n = np.linalg.norm(d, axis=1)
            for i, j, m in itertools.combinations(range(7), 3):
                e = np.array([d[i] / n[i], d[j] / n[j], d[m] / n[m]])
                if abs(e @ e.T - np.eye(3)).max() < .02:
                    w = (q - q[0]) @ e.T
                    if all(np.minimum(abs(w[:, c]), abs(w[:, c] - w[:, c].max())).max() < .01 for c in range(3)):
                        axes = e
        if axes is None:
            d = (q[:, None] - q[None]).reshape(-1, 3)
            d = d[abs(d[:, 2]) < .005]
            u = d[np.argmax(np.linalg.norm(d, axis=1))] if len(d) else np.zeros(3)
            u = u / np.linalg.norm(u) if np.linalg.norm(u) > .01 else np.array([1., 0, 0])
            axes = np.array([u, [-u[1], u[0], 0], [0, 0, 1]])
        if np.linalg.det(axes) < 0:
            axes = axes * [[1], [1], [-1]]
        w = q @ axes.T
        out.append([round(float(v), 5) for v in (*(((w.min(0) + w.max(0)) / 2) @ axes), *np.ptp(w, axis=0), *axes.T.ravel())])
    return out


def room_atlas(rec: dict, placements: list[dict], mesh_dir: Path, dest: Path) -> list[str]:
    """A light-kit city's room in the form the kit's own room reader takes (`roomcheck.geometry`): `room.json`, and in
    `atlas/` the packed corners (`city0.bin`: place, normal, texture place; metres) with `city.json`, which gives each
    piece's runs of corners by material, its solids as boxes, and where every piece stands (metres, turning
    counter-clockwise). It is made from the exported models themselves. Returns the models the export lacks (the street
    doors' leaves, which are the exterior's)."""
    import numpy as np

    from tools.navmesh.nif import collision
    from tools.places.assets import nifglb
    pieces, blob, at, lacks = {}, [], 0, []
    for m in sorted({p["mesh"] for p in placements}):
        f = mesh_dir / f"{m}.nif"
        if not f.exists():
            lacks.append(m)
            continue
        raw, runs = f.read_bytes(), []
        for sh in nifglb.dump(raw)["shapes"]:
            t = np.asarray(sh["m"], "f8").reshape(3, 4)
            i = sh["I"].ravel()
            v = np.column_stack([(sh["P"] @ t[:, :3].T + t[:, 3])[i] / UNITS, (sh["N"] @ t[:, :3].T)[i], sh["UV"][i]])
            blob.append(v.astype("<f4").tobytes())
            runs.append([Path(sh["tex"][0].replace("\\", "/")).stem, at, len(v)])
            at += len(v) * 32
        pieces[m] = {"0": runs, "1": [], "hulls": solid_boxes((c := collision(raw)).tris, c.parts), "sockets": []}
    layout = [[p["mesh"], *(float(v) / UNITS for v in p["position"]), -float(p["yaw"]), rec["shell"], *[float(p["scale"])] * 3]
              for p in placements if p["mesh"] in pieces]
    (dest / "atlas").mkdir(parents=True, exist_ok=True)
    (dest / "atlas" / "city0.bin").write_bytes(b"".join(blob))
    (dest / "atlas" / "city.json").write_text(json.dumps({"pieces": pieces, "layout": layout, "surfaces": {}}))
    (dest / "room.json").write_text(json.dumps(rec, indent=1))
    index = dest.parent / "index.json"
    rows = json.loads(index.read_text()) if index.exists() else {}
    index.write_text(json.dumps({**rows, rec.get("slot") or rec["shell"]: rec}, indent=1))
    return lacks


def rooms_only(export: Path, place_id: str, names: list[str], copy_of: str, namespace: str) -> dict[str, list[str]]:
    """Some rooms of a light-kit city taken in before its exterior is: the models, the kit's room folder, and the
    room's place files without its street door. For the lane that furnishes them; the city's own intake writes them
    again with their doors. Returns each room's lacking models."""
    from tools.places import kit_fires, kit_lights, kit_plants
    from tools.places.draft.io import mint
    from tools.places.hands import write_rows
    data(export, namespace)
    title = namespace.title()
    meshes = export / "Data" / "meshes" / "Argonia" / title
    root = KIT_REPO / "work" / title / "atlas" / "rooms"
    pdir = ROOT / "newworld" / "places" / place_id
    if not (pdir / "place.json").exists():
        (pdir / "place.json").write_text(json.dumps(
            {"place_id": place_id, "source_id": f"kit.{place_id}", "kind": "kit", "similar": [],
             "kit": {"repo": "jtattersall09403/codex-city-kit-builder", "branch": f"build/{namespace}-interior",
                     "namespace": namespace, "sections": [], "why": "rooms only, before the exterior's intake"}}, indent=1) + "\n")
    lacks = {}
    for name in names:
        room = export / "rooms" / name
        rec, placed = (json.loads((room / f).read_text()) for f in ("room.json", "survey/placements.json"))
        lacks[name] = room_atlas(rec, placed, meshes, root / name)
        here = [p for p in placed if p["mesh"] not in lacks[name]]
        table = room_statics(export, namespace, placed=here)
        keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
        sdir = pdir / "spaces" / name
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "space.json").write_text(json.dumps({"copy_of": copy_of, "cut": {"empty": True}, "name": rec["title"],
                                                     "kit": {"room": rec["shell"]}}, indent=1) + "\n")
        write_rows(sdir / "refs.jsonl", [
            {"id": mint(place_id, "kit-room", name, str(i), p["mesh"]), "edid": None, "base": keys[p["mesh"]],
             "kind": "door" if p["type"] == "DOOR" else "static", "pos": [round(float(v), 3) for v in p["position"]],
             "rot": [0, 0, float(p["yaw"])], "scale": p["scale"], "layer": "place", "flags": [], "seat": {"mode": "free"},
             "kit": {"room": rec["shell"], "slot": p.get("slot")}} for i, p in enumerate(here)]
            + (fires := kit_fires.rows(rec.get("fires") or [], place_id, name)) + kit_lights.rows(rec, place_id, name, fires)
            + kit_plants.rows(rec.get("plants") or [], place_id, name))
    return lacks


STEP_OUT = 100.0   # units: a step out from an outside door's leaf, where its way out lands (place-doors, The arrival)


def ways(ext: dict, room_door: dict) -> None:
    """A kit door pair's ways through, each in the space it leads to: into the room at the kit's arrival (the outside
    door's `to_pos`, `to_rot`), out a step from the outside leaf on its open side, facing away from it (the room
    door's `to_pos`, `to_rot`, and the outside door's `arrival`, the same value). A kit building stands behind its
    leaf's local +y, so its open side is local -y."""
    x, y, z = ext["pos"]
    t = float((ext.get("rot") or [0, 0, 0])[2])
    out = [round(x - STEP_OUT * math.sin(t), 2), round(y - STEP_OUT * math.cos(t), 2), round(z, 2)]
    d = room_door["door"]
    if "arrival" in d:   # an older intake wrote the room's arrival on the room's own door
        ext["door"].setdefault("to_pos", d.pop("arrival"))
    if "arrival_yaw" in d:
        ext["door"].setdefault("to_rot", [0, 0, float(d.pop("arrival_yaw"))])
    d["to_pos"], d["to_rot"] = out, [0, 0, round((t + math.pi) % (2 * math.pi), 5)]
    ext["door"]["arrival"] = list(out)


KIT_REPO = Path(os.environ.get("ARGONIA_KIT", Path.home() / "codex-city-kit-builder"))


def room_dir(place_id: str, space: str) -> Path | None:
    """The kit's own folder of a kit-built place's room (its room.json: views, reserves), or None (not a kit room, or
    the kit is not staged on this machine)."""
    places = Path(os.environ.get("PLACES_DIR") or ROOT / "newworld" / "places")      # a source place's view stands elsewhere (srcview)
    kit = json.loads((places / place_id / "place.json").read_text()).get("kit") or {}
    if not kit:
        return None
    d = KIT_REPO / "work" / str(kit.get("namespace") or place_id).capitalize() / "atlas" / "rooms" / space
    return d if (d / "room.json").exists() else None


def views(room: Path) -> dict[str, dict]:
    """A kit room's own judging views by use (room.json `views`: Entry, Hearth, Work, Craft, Rise, Loft): each its eye
    and the point it looks at in game units, and its lens (mm)."""
    rec = json.loads((room / "room.json").read_text())
    return {k: {"eye": [round(c * UNITS, 1) for c in v[0]], "target": [round(c * UNITS, 1) for c in v[1]], "lens": v[2]}
            for k, v in (rec.get("views") or {}).items()}


def spots(room: Path) -> list[dict]:
    """A kit room's reserved spots (`room.json` `reserves`), read only: each its role, where the thing's underside
    stands in the room's frame in game units (the kit's reserve height is the underside, never an origin), its turn
    and its extent in game units. A spot is where a hand places a thing of ours by looking (place-interiors); nothing
    is written from it."""
    rec = json.loads((room / "room.json").read_text())
    out = []
    for r in rec.get("reserves") or []:
        x, y, z, yaw = (list(r["position"]) + [0.0])[:4]
        out.append({"role": r["role"], "underside": [round(x * UNITS, 1), round(y * UNITS, 1), round(z * UNITS, 1)],
                    "yaw": round(float(yaw), 4), "extent": [round(v * UNITS, 1) for v in (r.get("extent") or [])]})
    return out


def paint_rows(intent: dict, textures: dict[str, str], pins: dict[str, tuple[float, float]]) -> dict[str, list[dict]]:
    """The kit's symbolic ground paint (ProjectDraft/ground-intent.json rows, each naming a texture by editor id) as
    paint.jsonl strokes of the place whose pin is nearest the stroke's middle, each texture resolved to our land
    texture's key (`textures`: editor id, or a light kit's plain word for the ground -> key); numbered from paint.0001 in each place."""
    out: dict[str, list[dict]] = {p: [] for p in pins}
    for r in intent["rows"]:
        pts = r.get("polygon") or [p[:2] for p in r.get("points") or []]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        place = min(pins, key=lambda p: (pins[p][0] - cx) ** 2 + (pins[p][1] - cy) ** 2)
        said = r.get("edid") or r.get("want") or r["ground"]
        row = {k: v for k, v in r.items() if k not in ("id", "edid", "want", "ground")}
        row.update(texture=textures[said], by="agent", why=f"{r.get('why', '')} (the city kit's {said})")
        out[place].append(row)
    for rows in out.values():
        for i, row in enumerate(rows, 1):
            row["id"] = f"paint.{i:04d}"
    return out


def make_ground(place_id: str, root: Path) -> Path | None:
    """A kit place's ground bundle (`ground.<place_id>`), extracted from our world file round the place when no tool
    has made it yet: the kit place has no source drafting stage that would (a carried place's comes at place-site).
    Only under the bundles root the extractor writes to; elsewhere (a test's root) None."""
    from tools.places import extract
    if Path(root).resolve() != extract.BUNDLES.resolve():
        return None
    return extract.run(extract.ground_job(extract.load_place(place_id), None))


def ensure_bundle(bundle_id: str, root: Path) -> bool:
    """The source bundle of a kit-built place (`src.kit.<place_id>`), made on demand and never committed: the kit's
    statics as its bases, no refs (the place's refs are its own files), and the place's ground as the source's ground,
    since the kit builds at our coordinates. The tools read a kit place through it as they read a carried one. Returns
    whether it was made."""
    if not bundle_id.startswith("src.kit."):
        return False
    place_id = bundle_id[len("src.kit."):]
    ground = root / f"ground.{place_id}"
    if not (ground / "bundle.json").exists():
        ground = make_ground(place_id, root)
        if ground is None:
            return False
    bdir = root / bundle_id
    table = load()
    stamp = {"kit_statics": __import__("hashlib").sha256(KIT_FILE.read_bytes()).hexdigest()[:16] if KIT_FILE.exists() else None,
             "ground": json.loads((ground / "bundle.json").read_text()).get("stamp")}
    bj = bdir / "bundle.json"
    if bj.exists() and json.loads(bj.read_text()).get("stamp") == stamp:
        return True
    tmp = bdir.with_name(bdir.name + ".part")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "spaces" / "exterior").mkdir(parents=True)
    gmeta = json.loads((ground / "bundle.json").read_text())
    meta = {"bundle_id": bundle_id, "kind": "source", "title": f"The owner's city kit at {place_id}",
            "plugins": gmeta.get("plugins", []), "source_plugins": [], "worldspace": gmeta.get("worldspace"),
            "worldspace_edid": gmeta.get("worldspace_edid"), "anchor": gmeta.get("anchor"),
            "cells": gmeta.get("cells", []), "stamp": stamp}
    bj_tmp = tmp / "bundle.json"
    bj_tmp.write_text(json.dumps(meta, indent=1))
    rows = [{"key": k, "edid": v["edid"], "type": "Door" if v["sig"] == "DOOR" else "Static",
             "kind": "door" if v["sig"] == "DOOR" else "static", "name": None, "model": v["model"],
             "plugin": PLUGIN, "bounds": v["bounds"], "nordic": False} for k, v in sorted(table.items())]
    (tmp / "bases.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    (tmp / "npcs.jsonl").write_text("")
    gx = ground / "spaces" / "exterior"
    sj = json.loads((gx / "space.json").read_text())
    (tmp / "spaces" / "exterior" / "space.json").write_text(json.dumps({**sj, "refs": 0, "doors": 0}, indent=1))
    (tmp / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (tmp / "spaces" / "exterior" / "navmesh.jsonl").write_text("")
    for f in ("terrain.json", "terrain.f32"):
        shutil.copyfile(gx / f, tmp / "spaces" / "exterior" / f)
    if bdir.is_symlink():   # a link to another tree's copy (the look daemon's bundles): this tree's own made in its place
        bdir.unlink()
    shutil.rmtree(bdir, ignore_errors=True)
    tmp.rename(bdir)
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_intake")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("statics", "data", "sections"):
        p = sub.add_parser(name)
        p.add_argument("draft", type=Path)
        p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("refs")
    p.add_argument("draft", type=Path)
    p.add_argument("place")
    p.add_argument("--sections", nargs="+", required=True, help="the section name prefixes of this place")
    p.add_argument("--exclude", nargs="*", default=[])
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("room")
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p.add_argument("place")
    p.add_argument("space")
    p.add_argument("--door", required=True, help="our id of the exterior door the room is entered by")
    p.add_argument("--name", required=True, help="the room's name, shown on its door and inside")
    p.add_argument("--copy-of", required=True, help="the header cell `<source_id>/<cell edid>` (lighting, sound, flags)")
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("rooms", help="some rooms of a light-kit city, before its exterior is taken in")
    p.add_argument("export", type=Path, help="the city's interior export (Data/ and rooms/<Room>/)")
    p.add_argument("place")
    p.add_argument("--rooms", nargs="+", required=True)
    p.add_argument("--copy-of", default="Skyrim.esm/WhiterunAmrensHouse", help="the header cell")
    p.add_argument("--namespace", required=True)
    p = sub.add_parser("changed", help="what a change to a taken-in city's own code changed, alone")
    p.add_argument("work", type=Path, help="the folder the kit's tools/changed.py ran in")
    p.add_argument("places", nargs="+", help="each place the city was taken into, as place or place=Section,Section (the beginnings of its kit sections)")
    p.add_argument("--leave", default="", help="pieces not to take yet, comma apart")
    p.add_argument("--origin", type=float, nargs=2, required=True, help="the city's own 0, 0 in our world")
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("spots", help="a kit room's reserved spots, read only")
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p = sub.add_parser("ways", help="write every kit door pair's ways through of a place already taken in")
    p.add_argument("place")
    a = ap.parse_args(argv)
    if a.cmd == "changed":
        places = {p: tuple(filter(None, s.split(","))) for p, _, s in (q.partition("=") for q in a.places)}
        got = changed(a.work, places, a.namespace, tuple(a.origin), tuple(filter(None, a.leave.split(","))))
        print(got["models"], "models,", got["new"], "new rows,", got["gone"], "gone")
        for key, *at in got["ours"]:
            print(f"  {key} at {at} is not in our rows as the kit set it: ours stands; look at it")
        print("\n".join(cost(a.work)))
        return 0
    if a.cmd == "ways":
        from tools.places.hands import write_rows
        pdir = ROOT / "newworld" / "places" / a.place
        ext_f = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext_f.read_text().splitlines() if line.strip()]
        n = 0
        for e in ext_rows:
            d = e.get("door") or {}
            if not (e.get("kit") and d.get("to_space") and d["to_space"] != "exterior"):
                continue
            f = pdir / "spaces" / d["to_space"] / "refs.jsonl"
            rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
            ways(e, next(r for r in rows if r["id"] == d["to_ref"]))
            write_rows(f, rows)
            n += 1
        write_rows(ext_f, ext_rows)
        print(n, "door pairs given their ways through")
        return 0
    if a.cmd == "rooms":
        for name, lacks in rooms_only(a.export, a.place, a.rooms, a.copy_of, a.namespace).items():
            print(name, "taken in" + (f"; the exterior's own models, not in this export: {', '.join(lacks)}" if lacks else ""))
        return 0
    if a.cmd == "spots":
        for sp in spots(a.room):
            print(json.dumps(sp))
        return 0
    if a.cmd == "room":
        from tools.places import kit_fires, kit_lights, kit_plants
        from tools.places.hands import write_rows
        room_statics(a.room, a.namespace)
        for sub_ in ("meshes", "textures"):
            if (a.room / "Data" / sub_).is_dir():
                shutil.copytree(a.room / "Data" / sub_, DERIVED / f"argonia-{a.namespace}" / sub_, dirs_exist_ok=True)
        remade(DERIVED)
        rows, outside = room_rows(a.room, a.place, a.space, a.door, a.namespace)
        pdir = ROOT / "newworld" / "places" / a.place
        sdir = pdir / "spaces" / a.space
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "space.json").write_text(json.dumps({"copy_of": a.copy_of, "cut": {"empty": True}, "name": a.name,
                                                     "kit": {"room": json.loads((a.room / "room.json").read_text())["shell"]}},
                                                    indent=1) + "\n")
        write_rows(sdir / "refs.jsonl", rows)
        ext = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext.read_text().splitlines() if line.strip()]
        hit = [r for r in ext_rows if r["id"] == a.door]
        if not hit:
            raise SystemExit(f"{a.door}: not an exterior ref of {a.place}")
        hit[0]["door"] = {**(hit[0].get("door") or {}), **outside}
        ways(hit[0], next(r for r in rows if r["id"] == outside["to_ref"]))
        rec = json.loads((a.room / "room.json").read_text())
        fires = kit_fires.rows(rec.get("fires") or [], a.place, a.space)
        rows += fires + kit_lights.rows(rec, a.place, a.space, fires) + kit_plants.rows(rec.get("plants") or [], a.place, a.space)
        write_rows(sdir / "refs.jsonl", rows)
        write_rows(ext, ext_rows)
        print(len(rows), "room refs;", a.door, "->", outside["to_ref"])
        return 0
    if a.cmd == "statics":
        print(len(statics(a.draft, a.namespace)), "kit statics")
    elif a.cmd == "data":
        print(data(a.draft, a.namespace))
        print("\n".join(cost(a.draft)))
    elif a.cmd == "sections":
        for s, n in sorted(Counter(r["section"] for r in kit_refs(a.draft)).items()):
            print(n, s)
    else:
        from tools.places.hands import write_rows
        from tools.places import kit_fires, kit_plants
        rows = place_rows(a.draft, a.place, a.sections, a.exclude, a.namespace)
        rows += kit_fires.outside(a.draft, a.place, a.sections, a.exclude) + kit_plants.outside(a.draft, a.place, a.sections, a.exclude)
        d = ROOT / "newworld" / "places" / a.place / "spaces" / "exterior"
        d.mkdir(parents=True, exist_ok=True)
        write_rows(d / "refs.jsonl", rows)
        for r in rows:
            if r["base"] in HELD_HIST:
                print(f"{r['id']}: {r['why']}: {r['base']} at {r['pos']}, scale {r['scale']}")
        print(len(rows), "refs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
