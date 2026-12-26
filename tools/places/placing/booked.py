"""The book shelves of rooms that stand already, filled with books where a board is bare.

    python -m tools.places.placing books <place> [--rooms A,B] [--write]

A run that writes rooms does the same for them itself (rooms.py). Every other thing stays as it is. The books stand side
by side with their spines out, or lie in low piles where the board above is too near for that: of the 1,937 plain books
loose in Skyrim.esm 1,181 lie flat and most of the rest stand."""
from __future__ import annotations

import copy
import json
import math
import re
from functools import cache
from pathlib import Path

import numpy as np

from tools.places import layout

from . import fast, lay
from .body import Body

HERE = Path(__file__).parent
UNIT = 70.0
PILE = 1, 4       # books in a pile, by its number
RUN = 3, 8        # books in a run that stands
PROUD = 3         # cells (cm) a book may stand proud of its board: a case 25 cm deep inside holds a book of 27
EDGE = 5          # cells of a board's edge where another thing may touch it and the board be bare
LYING = 0.25      # how many of the places on a board a pile takes where a run would stand too
GAP = 0.05, 0.35  # m left bare after each run or pile, by its number
BORNE = 0.8       # of a book's underside rests on the board or the book under it
STOOD = (90.0, 0.0, 0.0)      # the turn that stands a book of Skyrim's on its lower edge
# plain books of Skyrim.esm: no script on their records, so none starts a quest, teaches a skill or a spell; none of Skyrim itself
BOOKS = tuple("Skyrim.esm:" + b for b in (
    "01ACB9 01ACBA 01ACBB 01ACBC 01ACE7 01ACE8 01AFD7 01AFFC 01ACEF 0F699D 01ACD5 01ACCD 01ACDF 01ACD2 01B26E 01B22B 01B22D "
    "01B25A 01ACDB 01ACC7 01ACFC 01ACF2 01ACF0 01AD09 01AD18 01B239 01B238 01ACEA 01ACCB 01ACD4 03010A 01B262").split())


@cache
def cases() -> frozenset:
    """The bases that are made for books: each make of the pieces whose word says so."""
    out = set()
    for f, at in (("words_dressing.json", None), ("words.json", "pieces")):
        d = json.loads((HERE / f).read_text())
        for w, v in (d[at] if at else d).items():
            if isinstance(v, dict) and v.get("kind") == "shelf" and re.search(r"\bbook", w):
                out |= {b for b in [v.get("base"), *(v.get("makes") or {}).values()] if b}
    return frozenset(out)


def roomier(g) -> None:
    """The board with that much air before and behind it, so a book may stand a little proud of it; what stands at its back is still met."""
    g.h, g.first, g.ceil = (np.pad(A, PROUD, constant_values=v) for A, v in ((g.h, -np.inf), (g.first, -np.inf), (g.ceil, g.roof)))
    g.lo, g.shape = g.lo - PROUD, g.h.shape


def spine(flat) -> int:
    """Which side of a book lying as modelled its spine is on, -1 or +1 along x: the pages stand back from the boards on the others."""
    z = (flat.lo[2] + flat.hi[2]) / 2
    far = [float(np.ravel(flat.rays().reach(np.array([[s * 1.0, 0.0, z]]), (-s, 0.0, 0.0), 2.0))[0]) for s in (-1, 1)]
    return -1 if far[0] < far[1] else 1


def opening(g, ax: int) -> int:
    """The side of a board its things are taken from, -1 or +1 across it: the one with less standing along it."""
    tall = np.where(np.isfinite(g.h), g.h > g.z + 0.1, False)
    tall = tall if ax == 0 else tall.T
    k = tall.shape[1] // 2
    return -1 if tall[:, :k].sum() <= tall[:, k:].sum() else 1


def _set(g, body, yaw: float, ax: int, along: float, side: int):
    """A book put down with its near edge at `along`, as far in from the open side as it goes: [x, y, z, yaw], or None."""
    f = lay.form(body, yaw)
    n = g.shape[1 - ax] - int(f.n[1 - ax])
    for k in range(n + 1) if side > 0 else range(n, -1, -1):
        c = np.zeros(2)
        c[ax] = along - f.lo[ax] * lay.CELL
        c[1 - ax] = (g.lo[1 - ax] + k - f.lo[1 - ax]) * lay.CELL
        got = g.drop(f, c)
        if got is not None and got[2] and got[1] >= BORNE:
            g.put(f, c, got[0])
            return [float(c[0]), float(c[1]), got[0] + 0.001, yaw], along + float(f.size[ax])
    return None


def lines(g, of: list, tag) -> list:
    """Books along a board: [(base, tip, [x, y, z, yaw])]. `of`: (base, lying, standing). None is twice on a board while another is to be had."""
    roomier(g)
    lo, hi = lay._zone(g, None)
    ax = int(hi[1] - lo[1] > hi[0] - lo[0])
    side = opening(g, ax)
    at, k, out, left = float(lo[ax]), 0, [], []

    def take():
        nonlocal left
        left = left or sorted(of, key=lambda q: (bool(out) and q[0] == out[-1][0], lay.number(tag, len(out), q[0])))
        return left[0]

    while at < hi[ax]:
        k += 1
        base, flat, stood = take()
        # its spine, along x as modelled, to the open side
        yaw = ((90.0 if side > 0 else -90.0) if ax == 0 else (0.0 if side > 0 else 180.0)) - (0.0 if spine(flat) > 0 else 180.0)
        lies = lay.number(tag, k, "lies") < LYING and _set(copy.deepcopy(g), flat, yaw, ax, at, side)
        got = None if lies else next((q for i in range(6) if (q := _set(g, stood, yaw, ax, at + i * lay.CELL, side))), None)        # a little in from a post
        n = RUN if got else PILE
        many = n[0] + int(lay.number(tag, k, "many") * (n[1] - n[0] + 1))
        tip = STOOD if got else None
        if got is None and (got := _set(g, flat, yaw, ax, at, side)) is None:
            at += lay.CELL
            continue
        end = at
        for i in range(many):
            if i:
                base, flat, stood = take()
                got = _set(g, stood if tip else flat, yaw, ax, end if tip else at, side)
                if got is None:
                    break
            out.append((base, tip, got[0]))
            left = left[1:]
            end = got[1] if tip else max(end, got[1])
        at = end + GAP[0] + (GAP[1] - GAP[0]) * lay.number(tag, k, "gap")
    return out


