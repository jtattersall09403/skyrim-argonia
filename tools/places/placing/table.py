"""The shape table a room's builder furnishes with (words.json's pieces), written for the city kit's repository:

    python -m tools.places.placing table <out.json>

Each piece is measured from its real triangles and said in plan outlines only: no triangle, no picture and nothing of a
game record beyond the form key it is asked for by. A builder composes and tests with the outlines; where a thing comes to
stand is worked out again here from the real shape (furnish.py).

Metres and degrees. A piece's frame is its own: x and y about its own origin, z up from its lowest point.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

VERSION = 1
CUTS = (0.0, 0.05, 0.3, 0.6, 0.9, 1.3, 1.9, 9.0)     # the heights a piece's outline is read between
OUT = 0.012          # an outline is drawn this much outside the shape, never inside it
SMALL = 0.0004       # a splinter of an outline
STAND = 0.36         # from a piece's edge to the middle of whoever stands at it
REACH = 1.95         # nobody sets a thing on a top above this


def words() -> dict:
    here = Path(__file__).parent
    return {**json.loads((here / "words_dressing.json").read_text()), **json.loads((here / "words.json").read_text())["pieces"]}


def fine(palette: str, kind: str = "", people: str = "", wealth: int = 2) -> dict:
    """{word: the base it stands as} in a room of this palette and kind (words.json `fine`), and the make of each dressing piece
    (words_dressing.json `makes`): the household's own people's, or the patched one where a house of no people of its own is poor."""
    f = json.loads((Path(__file__).parent / "words.json").read_text())["fine"]
    of = people or ("poor" if wealth <= 1 else "")
    out = {w: r["makes"].get(of, r["base"]) for w, r in words().items() if "makes" in r}
    return {**out, **(f["pieces"] if palette not in f["never"] and (palette in f["palettes"] or kind in f["kinds"]) else {})}


def reach(tris: np.ndarray, lo: float, hi: float) -> list:
    """The corners of what lies between two heights: how far it truly reaches any way, for put.py alone."""
    from shapely import MultiPoint, convex_hull

    from .assets import _clip
    got = _clip(tris, 2, lo, hi)
    g = convex_hull(MultiPoint(np.concatenate(got)[:, :2])) if got else None
    return [np.asarray(g.exterior.coords)[:-1].tolist()] if g is not None and g.geom_type == "Polygon" else []


def outlines(tris: np.ndarray, lo: float, hi: float) -> list:
    """The plan outlines of what of the shape lies between two heights, drawn outward."""
    from shapely.geometry import Polygon

    from .assets import _clip, _joined, _parts
    g = _joined(_clip(tris, 2, lo, hi), grow=OUT, fill=True, grown=True)
    out = []
    for p in _parts(g):
        q, tol = Polygon(p.exterior).simplify(OUT / 2), OUT
        while len(q.exterior.coords) > 25:       # a ragged edge is drawn a little further out, with fewer corners
            q, tol = Polygon(Polygon(p.exterior).buffer(tol, join_style="mitre").simplify(tol).exterior), tol * 1.5
        if q.area > SMALL:
            out.append([[round(float(x), 3), round(float(y), 3)] for x, y in list(q.exterior.coords)[:-1]])
    return out


def _tops(b) -> list:
    from shapely.geometry import box
    from shapely.ops import unary_union

    from .body import GRID
    out = []
    big = max((t.area for t in b.tops), default=0)
    for t in b.tops:
        if t.area < max(0.04, 0.5 * big) or t.z - b.lo[2] > REACH:
            continue
        g = unary_union([box(x - GRID / 2 - 1e-4, y - GRID / 2 - 1e-4, x + GRID / 2 + 1e-4, y + GRID / 2 + 1e-4) for x, y in t.pts]).simplify(0.02)
        p = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        out.append(dict(z=round(float(t.z - b.lo[2]), 3), outline=[[round(float(x), 3), round(float(y), 3)] for x, y in list(p.exterior.coords)[:-1]],
                        head=None))
    for a, c in zip(out, out[1:]):
        a["head"] = round(c["z"] - a["z"] - 0.04, 2)
    return [t for t in out if t["head"] is None or t["head"] > 0.09]


def _entry_spots(model, use_space, lo, hi) -> list:
    """Where a person must have room to get onto it: beside each of its own markers, as the room's judge reads it (use_space.entries)."""
    from .body import SIDES
    out = []
    for (x, y, _z, h, kind, bits) in use_space.markers(model):
        c, s = math.cos(h), math.sin(h)
        for bit, (ax, ay) in use_space.SIDES.items():
            if kind not in (use_space.SIT, use_space.SLEEP) or not bits & bit:
                continue
            way = (ax * c + ay * s, -ax * s + ay * c)
            side = max(SIDES, key=lambda k: SIDES[k][0] * way[0] + SIDES[k][1] * way[1])
            v, out_by = np.array(SIDES[side]), (2 + use_space.STAND / 2) / 70
            edge = (hi if v.sum() > 0 else -lo)[:2] @ np.abs(v) + out_by
            at = v * edge + np.array([x, y]) / 70 * (1 - np.abs(v))
            out.append(dict(side=side, stand=[round(float(q), 3) for q in at]))
    return out


