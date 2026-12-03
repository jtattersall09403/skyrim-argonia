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

The still copies: a static of ours over a held model whose body falls places `argonia/still/<held path>` instead
(newworld/sources/own/still_models.json lists the held models; tools/places/own_bases.py `still_model`). Each copy is
the player's own held model with its bodies fixed, so it is a derived file (decision 0014), made on the machine under
`<derived>/argonia-still/meshes/argonia/still/` (`ARGONIA_DERIVED`, default ~/.argonia/derived), never committed;
places_deploy.sh sends it to the play machine, where stack.ps1 lays ours/derived-NewWorld/argonia-still over every
mod. The asset resolvers make a missing copy on first ask.

  python -m tools.newart.still build      make every still copy that is missing or not the held model's fixed copy
  python -m tools.newart.still check      each copy present and still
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


def falls(data: bytes) -> list[Body]:
    """The bodies that drop when the cell loads: moving, and not tied by a constraint to a fixed body."""
    n = _nif(data)
    bs = bodies(data)
    tied = any(t.endswith("Constraint") for t in n.types) and any(b.held for b in bs)
    return [] if tied else [b for b in bs if not b.held]


def fixed(data: bytes) -> bytes:
    """Every body fixed on the static layer, weightless, as Bethesda's statics carry theirs; the model's BSXFlags no
    longer says Dynamic. The shapes, the nodes and every byte else are the held model's."""
    n = _nif(data)
    b = bytearray(data)
    for i, t in enumerate(n.types):
        o = n.offsets[i]
        if t in BODIES:
            b[o + LAYER] = b[o + LAYER2] = STATIC_LAYER
            b[o + INERTIA:o + INERTIA + 48] = bytes(48)
            struct.pack_into("<f", b, o + MASS, 0.0)
            b[o + MOTION], b[o + SOLVER], b[o + QUALITY] = FIXED, SOLVER_OFF, QUAL_FIXED
        elif t == "BSXFlags":
            v = struct.unpack_from("<I", b, o + 4)[0]
            struct.pack_into("<I", b, o + 4, v & ~BSX_DYNAMIC)
    out = bytes(b)
    if falls(out):
        raise ValueError("a body still moves after fixing")
    return out


ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "newworld" / "sources" / "own" / "still_models.json"
FOLDER = "argonia-still"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
PREFIX = "argonia/still/"


def models() -> list[str]:
    return json.loads(LIST.read_text())["models"] if LIST.exists() else []


def copy_path(model: str, root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER / "meshes" / (PREFIX + model.replace("\\", "/").lower())


def build(root: Path | None = None) -> dict:
    """{held model: 'made' | 'kept' | 'missing'}: each still copy made from the held model as the game resolves it."""
    from tools.places.assets.resolve import default, norm
    r = default(); res = {}
    for m in models():
        held = r.read(norm(m, "meshes"))
        if held is None:
            res[m] = "missing"; continue
        want = fixed(held); f = copy_path(m, root)
        if f.exists() and f.read_bytes() == want:
            res[m] = "kept"; continue
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(want); os.replace(tmp, f)
        res[m] = "made"
    return res


_ensured: dict = {}


def ensure() -> bool:
    """Build once per process when a still copy is asked for and missing (the asset resolvers call this, so the studio
    and the navmesh read the model the game places); True when it made something."""
    if _ensured.get("done"):
        return False
    _ensured["done"] = True
    if all(copy_path(m).exists() for m in models()):
        return False
    try:
        return "made" in build().values()
    except Exception as e:   # no held model on this machine: nothing to copy
        print(f"still: {type(e).__name__}: {e}"[:300], file=sys.stderr)
        return False


def check(root: Path | None = None) -> list[str]:
    out = []
    for m in models():
        f = copy_path(m, root)
        if not f.exists():
            out.append(f"{m}: its still copy is missing ({f})")
        elif falls(f.read_bytes()):
            out.append(f"{m}: its still copy still carries a falling body")
    return out


def measure() -> list[str]:
    """Each base of ours of a kind placed to stay whose placed model falls: '<edid> <model>'."""
    from tools.places import own_bases
    from tools.places.draft import falls as place_falls
    return [f"{r['edid']} {r['model']}" for r in own_bases.own_rows()
            if r["type"] in place_falls.STAYS and r.get("model") and place_falls.moving(r["model"])]


def main(argv: list[str]) -> int:
    verb = argv[0] if argv else "check"
    if verb == "build":
        res = build()
        for k, v in res.items():
            print(f"{v:7} {k}")
        return 1 if "missing" in res.values() else 0
    got = check() if verb == "check" else measure() if verb == "measure" else [f"unknown verb {verb}"]
    for x in got:
        print("FAULT", x)
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
