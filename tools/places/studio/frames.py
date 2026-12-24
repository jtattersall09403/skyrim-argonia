"""The frame a piece of studio work was made in, and its conversion to the world's current frame
(docs/design/place-studio.md, "The frame of the owner's work"; docs/design/world-origin.md).

The world's origin can move (`python -m tools.newworld.origin`). Work kept on a tablet cannot be relabelled where it
lies, so every save, op and note the page writes carries the frame it was made in:

    "frame": {"space": "exterior", "pos": [shift_dx * 4096, shift_dy * 4096], "commit": "<place files' sha>"}

The stamp is the origin's shift written as a world position in the exterior, so the origin tool's own mover for
studio saves and notes (origin.STORES, m_place_tree) moves it with the positions it stamps: a stored file is always
self-consistent, whatever moves ran over it. The server converts only what arrives from a browser, never a stored
file, and by the origin tool's own movers (one rule): a body stamped at another frame is moved by exactly the
difference. A body with no stamp (a page or a tablet's store from before stamps) is decided by evidence: its exterior
positions are tested against the place's committed extent in the current frame and at each earlier shift the server
has known; exactly one fit converts it, none or several keep it whole in a quarantine file and say so."""
from __future__ import annotations

import json
import time
from pathlib import Path

from tools.newworld import origin

CELL = origin.CELL
PAD = 12 * CELL            # around the place's committed extent: a hand move stays well within it; a move of the
                           # origin (tens of cells) never does
STORE = {s.name: s for s in origin.STORES}
SAVES, NOTES = STORE["studio saves"], STORE["studio notes"]


def current(sources: Path) -> tuple[int, int]:
    """The world's shift in cells, read fresh (the origin may move while the server runs)."""
    try:
        s = json.loads((sources / "world_origin.json").read_text())["shift_cells"]
        return int(s[0]), int(s[1])
    except (FileNotFoundError, KeyError, ValueError):
        return 0, 0


def stamp(shift: tuple[int, int], commit: str | None = None) -> dict:
    f = {"space": "exterior", "pos": [shift[0] * CELL, shift[1] * CELL]}
    return f | ({"commit": commit} if commit else {})


def shift_of(frame) -> tuple[int, int] | None:
    try:
        x, y = frame["pos"][:2]
        if x % CELL or y % CELL:
            return None
        return int(x) // CELL, int(y) // CELL
    except (TypeError, KeyError, ValueError, IndexError):
        return None


def known(out: Path, sources: Path) -> list[tuple[int, int]]:
    """Every shift the world has had that this server has seen, the source map's (0, 0) first; the current one is
    recorded here on every read, so the history grows as the origin moves."""
    p = out / "frames.json"
    try:
        seen = [tuple(s) for s in json.loads(p.read_text())["shifts"]]
    except (FileNotFoundError, KeyError, ValueError):
        seen = []
    cur = current(sources)
    want = list(dict.fromkeys([(0, 0), *seen, cur]))
    if want != seen:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"about": "every world origin shift (cells) the studio server has seen; "
                                          "tools/places/studio/frames.py", "shifts": [list(s) for s in want]}) + "\n")
    return want


def move(obj, by: tuple[int, int], store=SAVES):
    """obj moved by `by` cells with the origin tool's own mover for the store (its frame stamps with it)."""
    if by == (0, 0):
        return obj
    text = json.dumps(obj, ensure_ascii=False)
    e = origin.edits_of(store, text, origin.Shift(*by), "studio")
    return json.loads(e.apply(text))


def extent(place_dir: Path) -> tuple[float, float, float, float] | None:
    """The place's committed exterior refs' box, in the current frame (the files are moved with the origin). A view-only
    spot of the world (look --world: place.json `look_ring`, written in the current frame) with no laid piece in its
    ring is its ring: without it a spot of bare ground told no frame and its page never opened (2026-12-20, route
    335's start: 600 s, then "the place did not load")."""
    p = place_dir / "spaces" / "exterior" / "refs.jsonl"
    try:
        ring = json.loads((place_dir / "place.json").read_text(encoding="utf-8")).get("look_ring") or {}
    except (OSError, ValueError):
        ring = {}
    xs, ys = [], []
    try:
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                pos = json.loads(ln).get("pos")
                if isinstance(pos, list) and len(pos) >= 2:
                    xs.append(pos[0])
                    ys.append(pos[1])
    except FileNotFoundError:
        pass
    if not xs and ring.get("centre") and ring.get("radius_m"):
        (cx, cy), r = ring["centre"][:2], float(ring["radius_m"]) * 70.0
        return (cx - r, cy - r, cx + r, cy + r)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def points(obj, store=SAVES) -> list[tuple[float, float]]:
    """The exterior positions the store's mover would move: exactly what a conversion touches."""
    text = json.dumps(obj, ensure_ascii=False)
    e = origin.edits_of(store, text, origin.Shift(0, 0), "studio")
    out, last = [], None
    for _, _, old, _, kind, path in e.items:   # the mover adds each vector's x then its y
        if ".frame" in path:   # a stamp is not a position of the work
            continue
        if kind == "x":
            last = (path, float(old))
        elif kind == "y" and last and last[0] == path:
            out.append((last[1], float(old)))
            last = None
    return out


class Refused(Exception):
    def __init__(self, why: str, path: Path):
        super().__init__(why)
        self.path = path


def _inside(pts, box, by) -> bool:
    x0, y0, x1, y1 = box
    dx, dy = by[0] * CELL, by[1] * CELL
    return all(x0 - PAD <= x + dx <= x1 + PAD and y0 - PAD <= y + dy <= y1 + PAD for x, y in pts)


