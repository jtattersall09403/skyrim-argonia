"""Whether a model stays where it is placed, and a copy of it that does: the rigid bodies of a Skyrim SE mesh (NIF
20.2.0.7, stream 100) read for their motion, and a moving body turned into a fixed one.

A rigid body that is not fixed (Havok motion FIXED) is a moving one, whatever record places the model; it sleeps
where placed at cell load until something strikes it, and two placed inside one another push apart and drop (the
woven disc, mass 15, hung back to back with its twin; tools/places/draft/falls.py judges the placing).
Bethesda's hanging shop signs (Skyrim.esm SignWRAlchemyShop01, an MSTT) hold their swinging board's moving body to a
fixed bracket body with a hinge constraint, so they swing and never fall; every other static they place carries
fixed bodies on the static layer (Barrel01: layer 1, motion FIXED, mass 0). A body is held when it is fixed or
keyframed, or weightless, or on a layer of fixed things, or when the model ties its bodies with a constraint beside a fixed one; anything else falls.

Offsets in a bhkRigidBody (bhkWorldObject, then bhkRigidBodyCInfo2010; niftools' nif.xml read as a spec, measured on
Barrel01 and Basket01): the Havok filter's layer at +4 and again at +32, the inertia matrix +116 (48 bytes), mass
+180, motion system +224, deactivator +225, solver deactivation +226, quality +227.

    bodies(data) -> [Body]            every rigid body with its layer, motion, quality and mass
    falls(data) -> list[Body]         the bodies the game would let fall ([] when the model stays put)
    fixed(data) -> bytes              the same model with every body fixed on the static layer and BSXFlags' Dynamic bit off
    constraints(data) -> [dict]       every constraint with the bodies it ties (a limited hinge with its frames and limits)
    swaying(data, rig) -> bytes       the model hung as Bethesda's shop signs hang: its moving body hinged to a fixing

The still copies: a static of ours over a held model whose body falls places `argonia/still/<held path>` instead
(newworld/sources/own/still_models.json lists the held models; tools/places/own_bases.py `still_model`). Each copy is
the player's own held model with its bodies fixed, so it is a derived file (decision 0014), made on the machine under
`<derived>/argonia-still/meshes/argonia/still/` (`ARGONIA_DERIVED`, default ~/.argonia/derived), never committed;
places_deploy.sh sends it to the play machine, where stack.ps1 lays ours/derived-NewWorld/argonia-still over every
mod. The asset resolvers make a missing copy on first ask.

The swaying copies: a held model listed under still_models.json "sway" with its rig also gets
`argonia/sway/<held path>` (derived folder argonia-sway, sent the same way): its shapes on a child node whose moving
body (collision the convex hull of what is seen, the board's mass and motion values) hangs on a limited hinge from a
small fixed capsule hidden behind the pivot. A base of ours listed under "sway_bases" places it; the default is still.

The hidden-card copies: a held model listed under still_models.json "hide" with the names of some of its shapes is
copied at its own path (derived folder argonia-still, meshes/<held path>, so it wins over the archive's) with those
shapes hidden (NiAVObject flag 1), every other byte the held model's. The held torch (weapons/torch/torch.nif, which
Torch01 equips) carries a two-sided heat-refraction card on a lag bone above its flame; in our stack the game draws it
as a flat charcoal-grey plane trailing the night watch (#118), so its copy hides it and keeps the flame, embers, glow
and light. A copy at a held model's own path changes that model everywhere the game draws it, the player's torch too.

The marked copies: a held weapon listed under still_models.json "inv" with an inventory marker (rotation x, y, z in
milliradians, zoom) is copied at its own path (derived folder argonia-still) with a BSInvMarker named INV added to
its root's extra data, every other byte the held model's. The marker is what Bethesda gives every sword it frames in
the inventory and barter menus (weapons/iron/longsword.nif: 4712, 6283, 0; 1.2). A model with no marker whose drawn
shapes are all turned half round about their long axis (shadowscale/shadowsword.nif, the Argonian Sword) shows there
as a small dark speck high right of centre (helstrom F136); tools/places/stock/ground.py `inv_defect` finds one.

The round water: a held square water sheet listed under still_models.json "disc" is copied with its points drawn in to a
circle, for a basin a kit built (own_bases.BASIN). The shaped water: the same square sheet with its points drawn in to an
outline of the kit's own, one copy a row of newworld/sources/own/water_sheets.json, for a pan or a pool that no circle fits.

  python -m tools.newart.still build      make every still, swaying, hidden-card and marked copy that is missing or not current
  python -m tools.newart.still check      each copy present and held (a swaying copy by its hinge)
  python -m tools.newart.still measure    every base of ours whose placed model falls (empty when the list is whole)
"""
from __future__ import annotations

