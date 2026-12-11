"""A Skyrim NIF to a GLB for the browser, in the mesh's own units and axes (Z up, game units).

The reader is `nifdump` (tools/places/assets/nifdump, built on ousnius/nifly: BSTriShape, BSDynamicTriShape,
BSSubIndexTriShape, NiTriShape and NiTriStrips, every SSE and LE vertex layout). Each drawable shape becomes one
node with the shape's transform to the root (its own and every parent node's) as the node matrix, so the GLB's
scene is the NIF's scene. Per shape: positions, normals, UVs (the shader's UV scale and offset applied), vertex
colours when the shader uses them (alpha only when it uses vertex alpha and is not a tree's, whose vertex
alpha weights its wind), the diffuse as the base colour texture
and the normal map as the normal texture, by URI (below). NiAlphaProperty's alpha test becomes alphaMode MASK at
its threshold, alpha blend becomes BLEND, the shader's two-sided flag becomes doubleSided. Each material says how
the game draws it in its extras (`look`, below): an effect shader is unlit, its colour the shader's base colour;
an additive blend (destination ONE) adds its light; a lit surface with an environment map that is blended is
glass; an opaque one is polished (`env`: its sheen); a glow map is the emissive texture and the shader's emissive colour the emissive factor. Hidden shapes (an
editor marker's) are left out, and so are effect-shader shapes in a mesh that has solid ones (a campfire's flames); a skinned shape
(a book, a banner, a bird: skinned for physics or animation) is drawn as the game rests it: each vertex carried by its
bones' rest nodes through its skin-to-bone transforms, weighted (nifdump), so a banner hangs plumb and never in its
bind pose's lean; a skinned shape whose vertices could not all be carried is drawn in its bind pose and the model's
meta says `pose_not_shown`.

A texture is referenced, never embedded: its URI is the studio's texture route, `/api/asset/tex?path=<data path,
lower case, forward slashes>&size=512` (256 for a normal map), so a texture shared by many meshes is fetched and
held once; a front end that wants another size rewrites `size` with its loader's URL modifier. The GLB's extras
list the plain data paths.

Levels: level 0 is the whole mesh. Level 1 is light: a mesh over LIGHT_TRIS triangles is simplified (quadric edge
collapse) to max(LIGHT_TRIS, a quarter); a lighter mesh's level 1 is its level 0. Triangle counts of both levels are
in the GLB's extras and the sidecar. A mesh that cannot be read becomes a placeholder box of the base's bounds,
flagged `placeholder` with the reason, never dropped."""
from __future__ import annotations

import json
import os
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from tools.places.assets.glb import Builder

NIFDUMP = Path(os.environ.get("ARGONIA_NIFDUMP", Path.home() / ".argonia" / "bin" / "nifdump"))
VERSION = 12  # bump when the GLB this writes changes; it is part of every cache key
POSE_VERSION = 1  # bump when only how a skinned shape is posed changes: part of a skinned model's key alone
LIGHT_TRIS = 1500
LIGHT_VERSION = 4  # bump when only the light (level 1) model changes: part of its file name, so level 0 is kept
EMIT_VERSION = 2  # bump when only how an emissive material is written changes: a cached model with an emissive
#                   material and another stamp is made again when next asked for (assets.mesh_info), every other kept
ALPHA_BLEND, ALPHA_TEST = 0x1, 0x200
TREE_ANIM = 1 << 29


class MeshError(Exception):
    pass


class NotNow(MeshError):
    """The mesh could not be converted this time for a reason that is not the mesh's (the reader is not built, it
    ran out of time on a busy machine, the disk): the placeholder is not kept, and the next call converts again."""


def tex_uri(p: str) -> str:
    """The texture's URI, or '' for a slot that does not name a .dds file (empty or garbage)."""
    p = p.strip()
    if not p.lower().endswith(".dds") or not p.isprintable():
        return ""
    p = p.replace("\\", "/").lower().lstrip("/")
    if p.startswith("data/"):
        p = p[5:]
    return p if p.startswith("textures/") else "textures/" + p


def image_uri(path: str, size: int) -> str:
    from urllib.parse import quote
    return f"/api/asset/tex?path={quote(path, safe='/')}&size={size}"


