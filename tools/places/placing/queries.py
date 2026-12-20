"""What an author asks of a room before writing its layout, answered by the same code that will place the layout:
the room's plan (every wall face with its length and what of it is free, the floors, the points a relation may
take, what is kept free, what stands there with its tops), a thing's sizes as it will stand, and where along
which walls a real thing fits. Nothing here is a second reading of the room: a run said free is a run the solver
would stand the thing on.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from .body import Body
from .proposal import Ctx, Placer, reach, yaw_to
from .relations import Thing

PROBE = (0.5, 0.5, 0.8)    # the plan's measure of a free wall: a crate this wide, deep and tall stands there
SIDE = {0: "s", 90: "w", 180: "n", 270: "e"}   # a face looking south is the room's north wall


def side_of(f) -> str:
    """Which side of the room a face is the wall of (it looks the other way)."""
    return SIDE[int(round(f.looks / 90.0)) % 4 * 90]


def runs(placer: Placer, t: Thing, f, ctx: Ctx | None = None, hung: float | None = None) -> list:
    """Where along a face the thing stands with its back to it, by the solver's own placing and checks: the runs
    of wall it may cover, [[from, to]] in metres from the face's `a` end."""
    ctx = ctx or Ctx()
    tan, a = np.asarray(f.tan), np.asarray(f.a)
    p0 = placer._posed(t, (0, 0, 0), yaw_to(np.asarray(f.into), t.raw.get("front") or "-y"))
    half = max(reach(p0, tan), reach(p0, -tan))
    us = sorted(float((np.asarray(p.at[:2]) - a) @ tan)
                for p, *_ in placer._wall_thing(t, ctx, f, [*f.mid[:2], f.floor], hung))
    out = []
    for u in us:
        if out and u - out[-1][1] <= 0.11:
            out[-1][1] = u
        else:
            out.append([u, u])
    return [[round(max(lo - half, -half), 2), round(hi + half, 2)] for lo, hi in out]


def _probe(space, body: Body, raw: dict | None = None):
    raw = dict(raw or {}, id="probe", walls={"wall": 0})
    takes = raw.get("takes") or []
    t = Thing("probe", raw, "walls", body=body, takes=[takes] if isinstance(takes, str) else list(takes))
    placer = Placer(space, {"probe": t})
    return placer, t


def fit(space, body: Body, raw: dict | None = None, walls=None, hung: float | None = None) -> list:
    """Where a real thing fits against the room's walls: [{face, side, length, runs, longest}], the faces asked
    for (labels, ids, a side of the room) or every standing face."""
    placer, t = _probe(space, body, raw)
    want = set(walls or ())
    out = []
    for f in space.survey.faces:
        if f.low or (want and not ({f.label, f.id, side_of(f)} & want)):
            continue
        placer.tried.pop("probe", None)
        rs = runs(placer, t, f, hung=hung)
        out.append(dict(face=f.label, side=side_of(f), length=round(f.length, 2), runs=rs,
                        longest=round(max((b - a for a, b in rs), default=0.0), 2),
                        **({} if rs else {"why": placer.said("probe")})))
    return out


