"""Is a walk row's stand somewhere a player can stand? A stand is where an earlier walker's console put the camera,
not proof a player can stand there: a console stand inside a carried cliff shows the rock's one-sided inside (thin
slabs, see-through faces) as a fault no player can see (Karsh-Naal F019, three walks, two cures of nothing).

    python3 -m tools.ingame.stand_check <place> [<row id> ...]      each open row's stands, judged; exit 1 if any fails
    python3 -m tools.ingame.stand_check --all                        every place with a walk ledger

Measured from real geometry, never boxes:
  - off the walk: the stand's nearest triangle of the place's built walking mesh (water triangles included: actors
    wade and swim them) is more than a body's width away in plan (2 x reach.ACTOR_RADIUS, Skyrim's own capsule:
    41.2), within a storey of the stand's height;
  - cut off: that triangle is not joined to the place's main walk (the largest set of triangles joined by edges,
    links and paired doors), so no one walks to it from the way in (as `tools.places reach` answers);
  - enclosed: rays from the stand at knee, waist and eye height every 10 degrees round, and straight up, all meet a
    piece's surface cloud (the mesh's own triangles sampled, tools/places/shape.py) within RAY units: a solid closes
    the stand on every side and overhead.
Any one of them makes the stand "not a player's": the walker finds a stand a player reaches before judging.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from tools.game_units import say

REPO = Path(__file__).resolve().parents[2]
BODY = None            # set from reach.ACTOR_RADIUS on first use: a body's width, 41.2
STOREY = 300.0         # a triangle counts for a stand when it lies this far below to half this above the stand
RAY = 1200.0           # a ray that meets nothing this far is open
HEIGHTS = (10.0, 40.0, 90.0)
STEP_DEG = 10
_CTX: dict = {}
_SHARED: dict = {}     # check.load's place-independent reads (the plugin's dump, its navmeshes), read once a run


def _body() -> float:
    from tools.places.reach import ACTOR_RADIUS
    return 2 * ACTOR_RADIUS


def context(place: str) -> dict:
    if place not in _CTX:
        from tools.places import check as C
        out = C.B.OUT
        if not (out / "shards" / place / "plan.json").exists():   # a lane's tree builds nothing: the main tree's build
            main = Path(subprocess.run(["git", "-C", str(REPO), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                       capture_output=True, text=True).stdout.strip() or REPO / ".git").parent
            out = main / "out" / "places"
        # the place's plan and walking mesh, the plugin's dump and navmeshes read once and shared between places; only
        # what a stand is judged by is kept (the stock's records and the rest are let go)
        ctx = C.load(place, out, _SHARED)
        comp = C.components(ctx["navs"], C.door_pairs(ctx))
        sizes: dict = {}
        for c in comp.values():
            sizes[c] = sizes.get(c, 0) + 1
        _CTX[place] = {"plan": ctx["plan"], "navs": ctx["navs"],
                       "_stand": {"comp": comp, "main": max(sizes, key=sizes.get) if sizes else None,
                                  "pieces": _pieces(place, ctx)}}
    return _CTX[place]


def _pieces(place: str, ctx: dict) -> list[dict]:
    """Every solid piece of the place's plan with its model and its pose matrix."""
    from tools.places.build import rotation
    from tools.places.draft import io
    refs = [r for r in ctx["plan"]["refs"] if r.get("pos") and r.get("base")
            and r.get("kind") not in ("plant", "groundcover", "light", "clutter", "marker", "sound", "npc", "creature")]
    pl = json.loads((io.PLACES / place / "place.json").read_text())
    try:
        bases = io.place_bases(io.load(f"src.{pl['source_id']}"), io.load(f"ground.{place}"), pl)
    except Exception:  # noqa: BLE001 - a place whose bundles are not here: the catalogue alone
        bases = {}
    keys = {r["base"] for r in refs}
    cat = {**io.catalogue_bases(keys - set(bases)), **bases}
    out = []
    for r in refs:
        m = (cat.get(r["base"]) or {}).get("model")
        if not m:
            continue
        M = np.eye(4)
        M[:3, :3] = rotation(*(r.get("rot") or [0, 0, 0])) * float(r.get("scale") or 1.0)
        M[:3, 3] = r["pos"][:3]
        out.append({"id": r.get("id"), "space": r.get("space"), "model": m, "m": M})
    return out


def _space(ctx: dict, spot: dict) -> str:
    from tools.places.reach import mesh_space
    spaces = {n.space for n in ctx["navs"].values()}
    if spot.get("worldspace"):
        return "exterior"
    return mesh_space(str(spot.get("cell") or "").split()[0], spaces)