import json
import os
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

from tools.navmesh.nif import Nif

LAYER, LAYER2, INERTIA, MASS, MOTION, SOLVER, QUALITY = 4, 32, 116, 180, 224, 226, 227
FIXED, KEYFRAMED = 5, 4                     # hkpMotion 2010: 4 keyframed, 5 fixed
OLD_FIXED = 7                               # the 550 enum's fixed, which meshes converted from Oldrim carry (RockCliff07)
QUAL_FIXED = 0
STATIC_LAYER = 1
# static, animstatic, trees, terrain: a body on these layers is not one the game drops (converted walls and lantern
# posts carry a weighted body there and stand); the falling discs and Bethesda's moving boards are on clutter (4)
STILL_LAYERS = {1, 2, 9, 13}
SOLVER_OFF = 1
BSX_DYNAMIC = 0x40
BODIES = ("bhkRigidBody", "bhkRigidBodyT")
SSE = 100                                   # the layout above is the SE stream's


@dataclass
class Body:
    block: int
    layer: int
    motion: int
    quality: int
    mass: float

    @property
    def held(self) -> bool:
        return self.motion in (FIXED, KEYFRAMED, OLD_FIXED) or self.mass == 0 or self.layer in STILL_LAYERS


def _nif(data: bytes) -> Nif:
    n = Nif(data)
    if n.bsver != SSE:
        raise ValueError(f"stream {n.bsver}: only the SE layout ({SSE}) is read")
    return n


def bodies(data: bytes) -> list[Body]:
    n = _nif(data)
    out = []
    for i, t in enumerate(n.types):
        if t in BODIES:
            o = n.offsets[i]
            out.append(Body(i, n.b[o + LAYER], n.b[o + MOTION], n.b[o + QUALITY], n.f(o + MASS)))
    return out


def constraints(data: bytes) -> list[dict]:
    """Every constraint block: its type and the bodies it ties (block numbers); a limited hinge also its frame in each
    body's space (Havok units: axis, perp1, perp2, pivot), its limits in radians, friction and motor type."""
    n = _nif(data)
    out = []
    for i, t in enumerate(n.types):
        if not t.endswith("Constraint"):
            continue
        o = n.offsets[i]
        k = n.u32(o)
        c = {"block": i, "type": t, "bodies": [n.i32(o + 4 + 4 * j) for j in range(k)]}
        if t == "bhkLimitedHingeConstraint":
            h = o + 4 + 4 * k + 4
            v = [n.f(h + 16 * j, 3) for j in range(8)]
            names = ("axis", "perp1", "perp2", "pivot")
            c |= {"a": dict(zip(names, v[:4])), "b": dict(zip(names, v[4:])), "limits": n.f(h + 128, 2),
                  "friction": n.f(h + 136), "motor": n.b[h + 140]}
        out.append(c)
    return out


def falls(data: bytes) -> list[Body]:
    """The bodies that drop when the cell loads: moving, and tied by no constraint, directly or through other bodies,
    to a held one (Bethesda's sign board hinged to its fixed bracket stays)."""
    bs = bodies(data)
    held = {b.block for b in bs if b.held}
    ties = [set(c["bodies"]) for c in constraints(data)]
    grew = True
    while grew:
        grew = False
        for t in ties:
            if t & held and not t <= held:
                held |= t
                grew = True
    return [b for b in bs if b.block not in held]


def fixed(data: bytes) -> bytes:
    """Every body fixed on the static layer, weightless, as Bethesda's statics carry theirs; the model's BSXFlags no
    longer says Dynamic. The shapes, the nodes and every byte else are the held model's."""
    n = _nif(data)
    b = bytearray(data)
    for i, t in enumerate(n.types):
        o = n.offsets[i]
        if t in BODIES:
            _fix(b, o)
        elif t == "BSXFlags":
            v = struct.unpack_from("<I", b, o + 4)[0]
            struct.pack_into("<I", b, o + 4, v & ~BSX_DYNAMIC)
    out = bytes(b)
    if falls(out):
        raise ValueError("a body still moves after fixing")
    return out