def _over(tris: np.ndarray, P: np.ndarray) -> np.ndarray:
    """The height of the highest surface over each spot, nan where there is none."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(d) > 1e-9
    a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    out = np.full(len(P), np.nan)
    for i, (x, y) in enumerate(P):
        u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
        v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
        on = (u >= 0) & (v >= 0) & (u + v <= 1)
        if on.any():
            out[i] = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[on].max()
    return out


def _used(tris: np.ndarray, lo, hi, kind: str, marks: list, use_space) -> dict:
    """Where people lie or sit on it: the surface's height and extent, each one's spot, and the head's end or the way they look."""
    from scipy.ndimage import label

    from .body import SIDES
    marks = [m for m in marks if m[4] == (use_space.SLEEP if kind == "bed" else use_space.SIT)]
    if not marks:
        return {}
    way = np.array([math.sin(marks[0][3]), math.cos(marks[0][3])])
    side = max(SIDES, key=lambda k: np.dot(SIDES[k], -way if kind == "bed" else way))
    at = [[round(float(m[0]) / 70, 3), round(float(m[1]) / 70, 3)] for m in marks]
    r = 0.25 if kind == "bed" else 0.08
    near = np.array([[x + i, y + j] for x, y in at for i in np.linspace(-r, r, 5) for j in np.linspace(-r, r, 5)])
    z = float(np.nanmedian(_over(tris, near)))
    out = dict(z=round(z, 2), at=at)
    if kind == "seat":
        return {**out, "faces": side}
    step = 0.03
    xs, ys = np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)
    h = _over(tris, np.array([[x, y] for x in xs for y in ys])).reshape(len(xs), len(ys))
    lab, _n = label(np.abs(h - z) < 0.11)
    mid = lab[np.abs(xs - at[0][0]).argmin(), np.abs(ys - at[0][1]).argmin()]
    of = lab == mid
    wide, long_ = np.median(of.sum(0)[of.any(0)]) * step, np.median(of.sum(1)[of.any(1)]) * step
    return {**out, "head": side, "size": [round(float(wide), 2), round(float(long_), 2)]}


def row(word: str, said: dict, exact: bool = False) -> dict:
    """A piece's row of the table; `exact`: for put.py alone, from the last time it was measured (kept.py)."""
    from tools.places.ware import key_of

    from .kept import kept
    if not exact:
        return _row(word, said, exact)
    base = key_of(said["base"][5:]) if said["base"].startswith("ware:") else said["base"]
    import inspect

    from .run import _entries, sees
    return kept("row", base, (word, sorted((k, repr(v)) for k, v in said.items()), inspect.getsource(_entries), inspect.getsource(sees)), ("table.py", "body.py", "geom.py", "assets.py", "../use_space.py", "../layout.py"), lambda: _row(word, said, exact))


def lidded(words: str) -> bool:
    """Whether a container's own words say it is a chest with a lid, as its proof reads them (use_space); one of drawers has none."""
    from tools.places import use_space
    return bool(re.search(use_space.LID_WORDS, words, re.I)) and not re.search("drawers", words, re.I)


