"""Any furnished interior drawn as our furnished rooms are drawn, and what is in it counted: one of the game's own, one of a mod's or
one of ours, so a mark given to a picture of ours can be held against what the same preview makes of Skyrim's own rooms.

    python -m tools.places.placing cell --source <source id> <cell> [--out DIR]        a room of a source (extract.py), whole
    python -m tools.places.placing cell <place> <room> [--ops ops.json] [--out DIR]    a room of ours, with what a run placed

Writes view1.jpg, view2.jpg (the eyes of picture.shots, the look's lit stills, as rooms.py takes them) and count.json:
pieces of furniture, small and loose things, how many lie on each top that has any, lights, and how much floor shows.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

LOOSE = {"MISC", "INGR", "ALCH", "WEAP", "BOOK", "ARMO", "AMMO", "KEYM", "SLGM", "SCRL", "LVLI", "APPA"}      # what a player takes
SMALL = 0.5        # a thing no side of which is longer is a small one
SHELL = {"door", "actor", "marker", "trigger", "light", "effect", "sound"}


def tops(low: np.ndarray, rays, owner, ids: list, me: list) -> list:
    """What each small thing lies on: the id of the piece under its lowest point, None where that is the room's own fabric."""
    out = []
    for p, i in zip(low, me):
        t, prim, _n = rays.cast(np.array([p + [0, 0, 0.03]]), np.array([[0.0, 0.0, -1.0]]), 0.2)
        k = int(owner[int(np.ravel(prim)[0])]) if np.ravel(prim)[0] >= 0 else -1
        out.append(ids[k] if k >= 0 and ids[k] != i else None)
    return out


def count(space, bases: dict) -> dict:
    from .geom import Rays
    sc = space.scene
    box = {p.id: (p.render.reshape(-1, 3).min(0), p.render.reshape(-1, 3).max(0)) for p in sc.pieces}
    kind = {p["id"]: p for p in sc.look}
    base = {i: bases.get((kind.get(i) or {}).get("base")) or {} for i in box}
    side = {i: float((b[1] - b[0]).max()) for i, b in box.items()}
    small = [i for i in box if side[i] < SMALL]
    loose = [i for i in box if base[i].get("type") in LOOSE]
    big = [p for p in sc.pieces if side[p.id] >= SMALL and p.id not in loose]
    on: dict = {}
    if big:
        rays = Rays(np.concatenate([p.render for p in big]))
        owner = np.concatenate([np.full(len(p.render), n) for n, p in enumerate(big)])
        lying = [i for i in box if i in small or i in loose]
        low = np.array([[*((box[i][0] + box[i][1]) / 2)[:2], box[i][0][2]] for i in lying]) if lying else np.zeros((0, 3))
        for i, t in zip(lying, tops(low, rays, owner, [p.id for p in big], lying)):
            if t:
                on.setdefault(t, []).append(i)
    floors = [s for s in space.survey.surfaces if s.kind == "floor" and s.area >= 3]
    held = {i for q in on.values() for i in q}
    built = [i for i in box if (i in small or i in loose) and i not in held and floors and min(abs(box[i][0][2] - s.z) for s in floors) > 0.25]
    free = covered = 0
    for s in floors:
        q = space.survey.centre(s.ij)
        up = np.zeros(len(q), bool)
        if big:
            t, _p, _n = rays.cast(np.column_stack((q, np.full(len(q), s.z + 0.02))), np.tile([0.0, 0.0, 1.0], (len(q), 1)), 1.6)
            up = np.isfinite(t) & (t < 1.6)
        free, covered = free + int((~up).sum()), covered + int(up.sum())
    lit = [p for p in sc.look if (p.get("kind") == "light" or (bases.get(p.get("base")) or {}).get("type") == "LIGH")]
    area = round(sum(s.area for s in floors), 1)
    return dict(floor_m2=area, furniture=len(big), small=len(set(small) | set(loose)), loose=len(loose), models=len({p.model for p in sc.pieces}),
                tops_with_things=len(on), things_a_top=round(sum(map(len, on.values())) / len(on), 1) if on else 0, most_on_a_top=max(map(len, on.values()), default=0), small_on_walls_and_built_tops=len(built),
                lights=len(lit), things_a_10m2=round(10 * len(box) / max(area, 1), 1), floor_bare=round(free / max(free + covered, 1), 2))


def floor_seen(space, pic, shot: dict) -> float:
    """The share of a still that is bare floor."""
    from . import picture
    o = np.asarray(space.scene.origin, float)
    eye, to = ((np.asarray(shot[k], float) - o) / picture.UNITS for k in ("eye", "to"))
    f = (to - eye) / np.linalg.norm(to - eye)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    x, y = (q.reshape(-1, 1) for q in np.meshgrid(np.linspace(-1, 1, 160), np.linspace(1, -1, 116)))
    s = np.tan(np.radians(42.0))
    d = f + x * s * r + y * s * 116 / 160 * np.cross(r, f)
    d /= np.linalg.norm(d, axis=1)[:, None]
    far, nor, _c, who = pic.look(np.tile(eye, (len(d), 1)), d)
    z = eye[2] + d[:, 2] * np.where(np.isfinite(far), far, 0)
    flat = [q.z for q in space.survey.surfaces if q.kind == "floor"]
    low = np.abs(z[:, None] - np.array(flat)[None]).min(1) < 0.08 if flat else np.zeros(len(z), bool)
    return round(float((np.isfinite(far) & (who == -1) & (np.abs(nor[:, 2]) > 0.7) & low).mean()), 2)


def read(place: str, room: str, ops: Path | None, out: Path) -> int:
    """In the kit's interpreter: the eyes and the count, into count.json."""
    from tools.places.draft_bundle import catalogue

    from . import picture, scene
    from .space import Space
    said = [dict(o, n=n + 1) for n, o in enumerate(json.loads(ops.read_text()))] if ops else None
    sp = Space(scene.gather(place, room, said))
    boxes = {p.id: (p.render.reshape(-1, 3).min(0), p.render.reshape(-1, 3).max(0)) for p in sp.scene.pieces}
    shots, pic = picture.shots(sp, {}, boxes), picture.Picture(sp, {})
    got = dict(count(sp, catalogue()), place=place, room=room, shots=[dict(eye=s["eye"], to=s["to"], shown=len(s["shown"]), floor=floor_seen(sp, pic, s)) for s in shots])
    out.mkdir(parents=True, exist_ok=True)
    (out / "count.json").write_text(json.dumps(got, indent=1))
    print(json.dumps(got))
    return 0


def main(argv: list) -> int:
    def opt(name):
        return argv[argv.index(name) + 1] if name in argv else None
    if source := opt("--source"):
        from tools.places.look import srcview
        place, room = srcview.prepare(source), argv[argv.index("--source") + 2]
        os.environ.update(srcview.env())
    else:
        place, room = argv[:2]
    out = Path(opt("--out") or Path.home() / ".argonia/scratch/cell" / place / room).resolve()
    ops = ["--ops", opt("--ops")] if opt("--ops") else []
    r = subprocess.run([sys.executable, "-m", "tools.places.placing", "count", place, room, *ops, "--out", str(out)])
    if r.returncode:
        return r.returncode
    from . import rooms
    if ops:
        rooms._look(place, "reset")
        rooms._look(place, "in", room, "op", opt("--ops"))
    lost = []
    for k, s in enumerate(json.loads((out / "count.json").read_text())["shots"]):
        still, bad = rooms.shoot(place, room, s, out / f"view{k + 1}.jpg")
        print(still or f"view {k + 1}: {bad}")
        lost += bad
    return int(bool(lost))
