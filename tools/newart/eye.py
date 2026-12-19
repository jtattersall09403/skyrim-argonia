"""The Eye of Argonia's made models (docs/phases/nw-art.md A9; the proposal, section 7): the stone, its setting, and
the copies the quests carry, put into held item models as Bethesda's own gems and jewellery are made.

What Bethesda does, measured on the held files (Skyrim.esm GemGarnetFlawless, meshes/clutter/gemstones/garnet.nif;
JewelryRingSilverGarnet, meshes/armor/amuletsandrings/silverringgarnetgo.nif):
- a gem is untextured, hand-faceted geometry (268 triangles, every facet its own three vertices) in two shapes, a
  blended outer skin over an opaque inner body, both lit with the environment-map shader (type 1) and the ShinyGlass
  cubemap, its whole colour from vertex colours (the garnet's skin 0.494, 0, 0; its body 0.667, 0, 0), under a
  BSInvMarker and a convex-vertices rigid body;
- silver jewellery is a textured shape (diffuse with its normal map) under the same environment-map shader with the
  ShinyDull cubemap.

So the stone is faceted by hand here (Tripo's stone came back with melted facets: the proposal's checklist item 1) and
coloured per vertex: the real Eye amber, clouded gold at the rim to dark brown-orange at the centre, with the dark
slit-shaped flaw in its body (main quest 19, not placed yet); the glass copy sold in Gideon (main quest 6) cheap red
glass, the garnet's own reds a little brighter and with no flaw. The setting is Tripo's model of the reference
(shaped, cut to the prop range and its textures turned to Skyrim's maps here), in the garnet's model so it falls and
is picked up as a gem does, with the silver ring's shader. Each model's convex collision is the hull of its own shape,
in the same proportion to the shape as the garnet's hull is to the garnet (measured: about 1.33 times the visual
extent in Havok units of 1/69.99 game unit, i.e. hull = shape / 52.5 per axis, read from the donor at build time).

Made art is game files, never committed (decision 0003): the paid generation and the shaped setting are kept in the
private bucket (MADE) and under out/newart/eye-of-argonia/; `build` makes the models on the machine from them and the
player's own held donors into <derived>/argonia-eye (decision 0014), which places_deploy.sh sends.

    python -m tools.newart.eye prepare    the workshop step: the Tripo setting shaped and cut, its maps made, saved and archived
    python -m tools.newart.eye build      make every model and texture that is missing or stale
    python -m tools.newart.eye check      every model present, read back by nifitem, inside its triangle and size bars
    python -m tools.newart.eye stills OUT the line-up stills of the made models beside the held garnet and ring
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
FOLDER = "argonia-eye"
NIFITEM = Path.home() / ".argonia" / "bin" / "nifitem"
WORK = Path(os.environ.get("ARGONIA_EYE_WORK", Path.home() / ".argonia" / "art" / "eye-of-argonia"))
MADE = "s3://argonia-private-050977237313/nw/art/eye-of-argonia/"
GEN = Path("/home/ubuntu/skyrim-argonia/out/newart/eye-of-argonia/gen")   # the Tripo output, in the main tree (archived to MADE + "gen/")
U = 70.0                                                      # game units to the metre (tools/newart/weapon.py)

DONOR_GEM = "meshes/clutter/gemstones/garnet.nif"
DONOR_SILVER = "meshes/armor/amuletsandrings/silverringgarnetgo.nif"
TEX = "textures/argonia/eye/"
MESH = "meshes/argonia/eye/"

STONE_L, STONE_W, STONE_T = 0.14, 0.10, 0.055                 # the Eye: about 14 cm long (proposal section 7)
SETTING_L = 0.23                                              # the setting's whole length, loop included: its opening fits the stone
SETTING_TRIS = 3000                                           # a prop: 300 to 3,000 (proposal section 9, item 4)
SETTING_PX = 1024

# each model: the stone's colours, or the setting
MODELS = {
    "glasseye": {"kind": "stone", "skin": (0.62, 0.05, 0.04), "body": (0.78, 0.10, 0.06), "flaw": None,
                 "about": "the glass copy sold in Gideon as the Eye of Argonia (main quest 6)"},
    "eye": {"kind": "stone", "skin": (0.80, 0.52, 0.12), "body": (0.62, 0.30, 0.05), "rim": (0.92, 0.72, 0.30),
            "flaw": (0.08, 0.04, 0.02), "about": "the Eye of Argonia, Hist amber with its slit (main quest 19; not placed yet)"},
    "setting": {"kind": "setting", "about": "the Old Silver Setting, empty, tarnished silver (main quest 6)"},
}


def folder(root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER


# ---- the stone, faceted by hand

def stone(inset: float = 1.0, segs: int = 20):
    """A cut oval stone (long along Y, thin along Z, game units, centred), as a jeweller cuts one: a flat table, a
    crown of two facet rings, a sharp girdle and a pavilion of two rings to a point; every facet its own vertices, as
    Bethesda's gems are. Returns positions and triangles."""
    a, b, c = STONE_L / 2 * U * inset, STONE_W / 2 * U * inset, STONE_T / 2 * U * inset
    # (radius fraction, height fraction, ring turned by half a facet)
    rings = [(0.52, 1.0, 0), (0.82, 0.72, 1), (1.0, 0.18, 0), (1.0, -0.02, 0), (0.70, -0.55, 1), (0.30, -0.88, 0)]
    pts = [[0, 0, c]]
    for r, z, turn in rings:
        for j in range(segs):
            ph = 2 * np.pi * (j + 0.5 * turn) / segs
            pts.append([b * r * np.cos(ph), a * r * np.sin(ph), c * z])
    pts.append([0, 0, -c])
    P = np.array(pts, float)
    ring = lambda k, j: 1 + k * segs + j % segs                    # noqa: E731
    tris = [[0, ring(0, j), ring(0, j + 1)] for j in range(segs)]  # the table's fan
    for k in range(len(rings) - 1):                                 # each band, the two rings zipped by angle
        t0, t1 = rings[k][2], rings[k + 1][2]
        for j in range(segs):
            if t1 >= t0:                                            # the lower ring turned on by half a facet, or level
                tris += [[ring(k, j), ring(k + 1, j), ring(k, j + 1)], [ring(k, j + 1), ring(k + 1, j), ring(k + 1, j + 1)]]
            else:
                tris += [[ring(k, j), ring(k + 1, j - 1), ring(k + 1, j)], [ring(k, j), ring(k + 1, j), ring(k, j + 1)]]
    last = len(P) - 1
    tris += [[last, ring(len(rings) - 1, j + 1), ring(len(rings) - 1, j)] for j in range(segs)]
    tris = [t if np.dot(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]), P[t].mean(0)) > 0 else [t[0], t[2], t[1]] for t in tris]
    T = np.array(tris)
    V = P[T].reshape(-1, 3)                                    # every facet its own three vertices (flat facets)
    I = np.arange(len(V)).reshape(-1, 3)
    return V, I