def unstamped_by(obj, place_dir: Path, shifts: list[tuple[int, int]], cur: tuple[int, int], store=SAVES):
    """The move that brings an unstamped body to the current frame, by evidence: (by, why) or (None, why)."""
    pts = points(obj, store)
    if not pts:
        return (0, 0), "no exterior positions: nothing to convert"
    box = extent(place_dir)
    if box is None:
        return None, "the place has no committed exterior to test the positions against"
    fits = {(cur[0] - s[0], cur[1] - s[1]) for s in shifts}
    fits = [by for by in fits if _inside(pts, box, by)]
    if len(fits) == 1:
        return fits[0], f"its positions fit the place at shift {tuple(c - b for c, b in zip(cur, fits[0]))}"
    return None, ("its positions fit the place in no frame the world has had" if not fits
                  else f"its positions fit the place in {len(fits)} frames")


def quarantine(out: Path, pid: str, kind: str, body, why: str) -> Path:
    p = out / "quarantine" / pid / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{kind}-{time.time_ns() % 10**6}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"why": why, "kind": kind, "place_id": pid, "body": body}, ensure_ascii=False, indent=1) + "\n")
    return p


def to_current(body: dict, *, pid: str, kind: str, out: Path, places: Path, sources: Path) -> tuple[dict, str]:
    """A body from a browser in the current frame, stamped: (body, what was done). Raises Refused (the body kept
    whole in quarantine) when an unstamped body fits no frame or several."""
    store = NOTES if kind == "note" else SAVES
    cur = current(sources)
    shifts = known(out, sources)
    body = dict(body)
    said = "current"
    if "frame" not in body:
        by, why = unstamped_by(body, places / pid, shifts, cur, store)
        if by is None:
            raise Refused(why, quarantine(out, pid, kind, body, why))
        body["frame"] = stamp((cur[0] - by[0], cur[1] - by[1]))
        said = f"unstamped; {why}"
    top = shift_of(body.get("frame"))
    if top is None:
        why = f"its frame stamp is not a whole number of cells: {body.get('frame')!r}"
        raise Refused(why, quarantine(out, pid, kind, body, why))
    if kind == "save" and isinstance(body.get("ops"), list):   # each op by its own stamp, else the save's
        ops = []
        for op in body["ops"]:
            if not isinstance(op, dict):
                ops.append(op)
                continue
            s = shift_of(op.get("frame")) if "frame" in op else top
            op = dict(op) if "frame" in op else dict(op) | {"frame": stamp(top)}
            if s is None:
                why = f"an op's frame stamp is not a whole number of cells: {op.get('frame')!r}"
                raise Refused(why, quarantine(out, pid, kind, body, why))
            ops.append(move(op, (cur[0] - s[0], cur[1] - s[1]), store))
        body["ops"] = ops
    rest = {k: v for k, v in body.items() if k != "ops"}
    moved = move(rest, (cur[0] - top[0], cur[1] - top[1]), store)
    if "ops" in body:
        moved["ops"] = body["ops"]
    if top != cur:
        said += f"; moved from shift {top} to {cur}"
    return moved, said


def bundle_shift(bdir: Path, place_dir: Path, out: Path, sources: Path) -> tuple[int, int] | None:
    """The frame a draft or ground bundle was built in: its own `frame` stamp, else by the same evidence as unstamped
    work (a ground bundle's anchor and either bundle's exterior refs, against the place's committed extent at each
    shift the world has had; a draft copies its ground's anchor, so only its refs speak for it). None when that
    cannot be told. `stamp_bundle` writes the answer into a bundle as it is built."""
    try:
        meta = json.loads((bdir / "bundle.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if meta.get("frame"):
        return shift_of(meta["frame"])
    pts = []
    a = meta.get("anchor")
    if meta.get("kind") == "ground":
        # the ground's anchor is the place's own centre; its refs are the world's round it, reaching cells beyond the
        # place's committed extent, so they say nothing of the frame
        if isinstance(a, list) and len(a) >= 2:
            pts.append((float(a[0]), float(a[1])))
        bdir = None
    try:
        if bdir is None:
            raise OSError
        with open(bdir / "spaces" / "exterior" / "refs.jsonl", encoding="utf-8") as f:
            for i, ln in enumerate(f):
                if i >= 400:
                    break
                p = json.loads(ln).get("pos")
                if isinstance(p, list) and len(p) >= 2:
                    pts.append((float(p[0]), float(p[1])))
    except (OSError, ValueError):
        pass
    box = extent(place_dir)
    cur = current(sources)
    if box is None and place_dir.is_dir():
        return cur          # a place with rooms and nothing outdoors yet: none of its files is in any frame but the world's
    if not pts or box is None:
        return None
    fits = [s for s in known(out, sources) if _inside(pts, box, (cur[0] - s[0], cur[1] - s[1]))]
    return fits[0] if len(fits) == 1 else None


def stamp_bundle(meta: dict, bdir: Path, place_dir: Path, out: Path, sources: Path) -> dict:
    """A draft or ground bundle's meta with `frame`: the frame its positions are in, told from what it holds (never
    assumed from the world's origin now: a ground read from a world file built before a move is in the old frame).
    The bundle.json in `bdir` must already hold the meta's anchor and kind; None when it cannot be told."""
    bs = bundle_shift(bdir, place_dir, out, sources)
    return meta | {"frame": stamp(bs) if bs else None}
