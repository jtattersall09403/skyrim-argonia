"""Nothing a place sets to stay put falls when its cell loads.

How the game treats a moving body (tools/newart/still.py reads them), measured on Bethesda's own placing: Skyrim.esm
places 11,817 references of statics, moveable statics, activators, containers and lights over models whose body moves (a hook on a
wall, a candle lantern, a skull on a shelf), nearly nine in ten without Don't Havok Settle, and they stay where placed until
something strikes them; King of the Murkmire's torchbug lantern, hung 147 times in Helstrom without the flag, was seen
hanging in game. A lone moving body sleeps at cell load. What drops is a moving body placed inside another moving
body: the two push apart as the cell loads, as the woven trade discs did, each hung back to back with its twin in one
box. A body on a layer of fixed things (static, animstatic, trees, terrain) does not collide with another there.

A place's fault, then: a ref of a kind set to stay (STAYS) whose model carries a free moving body, its collision (the mesh's
own extent and Havok's shell round it, scaled and turned) inside another placed ref's box whose model carries one too, a loose thing's among
them. Loose things alone (MISC, ingredients, weapons) lie where placed and are not judged; whether they rest on
something is the floater check's (`obvious`). `draft check` judges each space;
`python -m tools.places.draft.falls` counts every place.

The cure is the still copy (tools/newart/still.py): a static of ours over the held model with every body fixed
(newworld/sources/own/still_models.json, tools/places/own_bases.py `still_model`); another plugin's base
so placed is listed under the file's `replaces`, and the build sets a pack static of ours over its still copy in
every ref of it (own_bases `STILL_REPLACES`).
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

STAYS = {"STAT", "MSTT", "FURN", "CONT", "DOOR", "LIGH", "FLOR", "TREE"}
FALLS = "carries a moving body inside another moving piece's; the two push apart and drop at cell load"
HAVOK = 69.99        # game units to a Havok unit
CONVEX = {"bhkConvexVerticesShape", "bhkBoxShape", "bhkSphereShape", "bhkCapsuleShape", "bhkCylinderShape"}
TOUCH = 0.5          # how far two shells must sink into one another, in game units, to push apart
_memo: dict[str, list] = {}
_shell: dict[str, float] = {}


def _reader():
    from tools.places.assets.resolve import default, norm
    r = default()
    return lambda model: r.read(norm(model, "meshes"))


def moving(model: str, read=None) -> list:
    """The model's free moving bodies ([] when every body is held, the model is unread, or not of the SE layout)."""
    if model not in _memo:
        from tools.newart import still
        data = (read or _reader())(model)
        try:
            _memo[model] = still.falls(data) if data else []
            _shell[model] = shell(data) if _memo[model] else 0.0
        except (ValueError, IndexError, KeyError, AttributeError):
            _memo[model] = []
    return _memo[model]


def shell(data: bytes) -> float:
    """The widest convex radius of the model's collision shapes, in game units: Havok wraps each convex shape in a
    shell this thick (the woven disc's 0.05, 3.5 units), so two bodies whose meshes only touch sink into one another."""
    from tools.newart import still
    n = still._nif(data)
    return max([n.f(n.offsets[i] + 4) * HAVOK for i, t in enumerate(n.types) if t in CONVEX] or [0.0])


def _box(r: dict, b: dict):
    """(centre, axes, half sizes) of a ref's model box in the world, or None."""
    from tools.places import xform
    from tools.places.seat import model_bounds
    bb = b.get("bounds_override") or model_bounds(b)
    if not bb:
        return None
    s = float(r.get("scale") or 1.0)
    m = xform.rotation(r.get("rot") or [0.0, 0.0, 0.0])
    c = [(bb[0][i] + bb[1][i]) / 2 * s for i in range(3)]
    centre = [r["pos"][i] + sum(m[i][j] * c[j] for j in range(3)) for i in range(3)]
    axes = [[m[0][j], m[1][j], m[2][j]] for j in range(3)]
    pad = _shell.get(b.get("model"), 0.0) - TOUCH / 2
    half = [((bb[1][i] - bb[0][i]) / 2 + pad) * s for i in range(3)]
    return centre, axes, half


def overlap(a, b) -> bool:
    """Two turned boxes intersect (separating axes: each box's three and their nine cross products)."""
    def dot(u, v):
        return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]

    def cross(u, v):
        return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    d = [b[0][i] - a[0][i] for i in range(3)]
    for ax in a[1] + b[1] + [cross(u, v) for u in a[1] for v in b[1]]:
        if dot(ax, ax) < 1e-9:
            continue
        ra = sum(h * abs(dot(u, ax)) for u, h in zip(a[1], a[2]))
        rb = sum(h * abs(dot(u, ax)) for u, h in zip(b[1], b[2]))
        if abs(dot(d, ax)) > ra + rb:
            return False
    return True


def faults(refs: list[dict], bases: dict, read=None, judged=None) -> list[str]:
    """Each ref set to stay whose moving body is placed inside another moving piece. `judged`: the refs to report
    (default every ref); every ref with a moving body is a piece one could be inside."""
    from tools.places.own_bases import STILL_REPLACES
    movers = []
    for r in refs:
        b = bases.get(STILL_REPLACES.get(r.get("base"), r.get("base"))) or {}   # judged as the build places it
        if r.get("removed") or not b.get("model") or "pos" not in r or not moving(b["model"], read):
            continue
        box = _box(r, b)
        if box:
            movers.append((r, b, box))
    out = []
    for r, b, box in movers:
        if b.get("type") not in STAYS or (judged is not None and r["id"] not in judged):
            continue
        reach = sum(box[2])
        hit = next((o for o, ob, obox in movers if o is not r and sum(abs(box[0][i] - obox[0][i]) for i in range(3))
                    <= 2 * (reach + sum(obox[2])) and overlap(box, obox)), None)
        if hit:
            out.append(f"{r['id']} ({b.get('edid')}, {b['type']}, {b['model']}) {FALLS} ({hit['id']})")
    return out


def bases_of(refs: list[dict]) -> dict:
    from tools.places import own_bases
    from tools.places.draft import io
    keys = {r["base"] for r in refs if r.get("base")}
    keys |= {own_bases.STILL_REPLACES[k] for k in keys if k in own_bases.STILL_REPLACES}
    bases = io.catalogue_bases(keys)
    bases.update({b["key"]: b for b in own_bases.own_rows() if b["key"] in keys})
    return bases


def place_refs(pdir: Path) -> list[dict]:
    from tools.places.draft import io
    return [r for f in sorted((pdir / "spaces").glob("*/refs.jsonl")) for r in io.read_jsonl(f)]


def tally(places: Path | None = None) -> dict[str, Counter]:
    """{place: Counter(model -> placed refs that fall)} over every place's every space (a space's refs judged
    against that space's own)."""
    from tools.places.draft import io
    places = places or io.PLACES
    out = {}
    for pdir in sorted(p for p in places.iterdir() if (p / "place.json").exists()):
        c = Counter()
        for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
            refs = io.read_jsonl(f)
            for x in faults(refs, bases_of(refs)):
                c[x.split(" (", 1)[1].split(") ", 1)[0]] += 1
        out[pdir.name] = c
    return out


def main(argv: list[str]) -> int:
    t = tally()
    for place, c in t.items():
        print(f"{place:32} {sum(c.values())}")
        for k, n in c.most_common():
            print(f"    {n:4}  {k}")
    return 1 if any(t.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