def uri_path(uri: str) -> str:
    """The data path a texture URI names (the inverse of image_uri)."""
    from urllib.parse import parse_qs, urlsplit
    q = parse_qs(urlsplit(uri).query)
    return q["path"][0] if "path" in q else uri


def dump(nif: bytes, tmp: Path | None = None) -> dict:
    """nifdump's shapes, each with its arrays as numpy."""
    if not NIFDUMP.exists():
        raise NotNow(f"nifdump not built: run tools/places/assets/nifdump/build.sh ({NIFDUMP})")
    try:
        with tempfile.TemporaryDirectory(dir=tmp) as d:
            i, o = Path(d) / "in.nif", Path(d) / "out.bin"
            i.write_bytes(nif)
            r = subprocess.run([str(NIFDUMP), str(i), str(o)], capture_output=True, text=True, timeout=60)
            if r.returncode < 0:
                raise NotNow(f"nifdump was killed (signal {-r.returncode})")
            if r.returncode != 0:
                raise MeshError((r.stderr or r.stdout or f"nifdump exit {r.returncode}").strip()[:300])
            raw = o.read_bytes()
    except (OSError, subprocess.TimeoutExpired) as e:
        raise NotNow(f"{type(e).__name__}: {e}"[:300]) from e
    hl = struct.unpack_from("<I", raw)[0]
    head = json.loads(raw[4:4 + hl].decode("utf-8", "replace"))
    blob = memoryview(raw)[4 + hl:]
    for s in head["shapes"]:
        n = s["verts"]
        s["P"] = np.frombuffer(blob, "<f4", n * 3, s["pos"]).reshape(n, 3)
        s["I"] = np.frombuffer(blob, "<u4", s["tris"] * 3, s["idx"]).reshape(-1, 3)
        s["N"] = np.frombuffer(blob, "<f4", n * 3, s["nrm"]).reshape(n, 3) if s["nrm"] >= 0 else None
        s["UV"] = np.frombuffer(blob, "<f4", n * 2, s["uv"]).reshape(n, 2) if s["uv"] >= 0 else None
        s["C"] = np.frombuffer(blob, "<f4", n * 4, s["col"]).reshape(n, 4) if s["col"] >= 0 else None
    return head


def _simplify(s: dict, ratio: float) -> dict:
    import fast_simplification as fs
    P, I = s["P"], s["I"].astype(np.int64)
    if ratio <= 0 or len(I) < 16:
        return s
    # a vertex split at a UV seam or a hard edge is one point of the surface: welded first, so the seams stay shut
    # (left split, each UV island is an open patch whose edges collapse apart, and a rock falls into plates)
    _, first, weld = np.unique(np.round(P.astype(np.float64), 3), axis=0, return_index=True, return_inverse=True)
    weld = weld.reshape(-1)
    W = P[first].astype(np.float32)
    IW = weld[I]
    IW = IW[(IW[:, 0] != IW[:, 1]) & (IW[:, 1] != IW[:, 2]) & (IW[:, 0] != IW[:, 2])]
    _, _, coll = fs.simplify(W, IW, target_reduction=ratio, return_collapses=True)
    P2, I2, mp = fs.replay_simplification(W, IW, coll)
    # each corner takes its UV, normal and colour from the copy of its point on the texture island the new triangle
    # lies on (the island of the original triangle nearest its middle), so a seam stays a seam in the texture too
    keep = np.full(len(P2), -1, np.int64)
    order = np.arange(len(mp))[::-1]
    keep[mp[order]] = order   # the welded point each new vertex stands for
    keep[keep < 0] = 0
    isl = _islands(I, len(P))
    copies: dict = {}
    for v, w in enumerate(weld):
        copies.setdefault(int(w), []).append(v)
    from scipy.spatial import cKDTree
    near = cKDTree(P[I].mean(1)).query(np.asarray(P2, float)[np.asarray(I2).reshape(-1, 3)].mean(1))[1]
    I2 = np.asarray(I2, np.int64).reshape(-1, 3)
    corner = np.empty_like(I2)
    trees: dict = {}
    for t_, tri in enumerate(I2):
        want = isl[I[near[t_], 0]]
        for c_, n in enumerate(tri):
            cs = copies[int(keep[n])]
            got = next((v for v in cs if isl[v] == want), None)
            if got is None:   # the point moved off its island's edge: that island's own vertex nearest it
                if want not in trees:
                    ids = np.nonzero(isl == want)[0]
                    trees[want] = (ids, cKDTree(P[ids]))
                ids, tree = trees[want]
                got = int(ids[tree.query(P2[n])[1]])
            corner[t_, c_] = got
    pairs, inv = np.unique(np.stack([I2.reshape(-1), corner.reshape(-1)], 1), axis=0, return_inverse=True)
    t = dict(s)
    t["P"] = np.asarray(P2, np.float32)[pairs[:, 0]]
    t["I"] = inv.reshape(-1, 3).astype(np.uint32)
    for k in ("N", "UV", "C"):
        t[k] = s[k][pairs[:, 1]] if s[k] is not None else None
    t["verts"], t["tris"] = len(t["P"]), len(t["I"])
    return t