def _row(word: str, said: dict, exact: bool = False) -> dict:
    from tools.places import use_space
    from tools.places.ware import key_of

    from .body import SIDES, Body
    from .run import _entries, sees
    base = said["base"]
    m, b = Body.of(key_of(base[5:]) if base.startswith("ware:") else base, said.get("tip"))
    tris = b.tris - [0, 0, b.lo[2]]
    lo, hi = b.lo, b.hi
    layers = []
    for z0, z1 in zip(CUTS, CUTS[1:]):
        got = (reach if exact else outlines)(tris, z0, z1)
        z1 = min(z1, float(hi[2] - lo[2]))
        if not got:
            continue
        if layers and layers[-1]["outlines"] == got:
            layers[-1]["z"][1] = round(z1, 3)
        else:
            layers.append(dict(z=[round(z0, 3), round(z1, 3)], outlines=got))
    ways = _entries(m.get("model"), use_space)
    if said["kind"] == "seat" and (looks := sees(m.get("model"), use_space)):
        said = {**said, "front": looks}
    front = said.get("front") or (ways[0] if ways else "-y")

    def stand(side):
        v = np.array(SIDES[side])
        mid = (lo[:2] + hi[:2]) / 2
        reach = (hi[:2] - lo[:2]) / 2 @ np.abs(v)
        return [round(float(q), 3) for q in mid + v * (reach + STAND)]
    out = dict(form=base, kind=said["kind"], suits=said["for"], size=[round(float(v), 3) for v in hi - lo],
               middle=[round(float(v), 3) for v in (lo[:2] + hi[:2]) / 2], front=front, layers=layers,
               tops=_tops(b) if said["kind"] in ("table", "shelf", "container") or word == "wall shelf" or said.get("holds") else [])
    if said["kind"] in ("bed", "seat"):      # got onto from any one of these sides
        out["enter"] = _entry_spots(m.get("model"), use_space, lo, hi) or [dict(side=front, stand=stand(front))]
        if used := _used(tris, lo, hi, said["kind"], use_space.markers(m.get("model")), use_space):
            out["lie" if said["kind"] == "bed" else "sit"] = {**used, **({"bedding": said["bedding"]} if "bedding" in said else {})}
    elif said["kind"] in ("table", "station", "container", "shelf", "hearth"):
        out["use"] = [dict(side=front, stand=stand(front))]
    for k in ("culture", "wealth", "open", "foot"):
        if k in said:
            out[k] = said[k]
    if said.get("light"):
        out["light"] = True
    if lidded(f"{word} {base} {m.get('edid')} {m.get('model')}"):     # the lid swings up over the chest: nothing stands or hangs there
        out["lid"] = round(float(min(hi[:2] - lo[:2])), 2)
    if b.moving:
        out["moves"] = True
    out["digest"] = hashlib.sha1(np.round(np.asarray(b.tris, float), 3).tobytes()).hexdigest()[:12]
    return out


def bears(rows: dict) -> None:
    """Each table's `bears`: the pieces every foot of which finds its top. A rail or a dip under one foot is not seen in outlines."""
    from tools.places.ware import key_of

    from .body import Body, Posed
    from .space import Space
    bodies = {w: Body.of(key_of(r["form"][5:]) if r["form"].startswith("ware:") else r["form"])[1] for w, r in rows.items()}
    for w, r in rows.items():
        if r["kind"] != "table" or not r["tops"]:
            continue
        top = Posed(bodies[w], [0, 0, 0], 0, w)
        z, mid = float(top.box()[1][2]), np.array(r["middle"])
        r["bears"] = [v for v, q in rows.items() if q["kind"] in ("station", "small", "store", "container") and max(q["size"][:2]) < 1.2 and q["size"][2] < 0.8
                      and Space.rest(_Bare(), Posed(bodies[v], [*(mid - q["middle"]), z], 0, v), z, top, 0.12, 0.3)[0] is not None]


class _Bare:
    """Space's own bearing test, with nothing there but the table."""

    fall = 0

    def __getattr__(self, k):
        from .space import Space
        return getattr(Space, k).__get__(self)


def lies() -> dict:
    """{a kind of goods: where a builder may put it}"""
    kinds = json.loads((Path(__file__).parent / "goods.json").read_text())["kinds"]
    return {k: [q for q, of in (("top", ("boards", "top", "counter")), ("floor", ("floor",)), ("wall", ("wall",))) if set(of) & set(v)] for k, v in kinds.items()}


def kept(word: str, said: dict) -> dict:
    """The word's row, measured again only when what is said of it, its shape or this code changed."""
    from tools.places.ware import key_of

    from .assets import root
    from .body import Body
    base = said["base"]
    _m, b = Body.of(key_of(base[5:]) if base.startswith("ware:") else base, said.get("tip"))
    code = "".join((Path(__file__).parent / n).read_text() for n in ("table.py", "body.py"))
    f = root().parent.parent / "table" / (hashlib.sha1(json.dumps([word, said, code]).encode() + np.asarray(b.tris).tobytes()).hexdigest() + ".json")
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(row(word, said)))
    return json.loads(f.read_text())


def build(path: Path | None = None) -> dict:
    rows = {w: kept(w, s) for w, s in words().items()}
    bears(rows)
    d = dict(version=VERSION, units="metres; a piece's own frame, z from its lowest point; sides are its own axes",
             digest=hashlib.sha1(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:12], goods=lies(), pieces=rows)
    if path:
        lines = ",\n".join(f"  {json.dumps(w)}: {json.dumps(r, separators=(',', ':'))}" for w, r in rows.items())
        head = json.dumps({k: v for k, v in d.items() if k != "pieces"})[1:-1]
        Path(path).write_text("{" + head + ',\n "pieces": {\n' + lines + "\n }}\n")
    return d