def _fix(b: bytearray, o: int) -> None:
    b[o + LAYER] = b[o + LAYER2] = STATIC_LAYER
    b[o + INERTIA:o + INERTIA + 48] = bytes(48)
    struct.pack_into("<f", b, o + MASS, 0.0)
    b[o + MOTION], b[o + SOLVER], b[o + QUALITY] = FIXED, SOLVER_OFF, QUAL_FIXED


# The swaying copy, hung as Bethesda hangs a shop sign. Measured on Skyrim.esm's SignWRAlchemyShop01 and
# SignWRBanneredMare01 (MSTT, no record flags, placed unscaled with no reference flags, so no Don't Havok Settle):
# the bracket is a fixed capsule body on the static layer at the root; the board's moving body sits on a child node
# (box inertia, clutter layer, mass 5, damping 0.0996 linear and 0.0498 angular, friction 0.3, restitution 0.8,
# penetration depth 0.034, quality moving) and lists a bhkLimitedHingeConstraint (A the board, B the bracket, the
# axle along the bracket, the pivot where the board's node sits, limits -80 to +80 degrees, friction 0.01, no motor);
# BSXFlags 0xCA (Havok, Complex, Dynamic, Articulated).
HAVOK = 69.99                               # game units per Havok unit (the sign's node at 59.799, its pivot 0.85438)
BOARD = {"mass": 5.0, "friction": 0.3, "restitution": 0.8, "penetration": 0.034, "motion": (3, 1, 2, 4)}
BSX_HINGED = 0xCA
FRICTION, RESTITUTION, PENETRATION, NCON = 200, 208, 220, 244
TRANSLATION, CENTRE = 52, 164
HULL_RADIUS = 0.01                          # the hull's skin in Havok units (0.7 game units; the board carries 0.05)
CAPSULE_MAT = 0x84E226A3                    # the bracket capsule's Havok material


def _blocks(data: bytes):
    """The NIF cut at its block table: [head, types, block type indexes, strings, groups, blocks, footer]."""
    b = data
    o0 = b.index(b"\n") + 1
    o = o0 + 17
    for _ in range(3):
        o += 1 + b[o]
    head = b[:o]
    nt = struct.unpack_from("<H", b, o)[0]; o += 2
    types = []
    for _ in range(nt):
        k = struct.unpack_from("<I", b, o)[0]; types.append(b[o + 4:o + 4 + k].decode("ascii")); o += 4 + k
    nb = struct.unpack_from("<I", b, o0 + 9)[0]
    idx = list(struct.unpack_from(f"<{nb}H", b, o)); o += 2 * nb
    sizes = struct.unpack_from(f"<{nb}I", b, o); o += 4 * nb
    ns = struct.unpack_from("<I", b, o)[0]; o += 8
    strings = []
    for _ in range(ns):
        k = struct.unpack_from("<I", b, o)[0]; strings.append(b[o + 4:o + 4 + k]); o += 4 + k
    ng = struct.unpack_from("<I", b, o)[0]; groups = b[o:o + 4 + 4 * ng]; o += 4 + 4 * ng
    blocks = []
    for s in sizes:
        blocks.append(bytearray(b[o:o + s])); o += s
    return [head, types, idx, strings, groups, blocks, b[o:]]


def _join(head, types, idx, strings, groups, blocks, foot) -> bytes:
    head = bytearray(head)
    struct.pack_into("<I", head, head.index(b"\n") + 1 + 9, len(blocks))
    out = head + struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode("ascii")
    out += struct.pack(f"<{len(idx)}H", *idx) + struct.pack(f"<{len(blocks)}I", *map(len, blocks))
    out += struct.pack("<II", len(strings), max(map(len, strings), default=0))
    for s in strings:
        out += struct.pack("<I", len(s)) + s
    return bytes(out + groups + b"".join(blocks) + foot)


