"""The assembly library: every arrangement a maker composed, read whole from its source interior (CONTRACT.md,
"The assembly library").

    python -m tools.places.placing.assemblies build [--cells A,B] [--limit N] [--workers N]
    python -m tools.places.placing.assemblies prove        the round trip over every row, counted by class
    python -m tools.places.placing.assemblies like <base key> [kind]
    python -m tools.places.placing.assemblies show <id>

An arrangement is one anchor (a floor-standing piece with something on it or at it) and its members, each with its
full transform in its parent's frame and the scale it stood at, so a cup on a plate on a table is a chain of three.
What holds what is read from the asset records, never from boxes:

- on / in: the member's lowest points lie in the outline of one of the parent's surfaces (assets' `tops`), at that
  surface's height; `in` where the surface is the floor of a vessel. Where no surface of a record takes it but it
  stands over a piece and off the room's floor, it is given to that piece with low confidence.
- at: a floor-standing piece within AT_REACH of a bigger anchor's plan (the two real plan outlines), by the
  anchor's nearest side; a flat thing under an anchor (a rug) is at it too.
- hung / wall: a base made for a wall (settle.on_wall) or that hangs by its kind (classify.hanging), standing on
  nothing, over or behind the anchor; a pot over its fire. Never read as standing on the floor.

`local` is the truth; the relation and its measures are how to adapt it (instance with `swap`). Every row is rebuilt
from itself and compared with its source refs, and again after the whole is turned 37 degrees and moved; a row is
offered only when every member comes back within 1 cm and half a degree.

The build also writes the makers' usage of each base (usage.json: how often seen, which side they back to a wall,
which ways they lay it), which the asset library lays over a model's own sides. Lengths are metres; a turn is as
assets.rotation reads it. Ids are sha1(cell + anchor ref id): the order of reading never names anything.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from tools.places.placing import assets

ASSEMBLIES_VERSION = 1
UNITS = assets.UNITS
ROOT = Path(__file__).resolve().parents[3]
MAIN = Path(str(ROOT).split("/.claude/worktrees/")[0])
BUNDLES = next((p for p in (ROOT / "out/places/bundles", MAIN / "out/places/bundles") if p.exists()),
               ROOT / "out/places/bundles")
SKIP_KINDS = ("marker", "actor", "sound", "door")
SHELL = re.compile(r"wall|floor|interior|shell|ceiling|roof|corner|platform|plank|hut|house|room|cave|hall|stair|"
                   r"corridor|tunnel|pillar|column|beam|door|window|rubble|rock|cliff|dirt|mound", re.I)
FLAT = 0.06           # a thing lower than this and wider than FLAT_AREA (a rug, a pelt; never a plate) bears nothing:
FLAT_AREA = 0.5       # what stands over it stands on the floor
ON_UNDER, ON_OVER = 0.05, 0.04   # a member's foot this far under or over a surface still stands on it
AT_REACH = 0.9        # a floor piece this near an anchor's plan is drawn up to it
OFF_FLOOR = 0.12      # a thing this far over the room's floor with nothing of a record under it is held by something
POS_TOL, TURN_TOL = 0.01, 0.5
PROOF_TURN, PROOF_MOVE = 37.0, (3.2, -1.7, 0.4)
COOK = re.compile(r"pot\b|pot\d|cookingpot|cooking|cauldron|kettle|spit|pan\b|skillet", re.I)
FIRE = re.compile(r"fire|hearth|brazier|firepit|fire_?pit|tripod|spit|cookstand|potstand|stand", re.I)
ROLES = (("light", r"candle|lantern|lamp|torch|sconce|brazier"),
         ("setting", r"plate|cup\b|cup\d|goblet|tankard|flagon|bowl|fork|knife|spoon|mug|jug|pitcher|platter|bottle"),
         ("soft", r"rug|pelt|fur\b|cushion|pillow|blanket|cloth|linen|mat\b|bedroll|hide"))
KIND_WORDS = (("hearth", r"hearth|fireplace|firepit|cookingspit|cookpot"), ("counter", r"counter|^bar|barcounter"),
              ("shelf", r"shelf|shelves|bookcase|bookshelf|cupboard|wardrobe|dresser|cabinet|rack"),
              ("work", r"anvil|forge|workbench|grindstone|smelter|tanning|alchemy|enchant|loom|churn"),
              ("store", r"chest|barrel|crate|sack|trunk|basket"), ("altar", r"altar|shrine"),
              ("table", r"table|desk|bench"))


def root() -> Path:
    base = os.environ.get("PLACING_CACHE") or Path.home() / ".argonia/cache/placing"
    return Path(base) / "assemblies" / f"v{ASSEMBLIES_VERSION}"


def _sha(*parts) -> str:
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
        h.update(b"\0")
    return h.hexdigest()


def aid_of(cell: str, anchor_ref: str) -> str:
    return _sha(cell, anchor_ref)[:12]


# ---------- a model as the assemblies read it ----------
_MODELS: dict = {}
_SHELL_TRIS: dict = {}


def _model(model: str | None) -> dict | None:
    """A model's record with its hull's corners (every reach of it in any pose is read from these); None when it
    cannot be measured. A model no layout is offered (a weapon on a table) is measured all the same: it stood there."""
    if not model:
        return None
    k = model.lower()
    if k not in _MODELS:
        got = None
        try:
            key = (assets._index().get("keys") or {}).get(k)
            if not key or not (assets.root() / "models" / f"{key}.json").exists():
                key = assets.build_model(k)["key"]
            if key:
                rec = assets.model(key)
                V = np.unique(np.round(rec.render().reshape(-1, 3), 4), axis=0)
                H = V
                if len(V) > 8:
                    try:
                        from scipy.spatial import ConvexHull
                        H = V[ConvexHull(V).vertices]
                    except Exception:  # noqa: BLE001 - a flat or thin mesh has no solid hull: its own corners serve
                        H = V if len(V) <= 4000 else V[np.linspace(0, len(V) - 1, 4000).astype(int)]
                got = {"key": key, "rec": rec, "H": H, "tops": None}
        except Exception:  # noqa: BLE001 - one unreadable model leaves its refs out, counted
            got = None
        _MODELS[k] = got
    return _MODELS[k]


def _tops(m: dict) -> list:
    """The record's surfaces as prepared outlines, grown 2 cm (a foot on the very edge stands on it)."""
    if m["tops"] is None:
        m["tops"] = [(t, assets.polygon(t["outline"]).buffer(0.02)) for t in m["rec"].tops]
    return m["tops"]