def stone_colours(V: np.ndarray, m: dict, part: str) -> np.ndarray:
    base = np.array(m[part], float)
    if m["kind"] != "stone":
        raise ValueError
    if "rim" in m and part == "skin":                           # clouded gold at the rim, darker to the centre
        r = np.clip(np.hypot(V[:, 0] / (STONE_W / 2 * U), V[:, 1] / (STONE_L / 2 * U)), 0, 1)
        base = (1 - r[:, None] ** 2) * base + r[:, None] ** 2 * np.array(m["rim"])
    else:
        base = np.tile(base, (len(V), 1))
    if m.get("flaw") and part == "body":                         # the slit: a dark band down the long axis, narrow at its ends
        y = V[:, 1] / (STONE_L / 2 * U)
        half = 0.09 * (STONE_W / 2 * U) * np.sqrt(np.clip(1 - y ** 2, 0, 1))
        inside = np.abs(V[:, 0]) <= half + 1e-6
        base[inside] = m["flaw"]
    return np.hstack([base, np.ones((len(V), 1))]).astype(np.float32)


# ---- the setting, from Tripo

def prepare() -> dict:
    """The workshop step, run once by the art lane: Tripo's setting aligned (long along Y, thin along Z, centred),
    scaled to SETTING_L, cut to SETTING_TRIS keeping its texture layout, and its maps made Skyrim's (colour graded to
    the held silver ring's tarnished band with the light kept out, DirectX normal map with the gloss in its alpha);
    saved under WORK and copied to the bucket."""
    import trimesh
    import pymeshlab
    from PIL import Image
    sc = trimesh.load(GEN / "setting.glb", force="scene")
    g = list(sc.geometry.values())[0].copy()
    g.apply_transform(sc.graph.get(list(sc.graph.nodes_geometry)[0])[0])
    V = g.vertices - g.vertices.mean(0)
    w, E = np.linalg.eigh(np.cov(V.T))
    E = E[:, np.argsort(w)[::-1]]                               # long, wide, thin
    R = np.stack([E[:, 1], E[:, 0], E[:, 2]])                    # x wide, y long, z thin
    if np.linalg.det(R) < 0:
        R[0] *= -1
    P = V @ R.T
    if P[:, 1].min() + P[:, 1].max() > 0:                        # the loop (the longer, thinner end) toward -Y
        P[:, 1] *= -1; P[:, 0] *= -1
    P *= SETTING_L * U / np.ptp(P[:, 1])
    P -= (P.max(0) + P.min(0)) / 2
    uv = np.asarray(g.visual.uv, float)
    ms = pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=P, face_matrix=np.asarray(g.faces, np.int32), v_tex_coords_matrix=uv))
    ms.apply_filter("compute_texcoord_transfer_vertex_to_wedge")
    for _ in range(6):                                           # a pass stops short at texture seams: repeat to the target
        if ms.current_mesh().face_number() <= SETTING_TRIS:
            break
        ms.apply_filter("meshing_decimation_quadric_edge_collapse_with_texture", targetfacenum=SETTING_TRIS,
                        qualitythr=0.4, preserveboundary=False, preservenormal=True, planarquadric=True)
    m = ms.current_mesh()
    F = m.face_matrix(); WV = m.vertex_matrix(); WT = m.wedge_tex_coord_matrix().reshape(-1, 3, 2)
    # one vertex per (position, uv) pair, as a game shape needs
    key = {}; outV, outT, outI = [], [], []
    for f, tri in enumerate(F):
        idx = []
        for k in range(3):
            kk = (int(tri[k]), round(float(WT[f, k, 0]), 6), round(float(WT[f, k, 1]), 6))
            if kk not in key:
                key[kk] = len(outV); outV.append(WV[tri[k]]); outT.append(WT[f, k])
            idx.append(key[kk])
        outI.append(idx)
    mat = g.visual.material
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(WORK / "setting.npz", P=np.array(outV, np.float32), UV=np.array(outT, np.float32), I=np.array(outI, np.int32))
    col = mat.baseColorTexture.convert("RGB").resize((SETTING_PX, SETTING_PX), Image.Resampling.LANCZOS)
    nrm = mat.normalTexture.convert("RGB").resize((SETTING_PX, SETTING_PX), Image.Resampling.LANCZOS)
    mr = mat.metallicRoughnessTexture.convert("RGB").resize((SETTING_PX, SETTING_PX), Image.Resampling.LANCZOS)
    col.save(WORK / "setting_col.png"); nrm.save(WORK / "setting_nrm.png"); mr.save(WORK / "setting_mr.png")
    for f in ("setting.npz", "setting_col.png", "setting_nrm.png", "setting_mr.png"):
        subprocess.run(["aws", "s3", "cp", "--quiet", str(WORK / f), MADE + f], check=True)
    for f in ("setting.glb", "stone.glb"):
        if (GEN / f).exists():
            subprocess.run(["aws", "s3", "cp", "--quiet", str(GEN / f), MADE + "gen/" + f], check=True)
    return {"verts": len(outV), "tris": len(outI)}


