"""The game's and the mods' own furniture and loose things, for the 3D walk of the kits' private pages (people_kits.py): the folder that the
kit repository's tools/explore.py takes with --library, in the form docs/explorer.md there gives ("A library of models").

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.held_models <kit checkout> <city>     every piece and thing the city can show

It is made in ~/.argonia/state/people-kits/held, and a model is read once. Nothing of it is ever committed, here or there: it goes from
that folder into the scene files of the owner's private artifacts and nowhere else (owner, #168, 2027-01-01).

A piece stands in the frame its pose is given in (tools/places/layout.py tipped): about its footprint's middle, its lowest point at 0, turned
as the placing code lays it. A model whose own sheet no mod holds stands in its own shape in plain wood (`in_wood`). A model that cannot be read is listed under `missing` with the reason, and the walk shows a plain block
of its measured size.
"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

STORE = Path.home() / ".argonia/state/people-kits/held"
VERSION = 3
LOGS = "hearth logs"      # the wood and the coals that the game's hearth flame brings (tools/places/kit_fires.py KINDS), about the flame's own middle
UNITS = 70.0
NEAR = 900          # pixels of a sheet to a metre of the thing that wears it: what an eye a metre off can see on his screens
SIZES = (256, 512, 1024)
WOOD, WOOD_DENSE = "textures/clutter/furniturewood01.dds", 0.4     # what a model wears whose own sheet no mod holds, and how often to a metre


def wanted(kit: Path, city: str) -> tuple[dict, set]:
    """({a word of the furniture table: the base it is}, the ids of loose things) that the city's scenes may show: the whole table and
    the whole list of held things, since goods are chosen from them, and every id its own records give."""
    at = kit / "kits/core/furnish"
    table = json.loads((at / "table.json").read_text())["pieces"]
    items = set(json.loads((at / "held.json").read_text())["things"])
    draft = kit / "cities" / city / "draft"
    for f in draft.rglob("furnish.json"):
        for r in json.loads(f.read_text()).get("things") or []:
            items |= set(r.get("items") or [])
    for f in [*draft.rglob("room.json"), draft / "held.json"]:
        said = json.loads(f.read_text()) if f.exists() else []
        for r in (said if isinstance(said, list) else said.get("held") or []):
            items |= {r.get("item") or r.get("form") or ""}
    return {w: r["form"] for w, r in table.items()}, {i for i in items if ":" in i}


def drawn(model: str, P0: np.ndarray, R: np.ndarray, c: np.ndarray, edid: str, burning: bool = False) -> list:
    """The shapes of a model as the walk takes them, in metres, in the frame its pose is given in."""
    from tools.places import assets
    from tools.places.assets import glb
    from tools.places.assets.nifglb import uri_path
    info = assets.mesh_info(model.lower())
    if info.get("placeholder"):
        raise ValueError(info.get("why") or "no model")
    j, b = glb.read(Path(info["glb"]).read_bytes())
    path = lambda t: uri_path(j["images"][j["textures"][t["index"]]["source"]]["uri"])
    out = []
    for n in j.get("nodes", []):
        if "mesh" not in n:
            continue
        m = np.array(n.get("matrix", np.eye(4).T.ravel()), float).reshape(4, 4).T
        for p in j["meshes"][n["mesh"]]["primitives"]:
            a, mat = p["attributes"], j["materials"][p["material"]]
            said, pbr = mat.get("extras") or {}, mat.get("pbrMetallicRoughness") or {}
            if "baseColorTexture" not in pbr or (worn := path(pbr["baseColorTexture"])).lower().endswith("_n.dds"):
                continue                         # heat in the air, which bends what is behind it
            light = said.get("look") == "effect" or said.get("blend") == "add"
            if light != burning or burning and not ("ember" in worn or "wood" in worn):
                continue                         # a flame's or a glow's card: the walk has its own fires
            P = glb.accessor(j, b, a["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]
            N = glb.accessor(j, b, a["NORMAL"]).astype(float) @ np.linalg.inv(m[:3, :3]) if "NORMAL" in a else np.tile([0.0, 0.0, 1.0], (len(P), 1))
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
            C = np.clip(glb.accessor(j, b, a["COLOR_0"])[:, :3], 0, 1) if "COLOR_0" in a else np.ones((len(P), 3))
            I = glb.accessor(j, b, p["indices"]).reshape(-1, 3).astype("i4")
            mode = mat.get("alphaMode")
            out.append(dict(P=(P @ R.T - c) / UNITS, N=N @ R.T, UV=glb.accessor(j, b, a["TEXCOORD_0"]).astype(float), C=C, I=I[:, ::-1] if np.linalg.det(m[:3, :3]) < 0 else I,
                            colour=path(pbr["baseColorTexture"]), normal=path(mat["normalTexture"]) if "normalTexture" in mat else "",
                            glow=path(mat["emissiveTexture"]) if "emissiveTexture" in mat and path(mat["emissiveTexture"]) != worn else worn if burning else "",
                            cut=float(mat.get("alphaCutoff", 0.5)) if mode == "MASK" else None, clear=mode == "BLEND", two=bool(mat.get("doubleSided")), env=bool(said.get("env"))))
    if not out:
        raise ValueError(f"{edid}: nothing of it is drawn but light")
    return out


def dense(s: dict) -> float:
    """How much of its sheet lies along a metre of a shape: the middling face's."""
    T, U = s["P"][s["I"]], s["UV"][s["I"]]
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    e, f = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
    u = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])
    ok = (a > 1e-8) & (u > 1e-10)
    if not ok.any():
        return 1.0
    d, w = np.sqrt(u[ok] / a[ok]), a[ok]
    o = np.argsort(d)
    return float(d[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)])