def _shell_tris(model: str) -> np.ndarray | None:
    k = model.lower()
    if k not in _SHELL_TRIS:
        from tools.places.look import outline
        t = outline.model_tris(k)
        if len(_SHELL_TRIS) > 600:
            _SHELL_TRIS.clear()
        _SHELL_TRIS[k] = None if t is None or not len(t) else (np.asarray(t, np.float32) / UNITS)
    return _SHELL_TRIS[k]


# ---------- a cell's pieces ----------
def _piece(r: dict, b: dict) -> dict | None:
    from tools.places import xform
    rot = [float(v) for v in (r.get("rot") or [0, 0, 0])]
    sc = float(r.get("scale") or 1.0)
    R = np.asarray(xform.rotation(rot), float)
    pos = np.asarray(r["pos"], float) / UNITS
    ed = b.get("edid") or ""
    return {"id": r["id"], "base": r["base"], "edid": ed, "kind": b.get("kind"), "model": (b.get("model") or "").lower(),
            "name": b.get("name"), "pos": pos, "R": R, "scale": sc, "upright": abs(R[2, 2] - 1.0) < 1e-4}


def _is_shell(p: dict, size, lo=None, hi=None) -> bool:
    if p["kind"] in ("building", "rock"):
        return True
    if max(size[0], size[1]) > 4.5 or size[2] > 3.4:
        return True
    if p["kind"] in ("static", "other") and SHELL.search(p["edid"]):
        from tools.places import classify, settle
        q = {"edid": p["edid"], "model": p["model"], "name": p.get("name"), "lo": lo, "hi": hi}
        return not (settle.on_wall(q) or classify.hanging(q))     # a wall sconce is named for the wall it hangs on
    return False


def _world(p: dict, P) -> np.ndarray:
    return (np.asarray(P, float) * p["scale"]) @ p["R"].T + p["pos"]


def _local(p: dict, W) -> np.ndarray:
    """World points in p's model frame."""
    return ((np.asarray(W, float) - p["pos"]) @ p["R"]) / p["scale"]


def read_cell(refs: list[dict], bases: dict) -> tuple[list[dict], list[dict], Counter]:
    """(things, shell pieces, what was left out and why) of one interior's refs."""
    things, shell, left = [], [], Counter()
    for r in refs:
        b = bases.get(r.get("base"))
        if not b or not r.get("pos"):
            left["no base or place"] += 1
            continue
        if b.get("kind") in SKIP_KINDS or "disabled" in (r.get("flags") or []):
            continue
        if not b.get("model"):
            continue
        p = _piece(r, b)
        lo, hi = b.get("bounds") or ([0, 0, 0], [0, 0, 0])
        size = (np.asarray(hi, float) - np.asarray(lo, float)) / UNITS * p["scale"]
        if _is_shell(p, size, lo, hi):   # by the record's bounds first: a shell's model is never measured as a thing
            shell.append(p)
            continue
        m = _model(p["model"])
        if m is None:
            left["model unreadable"] += 1
            continue
        rec = m["rec"]
        size = (np.asarray(rec.hi) - np.asarray(rec.lo)) * p["scale"]
        if _is_shell(p, size, [v * UNITS for v in rec.lo], [v * UNITS for v in rec.hi]):
            shell.append(p)
            continue
        W = _world(p, m["H"])
        p.update(m=m, rec=rec, W=W, wlo=W.min(0), whi=W.max(0), size=size)
        p["bed"] = float(p["wlo"][2])
        p["contact"] = W[W[:, 2] <= p["bed"] + assets.BAND]
        p["flat"] = float(p["whi"][2] - p["wlo"][2]) < FLAT and float(size[0] * size[1]) >= FLAT_AREA
        things.append(p)
    return things, shell, left


def _hull(p: dict):
    if "hull" not in p:
        from shapely.geometry import MultiPoint
        p["hull"] = MultiPoint(p["W"][:, :2]).convex_hull.buffer(0)
    return p["hull"]


def _words(p: dict) -> str:
    return f"{p['edid']} {p['model']}".lower()


def _record_p(p: dict) -> dict:
    return {"edid": p["edid"], "model": p["model"], "name": p.get("name"), "kind": p["kind"],
            "lo": [v * UNITS for v in p["rec"].lo], "hi": [v * UNITS for v in p["rec"].hi]}


def _hangs(p: dict) -> str | None:
    """`wall` or `hung` for a base made so by its record; None for a thing that stands."""
    from tools.places import classify, settle
    q = _record_p(p)
    if settle.on_wall(q):
        return "wall"
    if classify.hanging(q):
        return "hung"
    return None