def _work(name: str) -> Path:
    f = WORK / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["aws", "s3", "cp", "--quiet", MADE + name, str(f)], check=True)
    return f


def _held(path: str) -> bytes:
    from tools.places.assets.resolve import default, norm
    raw = default().read(norm(path, "meshes" if path.startswith("meshes") else "textures"))
    if raw is None:
        raise SystemExit(f"eye: no {path} in the load order")
    return raw


def _luma_band(path: str) -> tuple[float, float]:
    """The mean lightness and chroma of a held texture (the silver ring's), the band the setting is graded to."""
    from tools.places.assets.dds import decode
    im = np.asarray(decode(_held(path)).convert("RGB"), float) / 255
    L = im @ [0.2126, 0.7152, 0.0722]
    return float(L.mean()), float((im.max(2) - im.min(2)).mean())


def setting_maps() -> tuple:
    """The setting's colour and normal maps, Skyrim's: the colour moved to the held ring's mean lightness and chroma
    (the light Tripo baked is taken out by evening its large-scale shading), the normal map's green turned for
    DirectX, its alpha the gloss from Tripo's roughness."""
    from PIL import Image, ImageFilter
    col = np.asarray(Image.open(_work("setting_col.png")).convert("RGB"), float) / 255
    nrm = np.asarray(Image.open(_work("setting_nrm.png")).convert("RGB"), float)
    mr = np.asarray(Image.open(_work("setting_mr.png")).convert("RGB"), float) / 255
    L = col @ [0.2126, 0.7152, 0.0722]
    low = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(48)), float) / 255
    flat = col / np.maximum(low, 0.05)[..., None] * low.mean()   # large-scale light out, detail kept
    tL, tC = _luma_band("textures/armor/amuletsandrings/genericrings.dds")
    fL = flat @ [0.2126, 0.7152, 0.0722]
    grey = fL[..., None]
    chroma = flat - grey
    c0 = float((flat.max(2) - flat.min(2)).mean()) or 1e-6
    out = grey * (tL / max(fL.mean(), 1e-6)) + chroma * (tC / c0)
    out = np.clip(out, 0, 1)
    nrm[..., 1] = 255 - nrm[..., 1]                                # glTF (OpenGL) to Skyrim (DirectX) green
    gloss = np.clip(1 - mr[..., 1], 0, 1) * 255
    n_im = Image.fromarray(np.dstack([nrm, gloss]).astype(np.uint8), "RGBA")
    c_im = Image.fromarray((out * 255).astype(np.uint8), "RGB").convert("RGBA")
    return c_im, n_im, {"lightness": round(float((out @ [0.2126, 0.7152, 0.0722]).mean()), 3), "target_lightness": round(tL, 3),
                        "chroma": round(float((out.max(2) - out.min(2)).mean()), 3), "target_chroma": round(tC, 3)}