def _plan_dist(p: np.ndarray, A: np.ndarray, B: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Plan distance from p to each triangle (A, B, C rows): 0 inside."""
    def edge(a, b):
        ab, ap = b - a, p - a
        t = np.clip((ap * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
        return np.hypot(*(ap - ab * t[:, None]).T)
    def cross(a, b):
        return (b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])
    s1, s2, s3 = cross(A, B), cross(B, C), cross(C, A)
    inside = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
    d = np.minimum(np.minimum(edge(A, B), edge(B, C)), edge(C, A))
    return np.where(inside, 0.0, d)


def nearest_walk(ctx: dict, space: str, pos) -> tuple[float, tuple | None]:
    p = np.asarray(pos[:2], float)
    z = float(pos[2])
    best, at = math.inf, None
    for n in ctx["navs"].values():
        if n.space != space or not len(n.tri):
            continue
        V = np.asarray(n.verts, float).reshape(-1, 3)
        T = np.asarray(n.tri, int).reshape(-1, 3)
        A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        tz = (A[:, 2] + B[:, 2] + C[:, 2]) / 3
        ok = (tz >= z - STOREY) & (tz <= z + STOREY / 2)
        if not ok.any():
            continue
        d = np.where(ok, _plan_dist(p, A[:, :2], B[:, :2], C[:, :2]), np.inf)
        i = int(np.argmin(d))
        if d[i] < best:
            best, at = float(d[i]), (n.fk, i)
    return best, at


def enclosed(pieces: list[dict], space: str, pos, clouds=None) -> tuple[bool, list[str]]:
    """Whether every ray from the stand meets a piece's surface within RAY, and which pieces closed it."""
    p0 = np.asarray(pos[:3], float)
    near = [q for q in pieces if q["space"] == space and np.hypot(*(q["m"][:2, 3] - p0[:2])) < RAY * 3]
    if clouds is None:
        from tools.places import shape
        clouds = []
        for q in near:
            try:
                P = shape.Posed({"m": q["m"], "model": q["model"]}).P
            except Exception:  # noqa: BLE001 - a model the shape cache cannot read closes nothing
                continue
            if len(P):
                clouds.append((q["id"], P))
    if not clouds:
        return False, []
    ids = np.concatenate([np.full(len(P), i) for i, (_, P) in enumerate(clouds)])
    P = np.concatenate([P for _, P in clouds])
    near = np.linalg.norm(P - p0, axis=1) < RAY + HEIGHTS[-1]   # only what a ray can meet
    P, ids = P[near], ids[near]
    if not len(P):
        return False, []
    beam = 16.0   # twice the clouds' spacing: a ray passes between no two neighbouring points of one surface
    who: set = set()

    def all_hit(o, D) -> bool:
        """Whether every ray from o along the rows of D meets a point within the beam, before RAY."""
        v = P - o
        t = v @ D.T                                               # along each ray
        perp2 = (v * v).sum(1)[:, None] - t * t                   # off each ray, squared
        ok = (t > 0) & (t < RAY) & (perp2 < beam * beam)
        if not ok.any(0).all():
            return False
        for j in range(D.shape[0]):
            k = np.flatnonzero(ok[:, j])
            who.add(clouds[int(ids[k[np.argmin(t[k, j])]])][0])
        return True

    if not all_hit(p0 + [0, 0, HEIGHTS[-1]], np.array([[0.0, 0.0, 1.0]])):
        return False, []
    a = np.radians(np.arange(0, 360, STEP_DEG))
    D = np.c_[np.cos(a), np.sin(a), np.zeros_like(a)]
    for h in HEIGHTS:
        if not all_hit(p0 + [0, 0, h], D):
            return False, []
    return True, sorted(who)


def judge(place: str, spot: dict, ctx: dict | None = None) -> dict:
    """{"ok": bool, "why": text} for one stand; {"ok": None, "why": ...} when the place's build is not here to measure."""
    if not (spot or {}).get("pos"):
        return {"ok": None, "why": "no stand"}
    try:
        ctx = ctx or context(place)
    except (SystemExit, Exception) as e:  # noqa: BLE001 - no built place on this machine: unmeasured, never refused
        return {"ok": None, "why": f"unmeasured: {str(e)[:120]}"}
    space = _space(ctx, spot)
    pos = spot["pos"]
    body = _body()
    d, tri = nearest_walk(ctx, space, pos)
    st = ctx["_stand"]
    bad = []
    if d > body:
        bad.append(f"off the walk: the nearest walking mesh is {say(d)} away, over a body's {say(body)}")
    elif tri is not None and st["main"] is not None and st["comp"].get(tri) != st["main"]:
        bad.append("cut off: its walking mesh is not joined to the place's main walk (reach says no)")
    shut, who = enclosed(st["pieces"], space, pos)
    if shut:
        bad.append("enclosed: every ray round it and overhead meets " + ", ".join(who[:3]))
    return {"ok": not bad, "why": "; ".join(bad) or f"on the walk ({say(d)} from its mesh), open"}


def row_stands(r: dict) -> list[tuple[str, dict]]:
    last = r.get("stand") or {"spot": r.get("spot"), "also": r.get("also") or []}
    out = [(r["id"], last.get("spot") or {})]
    out += [(f"{r['id']}-{chr(98 + i)}", e.get("spot") or {}) for i, e in enumerate(last.get("also") or [])]
    return [(k, s) for k, s in out if s.get("pos")]


def audit(place: str, ids: list[str] | None = None) -> list[dict]:
    from tools.ingame import faults
    out = []
    for r in faults.read(place):
        if r["state"] not in faults.RETAKEN or (ids and r["id"] not in ids):
            continue
        for k, s in row_stands(r):
            v = judge(place, s)
            out.append({"place": place, "row": r["id"], "stand": k, "pos": [round(x) for x in s["pos"]],
                        "cell": s.get("cell"), **v})
    return out


def main(argv: list[str]) -> int:
    from tools.ingame import faults
    if argv[:1] == ["--all"]:
        names = sorted(p.parent.name for p in faults.PLACES.glob(f"*/{faults.NAME}"))
        ids = None
    elif argv:
        names, ids = [argv[0]], argv[1:] or None
    else:
        print(__doc__)
        return 2
    rows = [x for n in names for x in audit(n, ids)]
    for x in rows:
        mark = {True: "ok  ", False: "FAIL", None: "--  "}[x["ok"]]
        print(f"{mark} {x['place']} {x['stand']} {x['pos']} {x.get('cell') or ''}: {x['why']}")
    bad = [x for x in rows if x["ok"] is False]
    print(f"{len(bad)} of {len(rows)} stands are not a player's")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