def support(things: list[dict], floor_gap=None) -> None:
    """Each thing's parent and relation, set on it: `parent` (a thing or None), `rel`, `detail`, `conf`."""
    import shapely
    order = sorted(range(len(things)), key=lambda i: things[i]["bed"])
    for p in things:
        p.update(parent=None, rel=None, detail=None, conf=1.0, hangs=_hangs(p))
    lo = np.array([t["wlo"] for t in things]) if things else np.zeros((0, 3))
    hi = np.array([t["whi"] for t in things]) if things else np.zeros((0, 3))
    for i in order:
        p = things[i]
        c = p["contact"].mean(0)
        near = np.nonzero((lo[:, 0] <= c[0]) & (hi[:, 0] >= c[0]) & (lo[:, 1] <= c[1]) & (hi[:, 1] >= c[1])
                          & (lo[:, 2] < p["bed"] + ON_UNDER) & (hi[:, 2] >= p["bed"] - ON_OVER - 0.3))[0]
        best = None
        over = None
        for j in near:
            q = things[j]
            if q is p or q["flat"]:
                continue
            if COOK.search(_words(p)) and FIRE.search(_words(q)) and not COOK.search(_words(q)):
                best = (2.0, 0.0, q, "hung", {"over": "its fire"})
                break
            if q["upright"]:
                L = _local(q, p["contact"])
                for t, poly in _tops(q["m"]):
                    dz = (float(L[:, 2].min()) - t["z"]) * q["scale"]
                    if -ON_UNDER <= dz <= ON_OVER:
                        share = float(shapely.contains_xy(poly, L[:, 0], L[:, 1]).mean())
                        if share >= 0.5 and (best is None or (share, -abs(dz)) > best[:2]):
                            cl = L.mean(0)
                            best = (share, -abs(dz), q, "in" if t["kind"] == "floor of a vessel" else "on",
                                    {"top": t["id"], "at": [round(float(cl[0]), 4), round(float(cl[1]), 4)],
                                     "dz": round(dz, 4)})
            if q["whi"][2] <= p["bed"] + ON_UNDER and q["whi"][2] >= p["bed"] - 0.25 and q["bed"] < p["bed"] - FLAT \
                    and _hull(q).contains(shapely.Point(c[0], c[1])) and (over is None or q["whi"][2] > over["whi"][2]):
                over = q
        if best:
            p.update(parent=best[2], rel=best[3], detail=best[4])
            continue
        gap = floor_gap(p) if floor_gap else None
        p["floor_gap"] = gap
        if p["hangs"]:
            p.update(rel=p["hangs"])
            continue
        if over is not None and (gap is None or gap > OFF_FLOOR):
            cl = _local(over, p["contact"]).mean(0)
            p.update(parent=over, rel="on", conf=0.4,
                     detail={"top": None, "at": [round(float(cl[0]), 4), round(float(cl[1]), 4)],
                             "dz": round(p["bed"] - float(over["whi"][2]), 4)})
        elif gap is not None and gap > OFF_FLOOR:
            p.update(rel="held", conf=0.3)         # off the floor on nothing we can read: something holds it
    for p in things:                               # no chain may close on itself
        seen, q = {id(p)}, p["parent"]
        while q is not None:
            if id(q) in seen:
                p.update(parent=None, rel=None, detail=None)
                break
            seen.add(id(q))
            q = q["parent"]


def _side_of(a: dict, w) -> tuple[str, float, float]:
    """Which side of a (its own frame, by its real reach) a world point lies off, how far along that side, and how
    far off its plane."""
    x, y, _ = _local(a, np.asarray(w, float)[None, :])[0] * a["scale"]
    lo, hi = np.asarray(a["rec"].lo) * a["scale"], np.asarray(a["rec"].hi) * a["scale"]
    gx = max(x - hi[0], lo[0] - x)
    gy = max(y - hi[1], lo[1] - y)
    if gx > gy:
        return ("+x" if x > (lo[0] + hi[0]) / 2 else "-x"), float(y), float(gx)
    return ("+y" if y > (lo[1] + hi[1]) / 2 else "-y"), float(x), float(gy)


def _faces(p: dict, w) -> str:
    """Which of p's own sides looks at a world point."""
    x, y, _ = _local(p, np.asarray(w, float)[None, :])[0]
    c = (np.asarray(p["rec"].lo) + np.asarray(p["rec"].hi)) / 2
    x, y = x - c[0], y - c[1]
    return ("+x" if x > 0 else "-x") if abs(x) > abs(y) else ("+y" if y > 0 else "-y")


def attach(things: list[dict]) -> dict[str, list[dict]]:
    """anchor id -> the floor pieces at it and the hung and wall pieces over it."""
    floor = [p for p in things if p["parent"] is None and p["rel"] is None]
    anchors = [p for p in floor if not p["flat"] and max(p["size"][0], p["size"][1]) >= 0.5 and p["size"][2] >= 0.25]
    out = defaultdict(list)
    for p in floor:
        best = None
        for a in anchors:
            if a is p or abs(a["bed"] - p["bed"]) > 0.35:
                continue
            if (a["wlo"][:2] > p["whi"][:2] + AT_REACH).any() or (a["whi"][:2] < p["wlo"][:2] - AT_REACH).any():
                continue
            ha, hp = _hull(a), _hull(p)
            if p["flat"]:
                score = -ha.intersection(hp).area
                if score >= 0:
                    continue
            else:
                if ha.area <= hp.area * 1.05:
                    continue
                score = ha.distance(hp)
                if score > AT_REACH:
                    continue
            if best is None or score < best[0]:
                best = (score, a)
        if best:
            a = best[1]
            c = (p["wlo"] + p["whi"]) / 2
            side, along, _ = _side_of(a, c)
            off = float(_hull(a).distance(_hull(p)))
            p["at"] = {"side": side, "along": round(along, 4), "off": round(off, 4),
                       "faces": _faces(p, (a["wlo"] + a["whi"]) / 2)}
            out[a["id"]].append(p)
    from shapely.geometry import Point
    for p in things:
        if p["parent"] is not None or p["rel"] not in ("hung", "wall", "held"):
            continue
        c = (p["wlo"] + p["whi"]) / 2
        best = None
        for a in anchors:
            if not (a["bed"] <= p["bed"] <= a["bed"] + 2.5) or (np.abs(c[:2] - (a["wlo"][:2] + a["whi"][:2]) / 2) > 3.0).any():
                continue
            if _hull(a).buffer(0.3).contains(Point(c[0], c[1])) and (best is None or a["whi"][2] > best["whi"][2]):
                best = a
        if best is not None:
            out[best["id"]].append(p)
    return out


def _role(p: dict) -> str:
    if any(m["use"] == "sit" for m in p["rec"].markers):
        return "seat"
    if p["kind"] == "light":
        return "light"
    w = _words(p)
    for role, pat in ROLES:
        if re.search(pat, w):
            return role
    return "stock" if p["rel"] in ("on", "in") else "other"