def _seen_hull(data: bytes):
    """The convex hull of the model's shown shapes, from their real vertices, as a bhkConvexVerticesShape's vertex and
    plane lists (Havok units; a plane n.x + w <= 0 inside), with the solid hull's centre and inertia at the board's
    mass. Coplanar faces share one plane."""
    import numpy as np
    from scipy.spatial import ConvexHull
    from tools.places.assets import nifglb
    pts = []
    for s in nifglb.dump(data)["shapes"]:
        if s.get("hidden") or s.get("skinned"):
            continue
        m = np.array(s["m"], float).reshape(3, 4)
        pts.append(np.asarray(s["P"], float) @ m[:, :3].T + m[:, 3])
    h = ConvexHull(np.vstack(pts) / HAVOK)
    verts = h.points[h.vertices]
    planes = {}
    for eq in h.equations:                  # unit outward normal and offset: n.x + w <= 0 inside
        planes.setdefault(tuple(np.round(eq[:3], 3)), eq)
    out = struct.pack("<I", len(verts)) + b"".join(struct.pack("<4f", *p, 0.0) for p in verts)
    out += struct.pack("<I", len(planes)) + b"".join(struct.pack("<4f", *eq) for eq in planes.values())
    # the solid's mass properties from tetrahedra on its triangles (uniform density, the board's mass)
    o = verts.mean(axis=0)
    tets = [(o, *h.points[f]) for f in h.simplices]
    vol = np.array([abs(np.linalg.det(np.array([a - t[0] for a in t[1:]]))) / 6 for t in tets])
    cen = np.array([np.mean(t, axis=0) for t in tets])
    centre = (vol[:, None] * cen).sum(0) / vol.sum()
    cov = np.zeros((3, 3))
    for v, t in zip(vol, tets):             # the second moment of a tetrahedron: V/20 (sum of v v' + s s')
        q = np.array(t) - centre
        cov += v / 20 * (q.T @ q + np.outer(q.sum(0), q.sum(0)))
    inert = (np.trace(cov) * np.eye(3) - cov) * (BOARD["mass"] / vol.sum())
    return out, centre, inert


