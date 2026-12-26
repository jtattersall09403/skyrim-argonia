"""No thing of ours stands through the room it is in: `placing walled <place> [--rooms A,B] [--ease] [--again]`, read from the place files (`--ease`:
each is moved the least way that clears it, FAR at most, what a shell made again asks of a room whose furniture stands; `--again`: the rooms still at
fault are placed again at the next run).

What the run asks of a pose (`space.Space.cuts`) is asked again of what is written: an edge of the thing's drawn triangles through a face of the room, or an
edge of the room through the thing. A room placed by an older search, moved by hand or whose shell was made again is found by it, so that only that room is
placed again. A thing lying on another is asked too. Bounds first: only the room's faces whose own boxes reach the thing's are looked at."""
from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import clash
from .borne import drawn, stood
from .hung import frames
from .hung import hanging as _hanging

hanging = lru_cache(maxsize=None)(_hanging)
FOOT = 0.04        # m over its lowest point a standing thing is let into what it stands on
HOOK = 0.12        # m of a hung thing's top
EASE, FAR = 0.5, 2.0       # m: how far a thing is looked for a clear place by the centimetre, and by the hand beyond that
CLEAR = 0.012      # m: as deep as a moved thing may still touch the wall, less than DEEP by which it is judged
WALLED = "a thing stands through a wall"
DEEP = 0.03        # m a thing reaches past the face: less is its back let into the plaster


def world(r: dict) -> np.ndarray | None:
    """A row's drawn triangles where it stands, in metres."""
    from tools.places import xform
    t = drawn(r["base"])
    if t is None:
        return None
    M = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale") or 1.0), float)
    return ((t.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / 70).reshape(-1, 3, 3)


@lru_cache(maxsize=None)
def free(base: str) -> bool:
    """What may go into the room: a cloth or a heap, which lies as what is under it does; a cord or a chain, made fast in the roof; and what grows, its root in the
    floor, unless it is a bunch hung up. A pot's frame stands among a built hearth's stones, which `hangs` judges."""
    from tools.places import interiors
    from tools.places.draft_bundle import catalogue
    b = catalogue().get(base) or {}
    return bool(base in {q["base"] for v in frames().values() for q in v} or interiors.soft(b) or re.search(r"(cord|rope|chain)\d*$", str(b.get("edid") or ""), re.I) or b.get("kind") == "plant" and base not in hanging())


def built(r: dict, t: np.ndarray) -> bool:
    """A piece of the room itself that we set (a wreck's fallen planks): it meets the rest of the room as its builder joins it."""
    from tools.places import layout
    from tools.places.draft_bundle import catalogue
    b = catalogue().get(r["base"]) or {}
    return bool(re.search(r"plank|beam|rubble", str(b.get("edid") or ""), re.I) or layout.architecture({"kind": r.get("kind") or b.get("kind"), "edid": b.get("edid")}, t))


def faces(rows: list) -> tuple[np.ndarray, np.ndarray, list]:
    """(the room itself, whose each face is, their names): a kit's own pieces, or in any other room those known as its architecture."""
    from tools.places import layout
    from tools.places.draft_bundle import catalogue
    cat, out, who = catalogue(), [], []
    whole = any(r.get("kit") for r in rows)
    for r in rows:
        b = cat.get(r["base"]) or {}
        if r.get("layout") or whole and not r.get("kit") or str(b.get("model") or "").lower().startswith("effects/") or (t := world(r)) is None:
            continue
        if str(b.get("type") or "").upper() not in ("DOOR", "LIGH", "CONT", "FURN") and layout.architecture({"kind": r.get("kind") or b.get("kind"), "edid": b.get("edid")}, t):
            out.append(t)
            who.append(f"{r['id'].split('.')[-1]} {b.get('edid')}")
    return (np.concatenate(out), np.repeat(np.arange(len(out)), [len(t) for t in out]), who) if out else (np.zeros((0, 3, 3)), np.zeros(0, int), who)


def through(rows: list) -> list:
    """[(row, how many edges cross, what of the room)] of the things of ours that stand through the room."""
    from .geom import Rays
    (fab, own, who), out = faces(rows), []
    lo, hi = (fab.min(1), fab.max(1)) if len(fab) else (None, None)
    for r in rows if len(fab) else ():
        if not r.get("layout") or free(r["base"]) or (t := world(r)) is None or built(r, t):
            continue
        a, b = t.min((0, 1)), t.max((0, 1))
        if r["base"] in hanging():          # its hook is let into the beam it hangs from
            b = b - [0, 0, HOOK]
        at = ((lo <= b) & (hi >= a)).all(1)
        near = fab[at]
        if not len(near):
            continue
        floor = a[2] + FOOT
        cut = lambda q: clash.through(t, Rays(q), tol=DEEP, floor=floor, box=(a - 1e-3, b)) + clash.through(q, Rays(t), tol=DEEP, floor=floor, box=(a - 1e-3, b))  # noqa: B023 - asked at once
        if n := cut(near):
            each = {k: cut(near[own[at] == k]) for k in np.unique(own[at])}
            out.append((r, n, who[max(each, key=each.get)]))
    return out


def shell(place: str, room: str) -> str:
    """A kit's room as it is built now: one made again under the same rows is another room to what stands in it."""
    from tools.places import kit_intake

    from . import roomkey
    d = kit_intake.room_dir(place, room)
    return roomkey._sha([roomkey._of(d / "atlas" / n) for n in ("city.json", "city0.bin")])[:12] if d else "-"


def of_rooms(place: str, rooms: list | None = None) -> dict:
    """{room: [each thing through its walls, in words]} of a place's placed rooms. A room whose rows and shell are what they were is not read again."""
    from tools.places.draft_bundle import catalogue

    from . import roomkey
    root = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces"
    f, code = Path.home() / ".argonia/scratch/furnish" / place / "walled.json", roomkey._sha(Path(__file__).read_bytes(), (Path(__file__).parent / "clash.py").read_bytes())[:12]
    kept, out = json.loads(f.read_text()) if f.exists() else {}, {}
    for q in sorted(root.glob("*/refs.jsonl")):
        n = q.parent.name
        if n == "exterior" or rooms is not None and n not in rooms or '"layout"' not in q.read_text():
            continue
        key = f"{roomkey.rows(place, n)}.{shell(place, n)}.{code}"
        if (kept.get(n) or {}).get("key") != key:
            kept[n] = dict(key=key, through=[f"{r['id'].split('.')[-1]} {(catalogue().get(r['base']) or {}).get('edid')} stands through {what} ({k} edges)" for r, k, what in through(stood(q))])
        out[n] = kept[n]["through"]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(kept))
    return out