def _kind(a: dict, members: list[dict]) -> str:
    seats = sum(1 for m in members if m["role"] == "seat" and m["relation"] == "at")
    if any(m["use"] == "sleep" for m in a["rec"].markers):
        return "bed"
    w = _words(a)
    for kind, pat in KIND_WORDS:
        if re.search(pat, w):
            if kind == "table":
                return "dining" if seats >= 2 else "desk" if seats == 1 else "table"
            return kind
    return "seat" if any(m["use"] == "sit" for m in a["rec"].markers) else "other"


def _xf(p: dict) -> list[float]:
    return [round(float(v), 6) for v in p["pos"]] + [round(v, 5) for v in assets.turn_of(p["R"])]


def _local_xf(q: dict, p: dict) -> list[float]:
    """p's transform in q's rigid frame (q's place and turn, metres; q's scale is not in it)."""
    return [round(float(v), 6) for v in (p["pos"] - q["pos"]) @ q["R"]] + [round(v, 5) for v in assets.turn_of(q["R"].T @ p["R"])]


def arrangements(cell: str, things: list[dict], room: str | None = None) -> list[dict]:
    from shapely.geometry import MultiPoint, Point, box
    ats = attach(things)
    kids = defaultdict(list)
    for p in things:
        if p["parent"] is not None:
            kids[p["parent"]["id"]].append(p)
    offered = assets._rows()
    out = []
    for a in things:
        if a["parent"] is not None or a["rel"] is not None or a["flat"]:
            continue
        if not (max(a["size"][0], a["size"][1]) >= 0.5 and a["size"][2] >= 0.25):
            continue
        direct = kids.get(a["id"], []) + ats.get(a["id"], [])
        if not direct:
            continue
        rows, chain = [], [(a, p) for p in direct]
        pieces = [a]
        while chain:
            q, p = chain.pop(0)
            rel = p["rel"] or "at"
            row = {"ref": p["id"], "base": p["base"], "edid": p["edid"], "key": p["m"]["key"], "scale": p["scale"],
                   "parent": q["id"], "local": _local_xf(q, p), "relation": "at" if rel == "held" else rel}
            if rel in ("on", "in"):
                row["on"] = p["detail"]
            elif rel == "at" or rel == "held":
                row["at"] = p.get("at") or dict(zip(("side", "along", "off"), _side_of(q, (p["wlo"] + p["whi"]) / 2)),
                                                faces=_faces(p, (q["wlo"] + q["whi"]) / 2))
            elif p["detail"]:
                row["how"] = p["detail"]
            row["role"] = _role(p)
            row["optional"] = rel in ("on", "in")
            row["offered"] = p["base"] in offered and not offered[p["base"]].get("nordic")
            if p["conf"] < 1.0:
                row["conf"] = p["conf"]
            rows.append(row)
            pieces.append(p)
            chain += [(p, k) for k in kids.get(p["id"], [])]
        users = []
        for p in pieces:
            for i, m in enumerate(p["rec"].markers):
                if m["use"] not in ("sit", "sleep"):
                    continue
                free = None
                for e in m["entries"]:
                    w = _world(p, [[*e["spot"], p["rec"].lo[2]]])[0]
                    if not any(o is not p and not o["flat"] and _hull(o).contains(Point(w[0], w[1])) for o in pieces):
                        free = e["way"]
                        break
                users.append({"member": p["id"], "marker": i, "use": m["use"], "entry": free})
        stood = [p for p in pieces if p is a or (p["rel"] or "at") in ("at", "held")]
        P = np.concatenate([_local(a, p["W"])[:, :2] * a["scale"] for p in stood])
        floor = MultiPoint(P).convex_hull
        spots = []
        for u in users:
            p = next(x for x in pieces if x["id"] == u["member"])
            for e in p["rec"].markers[u["marker"]]["entries"]:
                if e["way"] == u["entry"]:
                    w = _world(p, [[*e["spot"], 0.0]])[0]
                    s = _local(a, w[None, :])[0] * a["scale"]
                    spots.append(box(s[0] - 0.25, s[1] - 0.25, s[0] + 0.25, s[1] + 0.25))
        clear = MultiPoint(np.r_[P, *[np.asarray(s.exterior.coords) for s in spots]]).convex_hull if spots else floor
        row = {"id": aid_of(cell, a["id"]), "cell": cell, "room": room, "kind": None,
               "anchor": {"ref": a["id"], "base": a["base"], "edid": a["edid"], "key": a["m"]["key"], "scale": a["scale"],
                          "world": _xf(a), "offered": a["base"] in offered and not offered[a["base"]].get("nordic")},
               "members": rows, "users": users,
               "needs": {"floor": assets._rings(floor) if floor.geom_type == "Polygon" else [],
                         "clear": assets._rings(clear) if clear.geom_type == "Polygon" else [],
                         "height": round(float(max(p["whi"][2] for p in pieces) - a["bed"]), 3)}}
        row["kind"] = _kind(a, rows)
        row["sign"] = _sha(a["base"], *sorted(m["base"] for m in rows))[:10]
        out.append(row)
    return out


# ---------- the round trip ----------
def _angle(Ra, Rb) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, (float(np.trace(Ra.T @ Rb)) - 1.0) / 2.0))))


def rebuild(row: dict, at=None, turn=None) -> dict[str, tuple]:
    """ref id -> (place, rotation, scale) of every piece of the row, rebuilt from the row alone with its anchor at
    `at`, turned `turn` (its own place and turn when not given)."""
    w = row["anchor"]["world"]
    pos = np.asarray(w[:3] if at is None else at, float)
    R = assets.rotation(w[3:] if turn is None else turn)
    out = {row["anchor"]["ref"]: (pos, R, row["anchor"]["scale"])}
    todo = list(row["members"])
    while todo:
        left = []
        for m in todo:
            par = out.get(m["parent"])
            if par is None:
                left.append(m)
                continue
            out[m["ref"]] = (par[0] + par[1] @ np.asarray(m["local"][:3], float), par[1] @ assets.rotation(m["local"][3:]),
                             m["scale"])
        if len(left) == len(todo):
            break                      # a member whose parent is not in the row: left out, and the proof says so
        todo = left
    return out