# ---- the item file nifitem reads

def _shape(P, UV, I, cols=None, tex=("", "")) -> bytes:
    P = np.asarray(P, np.float32); UV = np.asarray(UV, np.float32); I = np.asarray(I, np.uint16)
    flags = 2 if cols is not None else 0
    b = struct.pack("<III", len(P), len(I), flags)
    for t in tex:
        t = t.replace("/", "\\").encode()
        b += struct.pack("<H", len(t)) + t
    b += P.tobytes() + UV.tobytes()
    if cols is not None:
        b += np.asarray(cols, np.float32).tobytes()
    return b + I.tobytes()


def _hull(P: np.ndarray, donor: bytes) -> bytes:
    """The convex hull of our shape in the donor's proportion of hull to shape (per axis), as nifitem's HULL section."""
    from scipy.spatial import ConvexHull
    with tempfile.NamedTemporaryFile(suffix=".nif") as t:
        t.write(donor); t.flush()
        h = json.loads(subprocess.run([str(NIFITEM), "--hull", t.name], capture_output=True, text=True, check=True).stdout)
    dV = np.array(h["verts"])[:, :3]
    from tools.places.assets import nifglb
    vis = np.vstack([np.asarray(s["P"]) for s in nifglb.dump(donor)["shapes"]])
    ratio = np.ptp(dV, 0) / np.ptp(vis, 0)                      # Havok units per game unit, per axis, as Bethesda made it
    Q = np.asarray(P, float) * ratio.mean()
    hull = ConvexHull(Q)
    V = Q[hull.vertices]
    eq = hull.equations                                          # n.x + w <= 0 inside, the donor's convention
    out = b"HULL" + struct.pack("<I", len(V)) + np.hstack([V, np.zeros((len(V), 1))]).astype(np.float32).tobytes()
    return out + struct.pack("<I", len(eq)) + eq.astype(np.float32).tobytes()


def _nifitem(donor: bytes, item: bytes, out: Path, shader: bytes | None = None) -> dict:
    if not NIFITEM.exists():
        subprocess.run(["bash", str(ROOT / "tools/newart/nifitem/build.sh")], check=True, capture_output=True)
    with tempfile.TemporaryDirectory() as d:
        dn = Path(d) / "donor.nif"; dn.write_bytes(donor)
        it = Path(d) / "item.bin"; it.write_bytes(item)
        args = [str(NIFITEM), str(dn), str(it), str(out)]
        if shader:
            sn = Path(d) / "shader.nif"; sn.write_bytes(shader); args.append(str(sn))
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"eye: nifitem failed: {(r.stderr or r.stdout).strip()[:300]}")
        return json.loads(r.stdout)