def eased(rows: list, r: dict, own: list = ()) -> list | None:
    """The least way (m, across the floor) that takes a thing, and `own` that lies on it, out of the wall it is let into and into nothing it did not touch."""
    from .geom import Rays
    t, (fab, _own, _who) = world(r), faces(rows)
    a, b = t.min((0, 1)), t.max((0, 1))

    def near(q):
        return q[((q.min(1) <= b + FAR) & (q.max(1) >= a - FAR)).all(1)]

    def cuts(q, of):
        lo, hi = q.min((0, 1)), q.max((0, 1))
        return clash.through(q, Rays(of), tol=CLEAR, floor=a[2] + FOOT) + clash.through(of, Rays(q), tol=CLEAR, floor=a[2] + FOOT, box=(lo - 1e-3, hi)) if len(of) else 0
    wall, foot = near(fab), np.array([[x, y, a[2] + 0.2] for x in (a[0] + 0.03, (a[0] + b[0]) / 2, b[0] - 0.03) for y in (a[1] + 0.03, (a[1] + b[1]) / 2, b[1] - 0.03)])
    under = Rays(wall)

    def stands(v) -> int:
        return int((np.abs(under.cast(foot + v, np.tile([0.0, 0.0, -1.0], (len(foot), 1)))[0] - 0.2) < FOOT).sum())
    stood_on = stands(np.zeros(3))
    beside = [n for q in rows if q is not r and q not in own and not q.get("kit") and q.get("base") and np.linalg.norm(np.asarray(q["pos"], float) / 70 - (a + b) / 2) < 6
              and not free(q["base"]) and (w := world(q)) is not None and len(n := near(w))]
    was = [cuts(t, n) for n in beside]
    for d in [*np.arange(0.01, EASE, 0.01), *np.arange(EASE, FAR, 0.1)]:
        for k in range(16):
            v = np.array([np.cos(k * np.pi / 8), np.sin(k * np.pi / 8), 0.0]) * d
            if stands(v) >= stood_on and not cuts(t + v, wall) and all(cuts(t + v, n) <= o for n, o in zip(beside, was)):
                return v.tolist()
    return None


def ease(place: str, rooms: list) -> None:
    """Each thing through a wall of these rooms set clear of it, with what lies on it; the rows' places alone are written."""
    root = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces"
    for n in rooms:
        f = root / n / "refs.jsonl"
        rows, text = stood(f), f.read_text()
        for r, _k, what in through(rows):
            v = eased(rows, r, own := laden(rows, r))
            print(f"{n} {r['id'].split('.')[-1]}: " + (f"{np.linalg.norm(v) * 100:.0f} cm clear of {what}" if v else f"no way under {FAR} m"))
            for q in [r, *own] if v else ():
                line = next(w for w in text.splitlines() if f'"id":"{q["id"]}"' in w)
                row = json.loads(line)
                q["pos"] = row["pos"] = [round(p + 70 * d, 2) for p, d in zip(row["pos"], v)]
                text = text.replace(line, json.dumps(row, ensure_ascii=False, separators=(",", ":")))
        f.write_text(text)


def laden(rows: list, r: dict) -> list:
    """What of ours lies on it or in it."""
    t = world(r)
    a, b = t.min((0, 1)), t.max((0, 1))
    at = [np.asarray(q["pos"], float) / 70 for q in rows]
    return [q for q, p in zip(rows, at) if q is not r and q.get("layout") and (a[:2] < p[:2]).all() and (p[:2] < b[:2]).all() and a[2] + FOOT < p[2] < b[2] + 0.1]


def send_back(place: str, rooms: list) -> None:
    """These rooms are placed again at the next run, whatever they were laid by, and no other is."""
    log = Path.home() / ".argonia/scratch/furnish" / place / "rooms.jsonl"
    last = {r["room"]: r for r in map(json.loads, log.read_text().splitlines())} if log.exists() else {}
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as h:
        for n in rooms:
            if (last.get(n) or {}).get("verdict") != WALLED:
                h.write(json.dumps(dict(last.get(n) or {}, room=n, stamp="-", verdict=WALLED)) + "\n")


def main(argv: list) -> int:
    got = of_rooms(argv[0], argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None)
    bad = {n: w for n, w in got.items() if w}
    if "--ease" in argv and bad:
        ease(argv[0], list(bad))
        got = of_rooms(argv[0], list(got))
        bad = {n: w for n, w in got.items() if w}
    for n, w in bad.items():
        print("\n".join(f"{n} {q}" for q in w))
    if "--again" in argv:
        send_back(argv[0], list(bad))
    print(f"{argv[0]}: {sum(map(len, bad.values()))} things through a wall, in {len(bad)} of {len(got)} rooms placed: {','.join(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