def roundtrip_row(row: dict, source: dict[str, dict]) -> dict:
    """The row rebuilt from itself against its source refs ({id: {pos, rot, scale}} in game units and radians), as
    it stood and again turned PROOF_TURN about its anchor and moved PROOF_MOVE."""
    from tools.places import xform
    worst = {"pos_m": 0.0, "turn_deg": 0.0, "ok": True, "worst_member": None, "why": None}

    def fail(why, ref):
        if worst["ok"]:
            worst.update(ok=False, why=why, worst_member=ref)
    refs = [row["anchor"]["ref"]] + [m["ref"] for m in row["members"]]
    src = {}
    for ref in refs:
        s = source.get(ref)
        if s is None:
            fail("a member's source ref is gone", ref)
            continue
        src[ref] = (np.asarray(s["pos"], float) / UNITS, np.asarray(xform.rotation([float(v) for v in s.get("rot") or [0, 0, 0]]), float),
                    float(s.get("scale") or 1.0))
    a = src.get(row["anchor"]["ref"])
    if a is None:
        return worst
    G = assets.rotation(PROOF_TURN)
    move = np.asarray(PROOF_MOVE, float)
    for moved in (False, True):
        if moved:
            got = rebuild(row, a[0] + move, assets.turn_of(G @ a[1]))
        else:
            got = rebuild(row)
        for ref, (pos, R, sc) in src.items():
            g = got.get(ref)
            if g is None:
                fail("a member's parent is not in the row", ref)
                continue
            if moved:
                pos, R = a[0] + move + G @ (pos - a[0]), G @ R
            if not (np.isfinite(g[0]).all() and np.isfinite(g[1]).all()):
                fail("not a number", ref)
                continue
            dp, dt = float(np.linalg.norm(g[0] - pos)), _angle(g[1], R)
            if dp > worst["pos_m"] or dt > worst["turn_deg"]:
                worst["pos_m"], worst["turn_deg"] = max(worst["pos_m"], dp), max(worst["turn_deg"], dt)
                if worst["ok"]:
                    worst["worst_member"] = ref
            if abs(g[2] - sc) > 1e-6:
                fail("scale lost", ref)
            elif dp > POS_TOL:
                fail("place off" + (" once turned and moved" if moved else ""), ref)
            elif dt > TURN_TOL:
                fail("turn off" + (" once turned and moved" if moved else ""), ref)
    worst["pos_m"], worst["turn_deg"] = round(worst["pos_m"], 6), round(worst["turn_deg"], 5)
    if worst["ok"]:
        worst.pop("why")
    return worst


# ---------- the makers' usage ----------
def usage_of(things: list[dict], rays) -> dict:
    """Per base, of this cell: how often it stands; for floor pieces, each side a wall of the room stands at (six
    rays off the side's face at two heights, a wall where four meet the room's fabric within 0.35 m) and how far
    off; and for a piece not upright, the side it lies on."""
    out = defaultdict(lambda: {"seen": 0, "floor": 0, "sides": Counter(), "gaps": defaultdict(list), "free": 0, "laid": Counter()})
    for p in things:
        u = out[p["base"]]
        u["seen"] += 1
        if not p["upright"]:
            down = p["R"].T @ np.array([0.0, 0.0, -1.0])        # the model's own way that points down
            k = int(np.argmax(np.abs(down)))
            if abs(down[k]) >= math.cos(math.radians(15)):
                u["laid"][("+" if down[k] > 0 else "-") + "xyz"[k]] += 1
            continue
        if rays is None or p["parent"] is not None or p["rel"] is not None or max(p["size"][:2]) < 0.3:
            continue
        u["floor"] += 1
        lo, hi = np.asarray(p["rec"].lo), np.asarray(p["rec"].hi)
        any_side = False
        for side, (dx, dy) in assets.SIDES.items():
            ax = 0 if dx else 1
            plane = hi[ax] if dx + dy > 0 else lo[ax]
            O = []
            for f in (-0.3, 0.0, 0.3):
                for h in (0.35, 0.8):
                    q = [0.0, 0.0, lo[2] + h * (hi[2] - lo[2])]
                    q[ax] = plane - 0.02 * (dx + dy) / p["scale"]
                    q[1 - ax] = (lo[1 - ax] + hi[1 - ax]) / 2 + f * (hi[1 - ax] - lo[1 - ax])
                    O.append(q)
            d = rays.dist(_world(p, O), p["R"] @ np.array([dx, dy, 0.0])) - 0.02
            hit = d[d <= 0.35]
            if len(hit) >= 4:
                u["sides"][side] += 1
                u["gaps"][side].append(round(float(np.median(hit)), 3))
                any_side = True
        if not any_side:
            u["free"] += 1
    return {b: {"seen": u["seen"], "floor": u["floor"], "free": u["free"], "sides": dict(u["sides"]),
                "gaps": {k: v for k, v in u["gaps"].items()}, "laid": dict(u["laid"])} for b, u in out.items()}