def one(base: str, tip) -> dict:
    """A base's model in the store: its file, its box and the sheets it wears. Raises with the reason where it cannot be read."""
    from tools.places import layout
    m = layout.measure(base)
    P, R, c = layout.tipped(m, None if tip == LOGS else tip)
    if tip == LOGS:
        R, c = np.eye(3), np.zeros(3)
    f = STORE / "models" / (hashlib.sha1(json.dumps([VERSION, m["model"], tip if tip == LOGS else list(tip or []), np.round([m["lo"], m["hi"]], 2).tolist()]).encode()).hexdigest()[:20] + ".npz")
    side = f.with_suffix(".json")
    if not side.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        S = drawn(m["model"], P, np.asarray(R, float), c, str(m.get("edid")), tip == LOGS)
        rows = []
        for s in S:
            rows.append({k: s[k] for k in ("colour", "normal", "glow", "cut", "clear", "two", "env")} | {"dense": dense(s)})
        np.savez_compressed(f, **{f"{k}{i}": s[k].astype("i4" if k == "I" else "f4") for i, s in enumerate(S) for k in ("P", "N", "UV", "C", "I")})
        side.write_text(json.dumps(dict(shapes=rows, lo=((P.min(0) - c) / UNITS).round(4).tolist(), hi=((P.max(0) - c) / UNITS).round(4).tolist(), edid=m.get("edid"))))
    return json.loads(side.read_text()) | {"file": str(f)}


def in_wood(model: dict, lost: set) -> dict:
    """A model whose own sheet nobody holds, in the plain wood of the game's furniture, its grain at the size that furniture has."""
    if model["file"].endswith("-wood.npz"):
        return model
    f = Path(model["file"])
    Z, side = dict(np.load(f)), json.loads(f.with_suffix(".json").read_text())["shapes"]
    for i, s in enumerate(model["shapes"]):
        if s["sheet"] in lost:
            Z[f"UV{i}"] = Z[f"UV{i}"] * (WOOD_DENSE / max(side[i]["dense"], 1e-3))
    to = f.with_name(f.stem + "-wood.npz")
    np.savez_compressed(to, **Z)
    return model | dict(file=str(to), shapes=[s | dict(sheet=name_of(WOOD), cut=None, clear=False) if s["sheet"] in lost else s for s in model["shapes"]])