def _islands(I: np.ndarray, n: int) -> np.ndarray:
    """Each vertex's texture island: the vertices joined by the triangles that share them (unwelded)."""
    parent = np.arange(n)

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in I:
        ra, rb, rc = root(a), root(b), root(c)
        parent[rb] = ra
        parent[rc] = ra
    return np.array([root(x) for x in range(n)])


def simplifiable(s: dict) -> bool:
    """Whether the light model may thin a shape: an opaque, one-sided surface. A leaf, vine or moss card is a flat
    plane cut out by its texture's alpha; collapsing its edges tears the plane and smears its UVs, so the cut-out
    falls apart into shards. Such shapes (alpha-tested, blended or two-sided) are kept whole at every level."""
    al = s.get("alpha") or {}
    return not (al.get("flags", 0) & (ALPHA_TEST | ALPHA_BLEND)) and not (s.get("shader") or {}).get("two_sided")


def is_effect(s: dict) -> bool:
    """An effect shader's shape, or a lit plane whose "diffuse" is a normal map from the effects folder (a fire's
    heat-haze plane: a refraction map, which would be drawn as a rainbow sheet). A lit shape with a real texture from
    the effects folder (a torchbug's body, a jar's cork) is a solid part."""
    tex = str((s.get("tex") or [""])[0] or "").replace("/", "\\").lower()
    refraction = tex.startswith("textures\\effects\\") and tex.rsplit(".", 1)[0].endswith("_n")
    return "effect" in str((s.get("shader") or {}).get("type", "")).lower() or refraction


ENVMAP, GLOWSHADER = 1, 2   # BSLightingShaderProperty shader types
OWN_EMIT = 1 << 22          # shader flags 1


def blend_of(s: dict) -> str:
    """How NiAlphaProperty has the game draw a shape: 'add' (blended onto what is behind with destination ONE: light
    added, black is nothing), 'alpha' (blended by the texture's alpha), 'test' (cut out at the threshold) or ''."""
    f = (s.get("alpha") or {}).get("flags", 0)
    if f & ALPHA_BLEND:
        return "add" if (f >> 5) & 0xF == 0 else "alpha"
    return "test" if f & ALPHA_TEST else ""


def look_of(s: dict) -> str:
    """The kind of material the game draws a shape with: 'effect' (an effect shader: unlit, its texture times its base
    colour), 'glass' (a lit surface blended over what is behind: an environment-mapped one, or one that adds its light),
    'lit' (every other surface)."""
    sh = s.get("shader") or {}
    if "effect" in str(sh.get("type", "")).lower():
        return "effect"
    b = blend_of(s)
    if b == "add" or (b == "alpha" and (sh.get("shader_type") == ENVMAP or sh.get("env"))):
        return "glass"
    return "lit"


def _rgb(c, mult: float = 1.0) -> list[float]:
    return [round(min(1.0, max(0.0, float(v) * mult)), 4) for v in (list(c or [0, 0, 0]) + [0, 0, 0])[:3]]


def _lin(c, mult: float = 1.0) -> list[float]:
    """A shader colour as glTF wants it: Skyrim's colours are authored and blended in gamma (sRGB) space, glTF's
    factors are linear, so each is decoded from sRGB before the multiple."""
    def dec(v: float) -> float:
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return [round(min(1.0, max(0.0, dec(min(1.0, max(0.0, float(v)))) * mult)), 4)
            for v in (list(c or [0, 0, 0]) + [0, 0, 0])[:3]]