def merge_usage(parts: list[dict]) -> dict:
    """The cells' usage as the asset library reads it: per base `seen`; `back` where makers agree (five floor uses
    or more, three in five of them with a wall at one side); `rests` for a way of lying seen three times or more."""
    tot = defaultdict(lambda: {"seen": 0, "floor": 0, "free": 0, "sides": Counter(), "gaps": defaultdict(list), "laid": Counter()})
    for part in parts:
        for b, u in part.items():
            t = tot[b]
            t["seen"] += u["seen"]
            t["floor"] += u["floor"]
            t["free"] += u["free"]
            t["sides"].update(u["sides"])
            t["laid"].update(u["laid"])
            for k, v in u["gaps"].items():
                t["gaps"][k] += v
    out = {}
    for b, t in sorted(tot.items()):
        row = {"seen": t["seen"]}
        if t["floor"]:
            row["floor"] = t["floor"]
            row["free"] = round(t["free"] / t["floor"], 2)
            side, n = (t["sides"].most_common(1) or [(None, 0)])[0]
            if side and t["floor"] >= 5:
                row["walled"] = {"side": side, "share": round(n / t["floor"], 2), "n": t["floor"]}
            if t["floor"] >= 5 and n / t["floor"] >= 0.6:
                g = sorted(t["gaps"][side])
                row["back"] = {"side": side, "conf": round(n / t["floor"], 2), "n": t["floor"], "gap": g[len(g) // 2]}
        rests = [{"name": assets.REST_TURNS[s][0], "side": s, "turn": list(assets.REST_TURNS[s][1]), "n": n}
                 for s, n in t["laid"].most_common() if n >= 3 and s != "-z"]
        if rests:
            row["rests"] = rests
        out[b] = row
    return out


# ---------- the build ----------
def cells() -> list[tuple[str, Path, Path]]:
    out = []
    for src in sorted(BUNDLES.glob("src.*")):
        if not (src / "bases.jsonl").exists() or not (src / "spaces").is_dir():
            continue
        for sp in sorted((src / "spaces").iterdir()):
            if sp.name != "exterior" and (sp / "refs.jsonl").exists():
                out.append((f"{src.name}/{sp.name}", src, sp))
    return out


_BASES: dict = {}


def _bases(src: Path) -> tuple[dict, str]:
    if str(src) not in _BASES:
        raw = (src / "bases.jsonl").read_bytes()
        if len(_BASES) > 4:
            _BASES.clear()
        _BASES[str(src)] = ({r["key"]: r for r in map(json.loads, raw.splitlines())}, hashlib.sha1(raw).hexdigest())
    return _BASES[str(src)]


def _file(cell: str) -> str:
    return _sha(cell)[:16]


def fingerprint(src: Path, sp: Path) -> str:
    return _sha((sp / "refs.jsonl").read_bytes(), _bases(src)[1], assets.ASSETS_VERSION, ASSEMBLIES_VERSION)


def build_cell(cell: str, src: Path, sp: Path) -> dict:
    """One interior's rows written (whole or not at all) with its meta; a cell whose refs, bases and code stand as
    they were read is not read again."""
    t0 = time.time()
    d = root()
    f = d / f"{_file(cell)}.jsonl"
    meta_f = d / f"{_file(cell)}.meta.json"
    fp = fingerprint(src, sp)
    if f.exists() and meta_f.exists():
        meta = json.loads(meta_f.read_text())
        if meta.get("key") == fp and all(assets.key_now(m, (meta.get("from") or {}).get(m), k) == k
                                         for m, k in (meta.get("models") or {}).items()):
            if "from" not in meta:       # read before what a model is made from was kept: kept now, nothing reread
                meta["from"] = {m: json.loads(json.dumps(assets.made_from(m))) for m in meta.get("models") or {}}
                assets._write(meta_f, json.dumps(meta, separators=(",", ":")))
            return meta | {"made": False}
    bases, _ = _bases(src)
    refs = [json.loads(line) for line in (sp / "refs.jsonl").read_text().splitlines() if line.strip()]
    things, shell, left = read_cell(refs, bases)
    rays = None
    T, n = [], 0
    for q in shell:
        t = _shell_tris(q["model"])
        if t is None:
            continue
        n += len(t)
        if n > 3_000_000:
            T = []
            break
        T.append(((t.reshape(-1, 3).astype(float) * q["scale"]) @ q["R"].T + q["pos"]).reshape(-1, 3, 3).astype(np.float32))
    if T:
        rays = assets.Rays(np.concatenate(T))

    def floor_gap(p):
        if rays is None:
            return None
        c = p["contact"].mean(0)
        d = float(rays.dist([[c[0], c[1], p["bed"] + 0.05]], [0.0, 0.0, -1.0])[0]) - 0.05
        return d if math.isfinite(d) else 99.0
    support(things, floor_gap)
    try:
        from tools.places.room_census import kind_of
        room = kind_of(sp.name)
    except Exception:  # noqa: BLE001 - a cell no census names has no room kind
        room = None
    rows = arrangements(cell, things, room)
    source = {r["id"]: r for r in refs}
    fails = Counter()
    for row in rows:
        row["roundtrip"] = roundtrip_row(row, source)
        if not row["roundtrip"]["ok"]:
            fails[row["roundtrip"]["why"]] += 1
    meta = {"cell": cell, "file": _file(cell), "key": fp, "rows": len(rows), "ok": len(rows) - sum(fails.values()),
            "fails": dict(fails), "things": len(things), "shell": len(shell), "left": dict(left),
            "walls_read": rays is not None, "models": {p["model"]: p["m"]["key"] for p in things},
            "from": {p["model"]: json.loads(json.dumps(assets.made_from(p["model"]))) for p in things},
            "usage": usage_of(things, rays), "seconds": round(time.time() - t0, 2)}
    assets._write(f, "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    assets._write(meta_f, json.dumps(meta, separators=(",", ":")))
    return meta | {"made": True}


def _work(job) -> dict:
    cell, src, sp = job
    try:
        return build_cell(cell, Path(src), Path(sp))
    except Exception as e:  # noqa: BLE001 - one unreadable cell is said and the rest still read
        return {"cell": cell, "error": f"{type(e).__name__}: {e}"[:300], "made": False}


def build(cells_: list[str] | None = None, workers: int = 2, limit: int | None = None, say=None) -> dict:
    t0 = time.time()
    jobs = [(c, str(src), str(sp)) for c, src, sp in cells() if cells_ is None or c in set(cells_)
            or c.split("/")[-1] in set(cells_)]
    jobs = jobs[:limit] if limit else jobs
    root().mkdir(parents=True, exist_ok=True)
    metas, errors, made = [], {}, 0

    def take(m, n):
        nonlocal made
        if m.get("error"):
            errors[m["cell"]] = m["error"]
        else:
            metas.append(m)
            made += bool(m.get("made"))
        if say and n % 25 == 0:
            say(f"assemblies: {n} of {len(jobs)} cells, {made} read, {time.time() - t0:.0f} s")
    for c, src, sp in jobs:          # what each cell was made from is looked at once here, each model once
        mf = root() / f"{_file(c)}.meta.json"
        if mf.exists():
            for m in json.loads(mf.read_text()).get("models") or {}:
                assets.made_from(m)
    if workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(workers, maxtasksperchild=40) as pool:
            for n, m in enumerate(pool.imap_unordered(_work, jobs), 1):
                take(m, n)
    else:
        for n, j in enumerate(jobs, 1):
            take(_work(j), n)
    return finish(errors, made, time.time() - t0)


def finish(errors: dict | None = None, made: int = 0, seconds: float = 0.0) -> dict:
    """The index, the usage file and the summary from every cell's files as they stand (a cell whose source is gone
    is dropped)."""
    live = {_file(c): c for c, _, _ in cells()}
    metas = []
    for mf in sorted(root().glob("*.meta.json")):
        h = mf.name.split(".")[0]
        if h not in live:
            mf.unlink()
            (root() / f"{h}.jsonl").unlink(missing_ok=True)
            continue
        metas.append(json.loads(mf.read_text()))
    anchors, ids, signs = defaultdict(list), {}, Counter()
    for m in metas:
        for line in (root() / f"{m['file']}.jsonl").read_text().splitlines():
            r = json.loads(line)
            ids[r["id"]] = m["file"]
            signs[r["sign"]] += 1
            if r["roundtrip"]["ok"]:
                anchors[r["anchor"]["base"]].append([r["id"], r["kind"], r["sign"], len(r["members"])])
    for rows in anchors.values():
        rows.sort(key=lambda x: (-signs[x[2]], -x[3], x[0]))
    assets._write(root() / "index.json", json.dumps({"anchors": anchors, "ids": ids, "seen": dict(signs)}, separators=(",", ":")))
    assets._write(assets.usage_file(), json.dumps(merge_usage([m["usage"] for m in metas]), separators=(",", ":")))
    fails = Counter()
    for m in metas:
        fails.update(m["fails"])
    left = Counter()
    for m in metas:
        left.update(m["left"])
    summary = {"version": ASSEMBLIES_VERSION, "cells": len(metas), "rows": sum(m["rows"] for m in metas),
               "roundtrip_ok": sum(m["ok"] for m in metas), "roundtrip_fails": dict(fails), "refs_left_out": dict(left),
               "cells_without_walls": sum(1 for m in metas if not m["walls_read"]), "errors": errors or {},
               "read_this_run": made, "seconds": round(seconds, 1)}
    assets._write(root() / "summary.json", json.dumps(summary, indent=1))
    _LOADED.clear()
    assets._LOADED.pop("usage", None)
    return summary


# ---------- reading ----------
_LOADED: dict = {}


@dataclass(frozen=True)
class Assembly:
    id: str
    cell: str
    kind: str
    anchor: dict
    members: tuple
    users: tuple
    needs: dict
    roundtrip: dict
    room: str | None = None
    sign: str = ""
    data: dict = field(repr=False, compare=False, default_factory=dict)


def _of(r: dict) -> Assembly:
    return Assembly(id=r["id"], cell=r["cell"], kind=r["kind"], anchor=r["anchor"], members=tuple(r["members"]),
                    users=tuple(r["users"]), needs=r["needs"], roundtrip=r.get("roundtrip") or {}, room=r.get("room"),
                    sign=r.get("sign", ""), data=r)


def _index() -> dict:
    if "index" not in _LOADED:
        f = root() / "index.json"
        _LOADED["index"] = json.loads(f.read_text()) if f.exists() else {"anchors": {}, "ids": {}, "seen": {}}
    return _LOADED["index"]


def _file_rows(h: str) -> dict:
    files = _LOADED.setdefault("files", {})
    if h not in files:
        if len(files) > 64:
            files.clear()
        files[h] = {r["id"]: _of(r) for r in map(json.loads, (root() / f"{h}.jsonl").read_text().splitlines())}
    return files[h]


def assembly(aid: str) -> Assembly:
    h = _index()["ids"].get(aid)
    if h is None:
        raise KeyError(f"no assembly {aid}")
    return _file_rows(h)[aid]


def like(base: str, kind: str | None = None) -> list[Assembly]:
    """Makers' arrangements round that base that pass the round trip, the most seen first, then the fullest."""
    return [assembly(i) for i, k, _, _ in _index()["anchors"].get(base, []) if kind is None or k == kind]


def roundtrip(a: Assembly) -> dict:
    """The assembly rebuilt from its row against its source cell's refs as they stand now."""
    src_name, sp_name = a.cell.split("/", 1)
    f = BUNDLES / src_name / "spaces" / sp_name / "refs.jsonl"
    want = {a.anchor["ref"]} | {m["ref"] for m in a.members}
    source = {}
    for line in f.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r["id"] in want:
                source[r["id"]] = r
    return roundtrip_row(a.data, source)


def _thing(base: str, key: str):
    return assets.asset(base) or assets.model(key)


def _rec(x):
    return x.rec if isinstance(x, assets.Asset) else x


def _yaw(deg: float) -> np.ndarray:
    return assets.rotation(float(deg))


def _swap_local(m: dict, parent, old, new, par_scale: float) -> list[float]:
    """A member's place in its parent's frame for another asset in its stead, from its relation: on a surface, its
    foot at the same spot of that surface at the same sink; at a side, the same gap, the same place along, its front
    where the old one's was; anything else, its top where the old top was."""
    L = np.asarray(m["local"], float)
    R = assets.rotation(L[3:])
    o, n = _rec(old), _rec(new)
    sc = m["scale"]
    if o.sides.get("front") and n.sides.get("front") and o.sides["front"]["side"] != n.sides["front"]["side"]:
        a0 = math.degrees(math.atan2(*assets.SIDES[o.sides["front"]["side"]][::-1]))
        a1 = math.degrees(math.atan2(*assets.SIDES[n.sides["front"]["side"]][::-1]))
        R = R @ _yaw(a0 - a1)
    def foot(rec):
        pts = [f["at"] for f in rec.feet] or [[(rec.lo[0] + rec.hi[0]) / 2, (rec.lo[1] + rec.hi[1]) / 2, rec.lo[2]]]
        return np.asarray(pts, float).mean(0)
    rel = m["relation"]
    if rel in ("on", "in"):
        was = L[:3] + assets.rotation(L[3:]) @ (foot(o) * sc)       # where the old foot stood, in the parent's frame
        pos = was - R @ (foot(n) * sc)
    elif rel == "at":
        box_o = (np.array([[x, y, z] for x in (o.lo[0], o.hi[0]) for y in (o.lo[1], o.hi[1]) for z in (o.lo[2], o.hi[2])]) * sc) @ assets.rotation(L[3:]).T + L[:3]
        box_n = (np.array([[x, y, z] for x in (n.lo[0], n.hi[0]) for y in (n.lo[1], n.hi[1]) for z in (n.lo[2], n.hi[2])]) * sc) @ R.T
        d = np.array([*assets.SIDES[m["at"]["side"]], 0.0])
        t = np.array([-d[1], d[0], 0.0])
        pos = np.zeros(3)
        pos += d * (float((box_o @ d).min()) - float((box_n @ d).min()))           # the same gap off the side
        pos += t * ((float((box_o @ t).min()) + float((box_o @ t).max())) / 2
                    - (float((box_n @ t).min()) + float((box_n @ t).max())) / 2)   # the same place along it
        pos[2] = float(box_o[:, 2].min()) - float(box_n[:, 2].min())               # the same floor
    else:
        top_o = L[:3] + assets.rotation(L[3:]) @ (np.array([(o.lo[0] + o.hi[0]) / 2, (o.lo[1] + o.hi[1]) / 2, o.hi[2]]) * sc)
        pos = top_o - R @ (np.array([(n.lo[0] + n.hi[0]) / 2, (n.lo[1] + n.hi[1]) / 2, n.hi[2]]) * sc)
    return [*map(float, pos), *assets.turn_of(R)]


def instance(a: Assembly, at, turn, swap: dict[str, str] | None = None) -> list:
    """The assembly stood with its anchor at `at`, turned `turn`: every piece as an assets.Posed, the anchor first.
    Each carries `ref` (its member's source ref) and `base`. `swap` gives another base for a member, by the member's
    ref or by its base; that member's place is recomputed from its relation against the new asset's record, and what
    stands on it follows it. Without `swap` it is the maker's arrangement exactly."""
    swap = swap or {}
    row = dict(a.data, members=[dict(m) for m in a.members])
    for m in row["members"]:
        nb = swap.get(m["ref"]) or swap.get(m["base"])
        if nb and nb != m["base"]:
            new = assets.asset(nb)
            if new is None:
                raise KeyError(f"{nb}: {assets.why_excluded(nb) or 'not a base we hold'}")
            m["local"] = _swap_local(m, None, _thing(m["base"], m["key"]), new, 1.0)
            m["base"], m["key"] = nb, new.key
    placed = rebuild(row, at, turn)
    out = []
    for ref, base, key in [(row["anchor"]["ref"], row["anchor"]["base"], row["anchor"]["key"])] + \
            [(m["ref"], m["base"], m["key"]) for m in row["members"]]:
        if ref not in placed:
            continue
        pos, R, sc = placed[ref]
        P = assets.posed(_thing(base, key), pos, assets.turn_of(R), sc)
        P.ref, P.base = ref, base
        out.append(P)
    return out


def prove(say=print) -> dict:
    """Every row of every cell rebuilt from itself against its source cell as it stands now."""
    t0 = time.time()
    n = ok = 0
    fails, by_kind = Counter(), Counter()
    worst = (0.0, 0.0)
    for cell, src, sp in cells():
        f = root() / f"{_file(cell)}.jsonl"
        if not f.exists():
            fails["cell not built"] += 1
            continue
        rows = [json.loads(x) for x in f.read_text().splitlines()]
        if not rows:
            continue
        source = {r["id"]: r for r in map(json.loads, filter(str.strip, (sp / "refs.jsonl").read_text().splitlines()))}
        for r in rows:
            got = roundtrip_row(r, source)
            n += 1
            if got["ok"]:
                ok += 1
                worst = (max(worst[0], got["pos_m"]), max(worst[1], got["turn_deg"]))
            else:
                fails[got["why"]] += 1
                by_kind[r["kind"]] += 1
    out = {"rows": n, "ok": ok, "fails": dict(fails), "failed_kinds": dict(by_kind), "worst_pos_m_of_ok": worst[0],
           "worst_turn_deg_of_ok": worst[1], "seconds": round(time.time() - t0, 1)}
    say(json.dumps(out, indent=1))
    return out


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("build", "prove", "like", "show"):
        print(__doc__)
        return 2
    if argv[0] == "build":
        def opt(name, cast, default=None):
            return cast(argv[argv.index(name) + 1]) if name in argv else default
        print(json.dumps(build(opt("--cells", lambda v: v.split(",")), opt("--workers", int, 2), opt("--limit", int),
                               say=lambda m: print(m, flush=True)), indent=1))
        return 0
    if argv[0] == "prove":
        got = prove()
        return 0 if got["rows"] and got["ok"] == got["rows"] else 1
    if argv[0] == "show":
        print(json.dumps(assembly(argv[1]).data, indent=1))
        return 0
    for a in like(argv[1], argv[2] if len(argv) > 2 else None)[:15]:
        print(f"{a.id} {a.kind} in {a.cell}: " + ", ".join(f"{m['edid']} {m['relation']}" for m in a.members[:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