def swaying(data: bytes, rig: dict) -> bytes:
    """The model hung as Bethesda hangs a shop sign: its one moving body moved onto a child node with every child of
    the root, a small fixed capsule (the fixing, out of sight inside what the sign hangs on) on the root, and a
    limited hinge tying the two. `rig`, in the model's space and game units: pivot, axis (the hinge line), hang (from
    the pivot down the sign), wall (from the sign into what it hangs on, where the fixing sits) and limits (degrees of
    turn about the axis, the sign's swing towards the wall left out)."""
    import numpy as np
    parts = _blocks(data)
    _, types, idx, strings, _, blocks, _ = parts
    n = _nif(data)
    mv = [b.block for b in bodies(data) if not b.held]
    if len(mv) != 1 or constraints(data):
        raise ValueError(f"a swaying copy needs one moving body and no constraint ({len(mv)} moving)")
    mb = mv[0]
    co = next(i for i, t in enumerate(n.types) if t == "bhkCollisionObject" and n.i32(n.offsets[i] + 6) == mb)
    if n.types[0] not in ("BSFadeNode", "NiNode") or n.i32(n.offsets[co]) != 0:
        raise ValueError("the moving body is not the root's")

    def tid(t):
        if t not in types:
            types.append(t)
        return types.index(t)

    node, cap, fbody, fco, hinge = range(len(blocks), len(blocks) + 5)
    root = blocks[0]
    ne = struct.unpack_from("<I", root, 4)[0]
    c_at = 4 + 4 + 4 * ne + 4 + 4 + 12 + 36 + 4
    k_at = c_at + 4
    nch = struct.unpack_from("<I", root, k_at)[0]
    kids = struct.unpack_from(f"<{nch}i", root, k_at + 4)
    struct.pack_into("<i", root, c_at, fco)
    blocks[0] = root[:k_at] + struct.pack("<Ii", 1, node) + root[k_at + 4 + 4 * nch:]
    strings.append(b"SwayDisc")
    nd = struct.pack("<iIiI", len(strings) - 1, 0, -1, 0x0008000E) + bytes(12)
    nd += struct.pack("<9ff", 1, 0, 0, 0, 1, 0, 0, 0, 1, 1.0) + struct.pack("<iI", co, nch)
    nd += struct.pack(f"<{nch}i", *kids) + struct.pack("<I", 0)
    struct.pack_into("<i", blocks[co], 0, node)
    # the fixing: the sign's own body made fixed over a small capsule, before the sign's body is changed
    fb = bytearray(blocks[mb])
    _fix(fb, 0)
    struct.pack_into("<i", fb, 0, cap)
    fb[TRANSLATION:TRANSLATION + 32] = bytes(28) + struct.pack("<f", 1.0)
    fb[CENTRE:CENTRE + 16] = bytes(16)
    struct.pack_into("<I", fb, NCON, 0)
    # the sign: its collision the convex hull of what is seen (a hung sign's body may not reach into the wall it hangs
    # on), its mass the board's, its centre and inertia those of that solid hull; the board's motion values; the hinge
    mbk = blocks[mb]
    sh = struct.unpack_from("<i", mbk, 0)[0]
    if n.types[sh] != "bhkConvexVerticesShape":
        raise ValueError(f"the moving body's shape is a {n.types[sh]}")
    hull, centre, inert = _seen_hull(data)
    blocks[sh] = blocks[sh][:4] + struct.pack("<f", HULL_RADIUS) + blocks[sh][8:32] + hull
    mbk[INERTIA:INERTIA + 48] = np.hstack([inert, np.zeros((3, 1))]).astype("<f4").tobytes()
    mbk[CENTRE:CENTRE + 16] = struct.pack("<4f", *centre, 0.0)
    for at, k in ((MASS, "mass"), (FRICTION, "friction"), (RESTITUTION, "restitution"), (PENETRATION, "penetration")):
        struct.pack_into("<f", mbk, at, BOARD[k])
    mbk[MOTION:MOTION + 4] = bytes(BOARD["motion"])
    if struct.unpack_from("<I", mbk, NCON)[0] != 0:
        raise ValueError("the moving body already lists a constraint")
    blocks[mb] = mbk[:NCON] + struct.pack("<Ii", 1, hinge) + mbk[NCON + 4:]
    piv, axis, hang, wall = (np.array(rig[k], float) for k in ("pivot", "axis", "hang", "wall"))
    r = rig.get("radius", 1.0)
    p1, p2 = (piv + wall * (r + 8)) / HAVOK, (piv + wall * (r + 11)) / HAVOK
    cp = struct.pack("<If", CAPSULE_MAT, r / HAVOK) + bytes(8) + struct.pack("<3ff3ff", *p1, r / HAVOK, *p2, r / HAVOK)
    fc = struct.pack("<iHi", 0, 0x81, fbody)
    # both frames in the root's space (the swinging node sits at the root), equal: the sign rests hanging straight
    frame = b"".join(struct.pack("<4f", *v, 0.0) for v in (axis, hang, np.cross(axis, hang), piv / HAVOK))
    lo, hi = np.radians(rig["limits"])
    hg = struct.pack("<Iiii", 2, mb, fbody, 1) + frame + frame + struct.pack("<3f", lo, hi, 0.01) + b"\x00"
    for blk, t in ((nd, "NiNode"), (cp, "bhkCapsuleShape"), (fb, "bhkRigidBody"), (fc, "bhkCollisionObject"),
                   (hg, "bhkLimitedHingeConstraint")):
        blocks.append(bytearray(blk))
        idx.append(tid(t))
    for i, t in enumerate(n.types):
        if t == "BSXFlags":
            struct.pack_into("<I", blocks[i], 4, BSX_HINGED)
    out = _join(*parts)
    if falls(out) or len(constraints(out)) != 1:
        raise ValueError("the swaying copy does not hold")
    return out


ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "newworld" / "sources" / "own" / "still_models.json"
FOLDER = "argonia-still"
SWAY_FOLDER = "argonia-sway"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
PREFIX = "argonia/still/"
SWAY_PREFIX = "argonia/sway/"


def _list() -> dict:
    return json.loads(LIST.read_text()) if LIST.exists() else {}


def models() -> list[str]:
    return _list().get("models", [])


def rigs() -> dict[str, dict]:
    """{held model: rig} for the models that also have a swaying copy (still_models.json "sway")."""
    return _list().get("sway", {})


def sway_bases() -> set[str]:
    """The bases of ours placed as the swaying copy instead of the still one (still_models.json "sway_bases")."""
    return set(_list().get("sway_bases", []))