def drawable(head: dict) -> list[dict]:
    """The shapes drawn: not hidden, not empty, with a shader where any has one (a shape with none is an emitter's or a
    water current's geometry the game never draws; a marker's model may have nothing else), and not an effect shader's (a campfire's flames, a torch's glow: the
    game draws them as additive light, a solid browser mesh would be a coloured block one walks into) unless the mesh
    is nothing but effects (a mist or spray effect, drawn so it can be seen and picked)."""
    shapes = [s for s in head["shapes"] if not s.get("hidden") and s["tris"] > 0]
    shapes = [s for s in shapes if s.get("shader")] or shapes
    solid = [s for s in shapes if not is_effect(s)]
    return solid or shapes


SWAP_VERSION = 5   # bump when how a swap is drawn changes: part of a swapped variant's cache key only
GEOMETRY = ("BSTriShape", "NiTriShape", "NiTriStrips", "BSLODTriShape", "BSSubIndexTriShape", "BSMeshLODTriShape",
            "BSDynamicTriShape")   # the blocks a record's 3D index counts, in file order


def geometry_names(raw: bytes) -> list[str | None]:
    """The names of the NIF's geometry blocks in file order: a shape's place here is its 3D index, as the game counts
    it when it applies a record's alternate textures (proved by the mangrove trial, Helstrom walk-trials-F131.md)."""
    import struct
    from tools.navmesh.nif import Nif
    n = Nif(raw)
    b, o = raw, raw.index(b"\n") + 1 + 13 + 4
    for _ in range(3):
        o += 1 + b[o]
    if n.bsver >= 103:
        o += 1 + b[o]
    ntypes = struct.unpack_from("<H", b, o)[0]
    o += 2
    for _ in range(ntypes):
        o += 4 + struct.unpack_from("<I", b, o)[0]
    o += 6 * len(n.types)          # each block's type index (2 bytes) and size (4 bytes)
    nstr = struct.unpack_from("<I", b, o)[0]
    o += 8
    strings = []
    for _ in range(nstr):
        k = struct.unpack_from("<I", b, o)[0]
        strings.append(b[o + 4:o + 4 + k].decode("latin-1"))
        o += 4 + k
    out = []
    for i, t in enumerate(n.types):
        if t in GEOMETRY:
            si = n.i32(n.offsets[i])
            out.append(strings[si] if 0 <= si < len(strings) else None)
    return out


def index_of_names(names: list[str | None]) -> dict[tuple[str, int], int]:
    """(name, its n-th occurrence) -> 3D index, so a dumped shape (known by its name and its order among shapes of
    that name) finds its place in the file."""
    seen: dict[str, int] = {}
    out = {}
    for ix, nm in enumerate(names):
        k = nm or ""
        out[(k, seen.get(k, 0))] = ix
        seen[k] = seen.get(k, 0) + 1
    return out


def swapped(shapes: list[dict], swap: list[dict] | None) -> list[dict]:
    """The shapes as a record's alternate textures (MODS) have the game draw them: a shape named in the swap takes the
    swap's texture set (its diffuse and normal map in place of the NIF's); a shape swapped to the engine's hardcoded
    NullTextureSet (`null: true`, a set with no textures, which mods use to take a shape away) is not drawn; a shape
    whose set is absent from every plugin (`textures` null, not the null set) keeps the mesh's own textures. A shape
    is matched as the game matches it, by the swap's 3D index (`index3d`: its place among the geometry blocks of the
    mesh the game loads), whatever its name, so a swap on the wrong shape shows here as in the game; by its 3D name
    only where the swap gives no index."""
    if not swap:
        return shapes
    named: dict[str, list[dict]] = {}
    by_ix: dict[int, dict] = {}
    for s in shapes:
        named.setdefault(s["name"] or "", []).append(s)
        if s.get("index3d") is not None:
            by_ix[s["index3d"]] = s
    gone, retex = set(), {}
    for a in swap:
        if a.get("index") is not None and by_ix:
            cands = [by_ix[a["index"]]] if a["index"] in by_ix else []
        else:
            cands = named.get(a.get("shape") or "", [])
            if len(cands) > 1:   # two shapes of one name and no 3D indices read: the dump's order tells them apart
                cands = [s for s in cands if s.get("order") == a.get("index")] or cands
        for s in cands:
            if a.get("textures"):
                retex[id(s)] = [a["textures"].get("diffuse") or "", a["textures"].get("normal") or ""]
            elif a.get("null"):
                gone.add(id(s))
    return [dict(s, tex=retex[id(s)] + list(s["tex"][2:])) if id(s) in retex else s for s in shapes if id(s) not in gone]