def plan(space, picture: Path | None = None) -> dict:
    """The room as an author needs it, in the plan's metres."""
    sc, sv = space.scene, space.survey
    placer, t = _probe(space, Body.box("probe", *PROBE))
    faces = []
    for f in sv.faces:
        j = f.to_json()
        row = dict(face=f.label, side=side_of(f), length=j["length"], floor=j["floor"], on=f.surface,
                   height=j["height"], a=j["a"][:2], b=j["b"][:2], floor_before=j["floor_before"])
        if f.low:
            row["low"] = True     # a kerb or a rail: nothing stands against it
        else:
            row["free"] = runs(placer, t, f)
            row["free_m"] = round(sum(b - a for a, b in row["free"]), 2)
        if j["openings"]:
            row["openings"] = j["openings"]
        faces.append(row)
    walls: dict = {}   # the faces of one straight wall together: same floor, same way, same line
    for f, row in zip(sv.faces, faces):
        if f.low:
            continue
        off = float(np.asarray(f.a) @ np.asarray(f.into))
        key = (f.surface, row["side"], round(off / 0.2))
        w = walls.setdefault(key, dict(side=row["side"], on=f.surface, faces=[], length=0.0, free_m=0.0))
        w["faces"].append(f.label)
        w["length"] = round(w["length"] + row["length"], 2)
        w["free_m"] = round(w["free_m"] + row["free_m"], 2)
    floors = [dict(id=s.id, kind=s.kind, z=round(float(s.z), 2), area=round(float(len(s.ij)) * 0.0025, 1),
                   middle=[round(float(v), 2) for v in sv.centre(s.ij).mean(0)])
              for s in sv.surfaces if s.kind != "ledge"]
    points = {}
    for name in space.datums():
        p = space.datum(name)
        if p is not None:
            points[name] = [round(float(v), 2) for v in p[:3]]
    kept = [dict(id=k.id, kind=k.kind, at=[round(float(v), 2) for v in k.centre],
                 size=[round(float(2 * v), 2) for v in k.half]) for k in space.kept]
    standing = []
    for pid, p in space.standing.items():
        lo, hi = p.box()
        standing.append(dict(id=pid.split(".")[-1], what=p.body.name, at=[round(float(v), 2) for v in (lo + hi) / 2],
                             size=[round(float(v), 2) for v in hi - lo],
                             tops=[dict(z=round(float(lo[2] - p.body.lo[2] + tp.z), 2), area=round(float(tp.area), 2))
                                   for tp in p.body.tops if tp.area >= 0.03][:6]))
    reserves = [dict(role=q["role"], kind=q["kind"], at=[round(float(v), 2) for v in q["position"][:3]],
                     size=[round(float(v), 2) for v in q["extent"][:3]], **({"on": q["on"]} if q.get("on") else {}))
                for q in space.reserves]
    out = dict(place=sc.place, room=sc.room, units="metres; x east, y north, z up; angles degrees",
               probe=dict(size=list(PROBE), means="`free` is where a crate this size stands against the face"),
               floors=floors, walls=sorted(walls.values(), key=lambda w: (w["on"], w["side"], -w["length"])),
               faces=faces, points=points, reserves=reserves, kept_free=kept, standing=standing,
               doors=[dict(id=d["id"].split(".")[-1], at=[round(float(v), 2) for v in d["at"]]) for d in sc.doors],
               fingerprint=sc.fingerprint(), unread=sc.unread)
    if picture is not None:
        draw_plan(space, out, picture)
    return out