def make(name: str, base: Path) -> dict:
    from tools.places.hist_states import dds
    m = MODELS[name]
    out = base / (MESH + name + ".nif"); out.parent.mkdir(parents=True, exist_ok=True)
    gem = _held(DONOR_GEM)
    if m["kind"] == "stone":
        V, I = stone()
        Vb, Ib = stone(inset=0.96)
        uv = np.zeros((len(V), 2))
        item = struct.pack("<4sI", b"NLOD", 2) + _shape(V, uv, I, stone_colours(V, m, "skin")) + \
            _shape(Vb, np.zeros((len(Vb), 2)), Ib, stone_colours(Vb, m, "body")) + _hull(V, gem)
        r = _nifitem(gem, item, out)
        return {**r, "size_cm": [round(float(x) / U * 100, 1) for x in np.ptp(V, 0)]}
    d = np.load(_work("setting.npz"))
    c_im, n_im, graded = setting_maps()
    (base / TEX).mkdir(parents=True, exist_ok=True)
    (base / (TEX + "setting.dds")).write_bytes(dds(c_im))
    (base / (TEX + "setting_n.dds")).write_bytes(dds(n_im))
    uv = np.c_[d["UV"][:, 0], 1 - d["UV"][:, 1]]                 # trimesh keeps v up (OpenGL); a game shape has v down
    item = struct.pack("<4sI", b"NLOD", 1) + _shape(d["P"], uv, d["I"], None,
                                                    ("textures/argonia/eye/setting.dds"[9:], "textures/argonia/eye/setting_n.dds"[9:])) + _hull(d["P"], gem)
    r = _nifitem(gem, item, out, shader=_held(DONOR_SILVER))
    return {**r, "size_cm": [round(float(x) / U * 100, 1) for x in np.ptp(d["P"], 0)], "graded": graded}


def stamp() -> str:
    h = hashlib.sha256(Path(__file__).read_bytes() + (ROOT / "tools/newart/nifitem/nifitem.cpp").read_bytes())
    return h.hexdigest()[:16]


def build(root: Path | None = None, force: bool = False) -> dict:
    base = folder(root); sp = base / "stamps.json"
    stamps = json.loads(sp.read_text()) if sp.exists() else {}
    st = stamp(); res = {}
    for name in MODELS:
        f = base / (MESH + name + ".nif")
        if not force and f.exists() and stamps.get(name, {}).get("stamp") == st:
            res[name] = "kept"; continue
        stamps[name] = {"stamp": st, **make(name, base)}
        res[name] = "made"
    base.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(stamps, indent=1, sort_keys=True))
    return res


BARS = {"stone": (200, 3000, (12, 16)), "setting": (300, 3000, (20, 26))}   # triangles, and the long side in cm


def check(root: Path | None = None) -> list[str]:
    base = folder(root); faults = []
    stamps = json.loads((base / "stamps.json").read_text()) if (base / "stamps.json").exists() else {}
    for name, m in MODELS.items():
        f = base / (MESH + name + ".nif")
        if not f.exists():
            faults.append(f"{f} missing"); continue
        info = json.loads(subprocess.run([str(Path.home() / ".argonia/bin/niflod"), "--info", str(f)],
                                         capture_output=True, text=True, check=True).stdout)
        tris = sum(s["tris"] for s in info["shapes"])
        lo, hi, (cl, ch) = BARS[m["kind"]]
        if not lo <= tris <= hi:
            faults.append(f"{name}: {tris} triangles, outside {lo} to {hi}")
        L = max(stamps.get(name, {}).get("size_cm") or [0])
        if not cl <= L <= ch:
            faults.append(f"{name}: {L} cm long, outside {cl} to {ch}")
        if "bhkConvexVerticesShape" not in info["blocks"] or "BSInvMarker" not in info["blocks"]:
            faults.append(f"{name}: lost the donor's collision or inventory marker")
        if m["kind"] == "setting":
            for t in ("setting.dds", "setting_n.dds"):
                if not (base / TEX / t).exists():
                    faults.append(f"{TEX}{t} missing")
            if not any("argonia\\eye\\setting.dds" in x.lower() for s in info["shapes"] for x in s["tex"]):
                faults.append(f"{name}: its shape does not draw textures/argonia/eye/setting.dds")
    return faults


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else ""
    if cmd == "prepare":
        print(json.dumps(prepare())); return 0
    if cmd == "build":
        print(json.dumps(build(force="--force" in argv))); return 0
    if cmd == "check":
        f = check()
        for x in f:
            print(x)
        print("eye: ok" if not f else f"eye: {len(f)} fault(s)"); return 1 if f else 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