def build(head: dict, level: int = 0, swap: list[dict] | None = None, held=None,
          index_of: dict | None = None) -> tuple[bytes, dict]:
    """`held(data path) -> bool`: whether the profile holds a texture; a swapped texture it does not hold is not
    applied (the shape keeps its own) and is listed in the meta's `swap_missing`. `index_of`: each geometry block's
    3D index in the mesh (index_of_names), by which a swap is matched to its shape."""
    nth: dict[str, int] = {}
    for i, s in enumerate(head["shapes"]):
        s.setdefault("order", i)
        if index_of is not None:
            k = s.get("name") or ""
            s["index3d"] = index_of.get((k, nth.get(k, 0)))
            nth[k] = nth.get(k, 0) + 1
    missing = []
    if swap and held is not None:
        keep = []
        for a in swap:
            d = ((a.get("textures") or {}).get("diffuse") or "")
            if d and not held(tex_uri(d)):
                missing.append({"shape": a.get("shape"), "diffuse": tex_uri(d)})
                a = dict(a, textures=None)
            keep.append(a)
        swap = keep
    shapes = swapped(drawable(head), swap)
    if not shapes:
        raise MeshError("no drawable shape (all hidden, skinned, empty or swapped away)")
    full = sum(s["tris"] for s in shapes)
    if level >= 1 and full > LIGHT_TRIS:
        ratio = 1.0 - max(LIGHT_TRIS, full // 4) / full
        shapes = [_simplify(s, ratio) if simplifiable(s) else s for s in shapes]
    g = Builder()
    textures = set()
    materials = []
    for s in shapes:
        sh = s.get("shader") or {}
        look, blend = look_of(s), blend_of(s)
        mat: dict = {"name": s["name"] or "shape", "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 1.0},
                     "extras": {"look": look, "blend": blend}}
        if look == "lit" and (sh.get("shader_type") == ENVMAP or sh.get("env")):
            mat["extras"]["env"] = True   # a polished or metal surface: its environment map's sheen
        diffuse, normal = (tex_uri(t) for t in s["tex"][:2])
        glow = tex_uri(sh.get("glow") or "") if sh.get("shader_type") == GLOWSHADER else ""
        if diffuse and s["UV"] is not None:
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": g.texture(image_uri(diffuse, 512))}
            textures.add(diffuse)
            if normal and look != "effect":
                mat["normalTexture"] = {"index": g.texture(image_uri(normal, 256))}
                textures.add(normal)
        if look == "effect":   # an effect shader's colour is its base colour (nifly's emissive colour) times its scale
            mat["pbrMetallicRoughness"]["baseColorFactor"] = _rgb(sh.get("emissive_color", [1, 1, 1]), sh.get("emissive_mult", 1) or 1) + [1.0]
        elif glow and s["UV"] is not None:
            mat["emissiveTexture"] = {"index": g.texture(image_uri(glow, 256))}
            mat["emissiveFactor"] = _lin(sh.get("emissive_color", [1, 1, 1]), sh.get("emissive_mult", 1) or 1)
            textures.add(glow)
        elif sh.get("flags1", 0) & OWN_EMIT and any(sh.get("emissive_color") or []):
            # the lighting shader adds the own-emit colour (times its multiple) to the light falling on the surface,
            # which the diffuse texture then multiplies: a tint of the surface's own colour, never a glow over it.
            # glTF adds emission after the albedo, so the diffuse texture is the emissive texture too.
            mat["emissiveFactor"] = _lin(sh.get("emissive_color"), sh.get("emissive_mult", 1) or 1)
            if "baseColorTexture" in mat["pbrMetallicRoughness"]:
                mat["emissiveTexture"] = dict(mat["pbrMetallicRoughness"]["baseColorTexture"])
        al = s.get("alpha")
        if al and al["flags"] & ALPHA_TEST:
            mat["alphaMode"], mat["alphaCutoff"] = "MASK", round(al["threshold"] / 255, 4)
        elif al and al["flags"] & ALPHA_BLEND:
            mat["alphaMode"] = "BLEND"
        materials.append({"shape": s["name"] or "shape", "look": look, "blend": blend,
                          "diffuse": diffuse if s["UV"] is not None else "", "glow": glow,
                          "vertex_colors": bool(s["C"] is not None and sh.get("vertex_colors")), "env": bool(mat["extras"].get("env")),
                          "emissive": bool("emissiveFactor" in mat and any(mat["emissiveFactor"]))})
        if sh.get("two_sided"):
            mat["doubleSided"] = True
        attrs = {"POSITION": g.accessor(s["P"], "VEC3", minmax=True)}
        if s["N"] is not None:
            n = s["N"] / np.maximum(np.linalg.norm(s["N"], axis=1, keepdims=True), 1e-6)
            attrs["NORMAL"] = g.accessor(n, "VEC3")
        if s["UV"] is not None:
            uv = s["UV"] * np.array(sh.get("uv_scale", [1, 1]), np.float32) + np.array(sh.get("uv_offset", [0, 0]), np.float32)
            attrs["TEXCOORD_0"] = g.accessor(uv, "VEC2")
        if s["C"] is not None and sh.get("vertex_colors"):
            c = np.clip(s["C"], 0, 1).copy()
            if not sh.get("vertex_alpha") or sh.get("flags2", 0) & TREE_ANIM:  # a tree's vertex alpha is its wind weight
                c[:, 3] = 1.0
            attrs["COLOR_0"] = g.accessor(c, "VEC4")
        prim = {"attributes": attrs, "indices": g.accessor(s["I"], "SCALAR"), "material": g.material(mat), "mode": 4}
        m = s["m"]  # row-major 3x4 -> glTF column-major 4x4
        matrix = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, m[3], m[7], m[11], 1]
        g.node(s["name"] or "shape", None if matrix == [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] else matrix, [prim],
               {"block": s["block"], "tris": s["tris"]} | ({"moves": True} if s.get("moves") else {}))
    tris = sum(s["tris"] for s in shapes)
    meta = {"level": level, "tris": tris, "tris_full": full, "shapes": len(shapes), "textures": sorted(textures),
            "bounds": bounds(shapes), "materials": materials, "emit": EMIT_VERSION}
    if missing:
        meta["swap_missing"] = missing
    if any(s.get("skinned") and not s.get("posed") for s in shapes):
        meta["pose_not_shown"] = True
    return g.glb({"argonia": meta}), meta