def draw_plan(space, pl: dict, path: Path) -> None:
    """One picture a floor: the survey's drawing with what is kept free, what stands and each face's free runs."""
    from . import draw
    sv = space.survey
    for s in [s for s in sv.surfaces if s.kind != "ledge"]:
        def extra(d, to_px, s=s):
            for k in space.kept:
                if abs(k.centre[2] - k.half[2] - s.z) > 1.2:
                    continue
                c, h = k.centre[:2], k.half[:2]
                y = math.radians(k.yaw)
                R = np.array([[math.cos(y), -math.sin(y)], [math.sin(y), math.cos(y)]])
                ring = [to_px(*(c + R @ (np.array(v) * h))) for v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                d.polygon(ring, outline=(0, 140, 60))
            for row in pl["standing"]:
                if abs(row["at"][2] - row["size"][2] / 2 - s.z) > 1.2:
                    continue
                (x, y), (w, h) = row["at"][:2], row["size"][:2]
                d.rectangle([*to_px(x - w / 2, y + h / 2), *to_px(x + w / 2, y - h / 2)], outline=(120, 60, 160), width=2)
            for row in pl["faces"]:
                if row["on"] != s.id:
                    continue
                f = sv.face(row["face"])
                for u0, u1 in row.get("free") or []:
                    a = np.asarray(f.a) + np.asarray(f.tan) * max(u0, 0) + np.asarray(f.into) * 0.1
                    b = np.asarray(f.a) + np.asarray(f.tan) * min(u1, f.length) + np.asarray(f.into) * 0.1
                    d.line([to_px(*a), to_px(*b)], fill=(240, 170, 0), width=3)
        draw.plan(sv, [s.id], path.with_name(f"{path.stem}.{s.id}{path.suffix}"), extra)


def sizes(things: list) -> list:
    """Each thing as it will stand: how much wall it takes with its back to one, how deep and how tall it is, the
    side a person uses it from, its tops, and whether the library offers it."""
    from . import assets
    from .run import bodies_of
    bodies, meas, wrong = bodies_of(things)
    out = []
    for t in things:
        tid = t["id"]
        row = dict(id=tid, base=t.get("base"))
        if tid not in bodies:
            row["cannot"] = wrong.get(tid) or "no shape read"
            out.append(row)
            continue
        b = bodies[tid]
        front = t.get("front") or b.front or "-y"
        w, d, h = (float(v) for v in b.hi - b.lo)
        along, deep = (d, w) if front in ("+x", "-x") else (w, d)
        row.update(what=b.name, along_wall=round(along, 2), deep=round(deep, 2), tall=round(h, 2), front=front,
                   stands="flat on the floor" if b.flat else "soft, lies as the floor lies" if b.soft
                   else "on one underside" if b.slab else "on feet",
                   falls=b.moving,   # the game moves it: it rests on something, it is never hung
                   tops=[dict(z=round(float(tp.z - b.lo[2]), 2), area=round(float(tp.area), 2),
                              size=[round(float(tp.hi[k] - tp.lo[k]), 2) for k in (0, 1)])
                         for tp in b.tops if tp.area >= 0.02][:6])
        try:
            a = assets.asset(t["base"]) if t.get("base") else None
            if a is not None:
                row.update(kind=a.kind, wall_made=a.wall_made, hangs=a.hangs, seen_used=a.seen,
                           used_by=[m["use"] for m in a.rec.markers][:4])
            elif t.get("base"):
                row["library"] = assets.why_excluded(t["base"]) or "not in the library"
        except Exception as e:   # the library is not built on this machine: the shape's own measures stand
            row["library"] = f"not read: {type(e).__name__}"
        out.append(row)
    return out


def say_plan(pl: dict) -> str:
    """The plan in lines a person reads."""
    L = [f"{pl['place']} {pl['room']}: {pl['units']}"]
    L.append("floors: " + "; ".join(f"{s['id']} {s['kind']} z {s['z']} {s['area']} m2 about {s['middle']}"
                                    for s in pl["floors"]))
    L.append(f"wall faces (free = where a {pl['probe']['size']} crate stands, metres from end a):")
    for r in pl["faces"]:
        if r.get("low"):
            continue
        L.append(f"  {r['face']:<5} {r['side']} wall  {r['length']:>5.2f} m  on {r['on']} z {r['floor']:>6.2f}  "
                 f"tall {r['height']:.1f}  floor before {r['floor_before']}  free {r['free_m']:.2f} m {r['free']}  "
                 f"a {r['a']} b {r['b']}")
    L.append("walls (the faces of one straight wall together):")
    for w in pl["walls"]:
        L.append(f"  {w['side']} wall on {w['on']}: {w['length']:.2f} m, free {w['free_m']:.2f} m, faces "
                 + " ".join(w["faces"]))
    L.append("points a relation may take: " + "; ".join(f"{k} {v}" for k, v in pl["points"].items()))
    if pl["reserves"]:
        L.append("the kit's reserves (fills / takes): " + "; ".join(
            f"{q['role']} ({q['kind']}) at {q['at']} size {q['size']}" for q in pl["reserves"]))
    L.append(f"kept free: {len(pl['kept_free'])} boxes (people at stations, ways, doorways, views): "
             + "; ".join(sorted({k['id'] for k in pl['kept_free']}))[:1500])
    for r in pl["standing"]:
        L.append(f"  stands: {r['id']} {r['what']} at {r['at']} size {r['size']}"
                 + (f" tops {r['tops']}" if r["tops"] else ""))
    return "\n".join(L)


def write(d: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(d, indent=1))