def copy_path(model: str, root: Path | None = None, sway: bool = False) -> Path:
    folder, prefix = (SWAY_FOLDER, SWAY_PREFIX) if sway else (FOLDER, PREFIX)
    return Path(root or DERIVED) / folder / "meshes" / (prefix + model.replace("\\", "/").lower())


def hides() -> dict[str, list[str]]:
    """{held model: [shape names hidden in its copy]} (still_models.json "hide")."""
    return {m: v["shapes"] for m, v in _list().get("hide", {}).items()}


def hidden(data: bytes, names: list[str]) -> bytes:
    """The model with each named shape (a BSTriShape) hidden; ValueError when a name is not one of its shapes."""
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    want, seen = {n.encode() for n in names}, set()
    for i, t in enumerate(idx):
        if types[t] != "BSTriShape":
            continue
        blk = blocks[i]
        name, extra = struct.unpack_from("<iI", blk, 0)
        if name < 0 or strings[name] not in want:
            continue
        o = 8 + 4 * extra + 4   # name, extra data refs, controller, then the flags
        struct.pack_into("<I", blk, o, struct.unpack_from("<I", blk, o)[0] | 1)
        seen.add(strings[name])
    if seen != want:
        raise ValueError(f"no shape named {sorted(x.decode() for x in want - seen)}")
    return _join(head, types, idx, strings, groups, blocks, foot)