def bounds(shapes: list[dict]) -> list[list[float]]:
    """The bounds of what stands: a shape that moves on its own (`moves`: a rock's circling birds) is left out, unless
    nothing else is drawn."""
    pts = []
    for s in [s for s in shapes if not s.get("moves")] or shapes:
        m = np.array(s["m"], np.float64).reshape(3, 4)
        pts.append(s["P"] @ m[:, :3].T + m[:, 3])
    p = np.concatenate(pts)
    return [p.min(0).round(2).tolist(), p.max(0).round(2).tolist()]


def placeholder(bnds: list[list[float]] | None, why: str) -> tuple[bytes, dict]:
    """A box of the bounds (64 units a side about the origin when none are known), flagged."""
    lo, hi = (np.array(bnds[0], np.float32), np.array(bnds[1], np.float32)) if bnds else (np.full(3, -32, np.float32), np.full(3, 32, np.float32))
    hi = np.maximum(hi, lo + 1)
    c = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], np.float32)
    P = lo + c * (hi - lo)
    I = np.array([0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5], np.uint32)
    g = Builder()
    mat = g.material({"name": "placeholder", "pbrMetallicRoughness": {"baseColorFactor": [1.0, 0.0, 1.0, 0.5],
                                                                      "metallicFactor": 0.0, "roughnessFactor": 1.0},
                      "alphaMode": "BLEND", "doubleSided": True})
    g.node("placeholder", None, [{"attributes": {"POSITION": g.accessor(P, "VEC3", minmax=True)}, "indices": g.accessor(I, "SCALAR"),
                                  "material": mat, "mode": 4}])
    meta = {"level": 0, "tris": 12, "tris_full": 12, "shapes": 1, "textures": [], "placeholder": True, "why": why,
            "bounds": [lo.tolist(), hi.tolist()]}
    return g.glb({"argonia": meta}), meta