def middle(m: dict) -> np.ndarray:
    """Where a shape's own middle and underside (layout.shape_of) are from its model's origin, in metres."""
    return np.array([*(np.asarray(m["lo"][:2], float) + np.asarray(m["hi"][:2], float)) / 2, float(m["lo"][2])]) / UNIT


def reaching(case: dict, rows: list, mid, shape, of) -> np.ndarray:
    """The real triangles of everything of the room that comes into the case's own space, in the case's frame (metres)."""
    c, s = math.cos(case["rot"][2]), math.sin(case["rot"][2])
    R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])       # the room's turn undone: a ref turns clockwise
    lo, hi = shape.lo - 0.05, shape.hi + 0.05
    far = float(np.linalg.norm(np.maximum(np.abs(lo), np.abs(hi))))
    out = [np.zeros((0, 3, 3))]
    for r in rows:
        if r is case or r.get("removed"):
            continue
        try:
            m = of(r["base"])
        except SystemExit:          # a light, a marker: nothing to be met
            continue
        k = float(r.get("scale") or 1)
        gap = np.linalg.norm(np.asarray(r["pos"], float) - case["pos"]) / UNIT
        if gap > far + k * float(np.linalg.norm(np.maximum(np.abs(m["lo"]), np.abs(m["hi"])))) / UNIT + 0.1:
            continue
        T = (layout.world_tris(r, m) - np.asarray(case["pos"], float) / UNIT) @ R.T - mid
        out.append(T[(T.max(1) >= lo).all(1) & (T.min(1) <= hi).all(1)])
    return np.concatenate(out)


def bare(g, near: np.ndarray) -> bool:
    """Whether nothing of the room is on this board, or passes over it; what only touches its edge is stood clear of."""
    top = min(g.roof, g.z + 0.4) - 0.01
    low = np.full(g.shape, np.inf)
    fast.lowest(near, lay.CELL / 2, g.z + 0.004, top, lay.CELL, g.lo, low)
    met = np.isfinite(low)
    if met[EDGE:-EDGE, EDGE:-EDGE].sum() > 3:
        return False
    g.h, g.first = np.where(met, top, g.h), np.where(met, top, g.first)
    return True


def filled(room: str, rows: list, body=None, measured=None) -> list:
    """The new refs of a room: books along each bare board of each book case."""
    body = body or (lambda b, tip=None: Body.of(b, tip))
    measured = measured or cache(layout.measure)
    out, of = [], None
    for case in rows:
        if case["base"] not in cases() or case.get("removed") or abs(float(case.get("scale") or 1) - 1) > 1e-3 or any(abs(v) > 0.01 for v in case["rot"][:2]):
            continue
        of = of or [(b, body(b)[1], body(b, STOOD)[1]) for b in BOOKS]
        yaw = -case["rot"][2]
        c, s = math.cos(yaw), math.sin(yaw)
        m, shape = body(case["base"])
        mid = middle(m)
        near = reaching(case, rows, mid, shape, measured)
        for n, g in enumerate(lay.boards(shape)):
            if not bare(g, near):
                continue
            for i, (base, tip, (x, y, z, turn)) in enumerate(lines(g, of, [case["id"], n])):
                x, y, z = x + mid[0], y + mid[1], z + mid[2]
                at = [case["pos"][0] / UNIT + x * c - y * s, case["pos"][1] / UNIT + x * s + y * c, case["pos"][2] / UNIT + z, yaw + math.radians(turn)]
                ref = layout.ref_of(dict(base=base, kind="clutter", **({"tip": list(tip)} if tip else {})), dict(position=at), body(base)[0])
                out.append(dict(id=layout.ref_id(room, f"{case['id']}~books.{n}.{i}"), **ref, layer="place", flags=[], layout=room,
                                seat=dict(mode="free", dz=0.0), why="what a book case is for", tier="AGENT_INVENTED"))
    have = {r["id"] for r in rows}
    return [r for r in out if r["id"] not in have]


def level(place: str, only) -> int:
    """The bare boards of these rooms filled (the rooms run, after it has written them)."""
    return main([place, "--rooms", ",".join(only), "--write"]) if only else 0


def main(argv: list[str]) -> int:
    root, total = Path(__file__).resolve().parents[3] / "newworld/places" / argv[0] / "spaces", 0
    rooms = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    for f in sorted(root.glob("*/refs.jsonl")):
        if f.parent.name == "exterior" or rooms and f.parent.name not in rooms:
            continue
        text = f.read_text()
        if new := filled(f.parent.name, [json.loads(q) for q in text.splitlines() if q.strip()]):
            total += len(new)
            print(f"{f.parent.name}: {len(new)} books", flush=True)
            if "--write" in argv:
                f.write_text(text.rstrip("\n") + "\n" + "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in new))
    print(f"{argv[0]}: {total} books {'put on' if '--write' in argv else 'wanted for'} bare boards")
    return 0 if "--write" in argv or not total else 1