def hide_path(model: str, root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER / "meshes" / model.replace("\\", "/").lower()


def marks() -> dict[str, list[float]]:
    """{held model: [rot x, rot y, rot z, zoom]} for the models given an inventory marker (still_models.json "inv")."""
    return {m: v["marker"] for m, v in _list().get("inv", {}).items()}


def marker_of(data: bytes) -> tuple | None:
    """The root's BSInvMarker as (rot x, rot y, rot z, zoom), or None."""
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    root = blocks[0]
    n = struct.unpack_from("<I", root, 4)[0]
    for e in struct.unpack_from(f"<{n}i", root, 8):
        if e >= 0 and types[idx[e]] == "BSInvMarker":
            return struct.unpack_from("<3Hf", blocks[e], 4)
    return None


def marked(data: bytes, marker: list[float]) -> bytes:
    """The model with a BSInvMarker named INV on its root (none added when it already has one)."""
    if marker_of(data) is not None:
        return data
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    if b"INV" not in strings:
        strings.append(b"INV")
    if "BSInvMarker" not in types:
        types.append("BSInvMarker")
    blocks.append(bytearray(struct.pack("<i3Hf", strings.index(b"INV"), *map(int, marker[:3]), float(marker[3]))))
    idx.append(types.index("BSInvMarker"))
    root = blocks[0]
    n = struct.unpack_from("<I", root, 4)[0]
    blocks[0] = root[:4] + struct.pack("<I", n + 1) + root[8:8 + 4 * n] + struct.pack("<i", len(blocks) - 1) \
        + root[8 + 4 * n:]
    return _join(head, types, idx, strings, groups, blocks, foot)


def discs() -> dict[str, str]:
    """{held square water sheet: our round one's name beside the still copies} (still_models.json "disc")."""
    return _list().get("disc", {})


def disc(data: bytes) -> bytes:
    """A square water sheet with its points drawn in to a circle of the same width, each ring of squares a ring of the
    circle, and its water box drawn in to the square the circle holds; every other byte the held model's."""
    import math
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    for i, b in zip(idx, blocks):
        t = types[i & 0x7FFF]
        if t == "bhkBoxShape":              # half extents, after the material, the radius and eight unused bytes
            x, y = struct.unpack_from("<2f", b, 16)
            struct.pack_into("<2f", b, 16, x * math.sqrt(.5), y * math.sqrt(.5))
        if t != "BSTriShape":
            continue
        tris, verts = struct.unpack_from("<HH", b, 108)
        step = (struct.unpack_from("<I", b, 112)[0] - 6 * tris) // verts
        for o in range(116, 116 + verts * step, step):
            x, y = struct.unpack_from("<2f", b, o)
            r, d = max(abs(x), abs(y)), math.hypot(x, y)
            if d:
                struct.pack_into("<2f", b, o, x * r / d, y * r / d)
    return _join(head, types, idx, strings, groups, blocks, foot)


SQUARE = "water/water1024.nif"
SHEETS = Path(__file__).resolve().parents[2] / "newworld/sources/own/water_sheets.json"


def sheets() -> dict[str, list]:
    """{our shaped water's name beside the still copies: its outline, units about its own middle} (water_sheets.json)."""
    return {r["model"]: r["outline"] for r in json.loads(SHEETS.read_text())["sheets"]}


def sheet(data: bytes, outline: list) -> bytes:
    """A square water sheet with its points drawn in to an outline (counter-clockwise, seen whole from its middle, 0,0):
    its rim laid along the outline by length, each ring of squares the outline drawn smaller, and its water box the
    greatest of the outline's own proportions that stays inside it; every other byte the held model's."""
    import numpy as np
    P = np.asarray(outline, float)
    Q = np.roll(P, -1, 0)
    if (P[:, 0] * Q[:, 1] - P[:, 1] * Q[:, 0]).min() < 0:
        raise ValueError("the outline is not seen whole from its middle, or runs clockwise")
    run = np.concatenate([[0], np.cumsum(np.hypot(*(Q - P).T))])
    ring = np.vstack([P, P[:1]])

    def rim(x, y, r):       # how far round the square, from its south-east corner, is how far round the outline
        s = {0: y + r, 1: 3 * r - x, 2: 5 * r - y, 3: 7 * r + x}[0 if x == r and y < r else 1 if y == r and x > -r else 2 if x == -r and y > -r else 3]
        at = s / (8 * r) * run[-1]
        return np.interp(at, run, ring[:, 0]), np.interp(at, run, ring[:, 1])
    k = 1.0
    half = np.abs(P).max(0)
    while k > .05 and ((np.abs(_along(P, Q)) < half * k).all(1)).any():
        k -= .01
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    for i, b in zip(idx, blocks):
        t = types[i & 0x7FFF]
        if t == "bhkBoxShape":
            x, y = struct.unpack_from("<2f", b, 16)
            struct.pack_into("<2f", b, 16, x * half[0] * k / 512, y * half[1] * k / 512)
        if t != "BSTriShape":
            continue
        tris, verts = struct.unpack_from("<HH", b, 108)
        step = (struct.unpack_from("<I", b, 112)[0] - 6 * tris) // verts
        at = [struct.unpack_from("<2f", b, o) for o in range(116, 116 + verts * step, step)]
        full = max(max(abs(x), abs(y)) for x, y in at)
        for o, (x, y) in zip(range(116, 116 + verts * step, step), at):
            if r := max(abs(x), abs(y)):
                u, v = rim(x, y, r)
                struct.pack_into("<2f", b, o, u * r / full, v * r / full)
        struct.pack_into("<f", b, 84, float(np.hypot(*P.T).max()))      # the ball the game culls the shape by
    return _join(head, types, idx, strings, groups, blocks, foot)


def _along(P, Q):
    """The points of an outline's sides, eight a side."""
    import numpy as np
    return np.concatenate([P + (Q - P) * t for t in np.arange(8) / 8])


def _wanted() -> list[tuple[str, bool]]:
    return [(m, False) for m in models()] + [(m, True) for m in rigs()]


def build(root: Path | None = None) -> dict:
    """{held model (with ' sway' for a swaying copy): 'made' | 'kept' | 'missing'}: each still and swaying copy made
    from the held model as the game resolves it."""
    from tools.places.assets.resolve import default, norm
    r = default(); res = {}; rg = rigs()
    for m, sway in _wanted():
        name = m + (" sway" if sway else "")
        held = r.read(norm(m, "meshes"))
        if held is None:
            res[name] = "missing"; continue
        want = swaying(held, rg[m]) if sway else fixed(held); f = copy_path(m, root, sway)
        if f.exists() and f.read_bytes() == want:
            res[name] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[name] = "made"
    for m, to in discs().items():
        held = r.read(norm(m, "meshes"))
        if held is None:
            res[m + " disc"] = "missing"; continue
        want = disc(held); f = copy_path(to, root)
        if f.exists() and f.read_bytes() == want:
            res[m + " disc"] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[m + " disc"] = "made"
    for to, line in sheets().items():
        held = r.read(norm(SQUARE, "meshes"))
        if held is None:
            res[to] = "missing"; continue
        want = sheet(held, line); f = copy_path(to, root)
        if f.exists() and f.read_bytes() == want:
            res[to] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[to] = "made"
    for m, names in hides().items():
        name = m + " hide"
        held = r.read(norm(m, "meshes"))   # the archive's model, or this copy once made (hiding twice is the same)
        if held is None:
            res[name] = "missing"; continue
        want = hidden(held, names); f = hide_path(m, root)
        if f.exists() and f.read_bytes() == want:
            res[name] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[name] = "made"
    for m, mk in marks().items():
        name = m + " inv"
        held = r.read(norm(m, "meshes"))   # the mod's model, or this copy once made (marking twice is the same)
        if held is None:
            res[name] = "missing"; continue
        want = marked(held, mk); f = hide_path(m, root)
        if f.exists() and f.read_bytes() == want:
            res[name] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[name] = "made"
    return res


_ensured: dict = {}


def ensure() -> bool:
    """Build once per process when a still or swaying copy is asked for and missing (the asset resolvers call this,
    so the studio and the navmesh read the model the game places); True when it made something."""
    if _ensured.get("done"):
        return False
    _ensured["done"] = True
    if all(copy_path(m, sway=s).exists() for m, s in _wanted()) and all(hide_path(m).exists() for m in [*hides(), *marks()]) and all(copy_path(m).exists() for m in [*discs().values(), *sheets()]):
        return False
    try:
        return "made" in build().values()
    except Exception as e:   # no held model on this machine: nothing to copy
        print(f"still: {type(e).__name__}: {e}"[:300], file=sys.stderr)
        return False


def check(root: Path | None = None) -> list[str]:
    out = []
    for m, sway in _wanted():
        f = copy_path(m, root, sway)
        kind = "swaying" if sway else "still"
        if not f.exists():
            out.append(f"{m}: its {kind} copy is missing ({f})")
        elif falls(f.read_bytes()):
            out.append(f"{m}: its {kind} copy carries a falling body")
        elif sway and [c["type"] for c in constraints(f.read_bytes())] != ["bhkLimitedHingeConstraint"]:
            out.append(f"{m}: its swaying copy carries no hinge")
    for m, names in hides().items():
        f = hide_path(m, root)
        if not f.exists():
            out.append(f"{m}: its hidden-card copy is missing ({f})")
        elif hidden(f.read_bytes(), names) != f.read_bytes():
            out.append(f"{m}: its copy still shows {names}")
    out += [f"{m}: its round copy is missing ({copy_path(to, root)})" for m, to in discs().items() if not copy_path(to, root).exists()]
    out += [f"{to}: its shaped sheet is missing ({copy_path(to, root)})" for to in sheets() if not copy_path(to, root).exists()]
    for m in marks():
        f = hide_path(m, root)
        if not f.exists():
            out.append(f"{m}: its marked copy is missing ({f})")
        elif marker_of(f.read_bytes()) is None:
            out.append(f"{m}: its copy carries no inventory marker")
    return out


def measure() -> list[str]:
    """Each base of ours of a kind placed to stay whose placed model falls: '<edid> <model>'."""
    from tools.places import own_bases
    from tools.places.draft import falls as place_falls
    return [f"{r['edid']} {r['model']}" for r in own_bases.own_rows()
            if r["type"] in place_falls.STAYS and r.get("model") and place_falls.moving(r["model"])]


def restage_hint(m: str) -> str:
    """For a held model the build could not read: the staged row the stack's record says holds it, to restage (the
    mod pack's cut or a lost file took it from disk), or that no staged row holds it."""
    from tools.places.assets.resolve import default, norm
    r = default()
    mod = r.loose.get(norm(m, "meshes"))
    return f"restage {mod}: python3 infra/gpu-box/stack.py stage --again {mod}" \
        if mod else "no staged row holds it"


def main(argv: list[str]) -> int:
    verb = argv[0] if argv else "check"
    if verb == "build":
        res = build()
        for k, v in res.items():
            print(f"{v:7} {k}" + (f"  ({restage_hint(k.split(' ')[0])})" if v == "missing" else ""))
        return 1 if "missing" in res.values() else 0
    got = check() if verb == "check" else measure() if verb == "measure" else [f"unknown verb {verb}"]
    for x in got:
        print("FAULT", x)
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