def name_of(path: str) -> str:
    return "held\\" + path.lower().replace("/", "\\").removeprefix("textures\\").removesuffix(".dds")


def sheet(path: str, normal: str, glow: str, size: int) -> dict:
    """The pictures of a sheet at a size, from the store of the studio's converter: the normal's alpha is how much it shines."""
    from tools.places import assets
    got = {"size": size}
    for k, p, alpha in (("c", path, True), ("n", normal, True), ("g", glow, False)):
        if p and (i := assets.tex_info(p, size, alpha)):
            got[k] = i["webp"]
    return got


def make(kit: Path, city: str) -> Path:
    from tools.places.placing.furnish import as_it_lies
    from tools.places.placing.table import words
    from tools.places.ware import key_of
    said, (pieces, items) = words(), wanted(kit, city)
    own = lambda b: key_of(b[5:]) if b.startswith("ware:") else b
    index = dict(pieces={}, items={}, models={}, sheets={}, missing={}, in_wood={})
    from tools.places.kit_fires import KINDS
    asked = [("pieces", LOGS, KINDS["hearth"]["flame"], LOGS)] + [("pieces", w, b, said.get(w, {}).get("tip")) for w, b in pieces.items()] + [("items", i, i, None) for i in sorted(items)]

    def read(q):
        kind, name, base, tip = q
        try:
            base = own(base)
            return q, one(base, as_it_lies(dict(base=base)).get("tip") if kind == "items" else tip)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - whatever stops one model is told of it, and the next is read
            return q, str(e)[:200]
    with ThreadPoolExecutor(4) as ex:
        done = list(ex.map(read, asked))
    wear = {}
    for (kind, name, *_), got in done:
        if isinstance(got, str):
            index["missing"][name] = got
            continue
        k = Path(got["file"]).stem
        index[kind][name] = k
        index["models"][k] = dict(file=got["file"], lo=got["lo"], hi=got["hi"], edid=got["edid"],
                                  shapes=[dict(sheet=name_of(s["colour"]), cut=s["cut"], clear=s["clear"], two=s["two"], glowing=bool(s["glow"]), gloss=90.0 if s["env"] else 50.0, spec=0.8 if s["env"] else 0.5) for s in got["shapes"]])
        for s in got["shapes"]:
            q = wear.setdefault(name_of(s["colour"]), dict(path=s["colour"], normal="", glow="", size=SIZES[0]))
            q["normal"], q["glow"] = q["normal"] or s["normal"], q["glow"] or s["glow"]
            q["size"] = max(q["size"], next((n for n in SIZES if n * s["dense"] >= NEAR), SIZES[-1]))
    with ThreadPoolExecutor(4) as ex:
        index["sheets"] = dict(ex.map(lambda q: (q[0], sheet(q[1]["path"], q[1]["normal"], q[1]["glow"], q[1]["size"])), wear.items()))
    lost = {k for k, q in index["sheets"].items() if "c" not in q}
    for kind in ("pieces", "items"):
        for name, k in list(index[kind].items()):
            if gone := lost & {s["sheet"] for s in index["models"][k]["shapes"]}:
                if name_of(WOOD) in index["sheets"] and "c" in index["sheets"][name_of(WOOD)]:
                    index["models"][k] = in_wood(index["models"][k], lost)
                    index["in_wood"][name] = sorted(gone)[0]
                else:
                    index["missing"][name] = f"its sheet is not held: {sorted(gone)[0]}"
                    del index[kind][name]
    out = STORE / city
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.json").write_text(json.dumps(index))
    print(f"{city}: {len(index['pieces'])} pieces and {len(index['items'])} loose things of the game's and the mods' own, {len(index['sheets'])} sheets"
          + "".join(f"\n  its own shape in plain wood, since no mod holds its sheet: {k}: {v}" for k, v in sorted(index["in_wood"].items()))
          + "".join(f"\n  not read: {k}: {v}" for k, v in sorted(index["missing"].items())))
    return out


if __name__ == "__main__":
    make(Path(sys.argv[1]).resolve(), sys.argv[2])
