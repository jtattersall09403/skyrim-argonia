"""`python -m tools.places shift <place_id> <dx> <dy> [dz]`: move a whole drafted place by (dx, dy) game units (and dz
up), every row together, then lay its ground again and reseat it.

A place moves when its site moves (`site`, `place-plan`): its record first (place-research), then this. Every
outside position of the place's files moves by the same vector, so what stood together still stands together:

  spaces/exterior/refs.jsonl  every ref's pos (z by dz), an outside door's arrival and landing
  spaces/<room>/refs.jsonl    a room door's landing outside (to_pos when it leads outside)
  quests.jsonl                the outside quest spots
  paths.jsonl, walk.jsonl     the walks' points and the walking zones' outlines and points (outside)
  paint.jsonl                 each stroke's polygon, circle and stroke points
  people.jsonl                every outside pos, patrol point and drawn route of a person's rows
  place.json                  fit.anchor and each cluster's `to`, draft.add rows outside (pos, a room's arrival),
                              wholesale.offset by dz
  arrival.json                the travel's landing and the point it faces
  agent-edits/*.json          the outside refs of edits already applied, so their record matches the files

What stood on the old ground is let go and laid again on the new: land.jsonl (the carried ground and every bowl or
mound) and clear.jsonl (the world's plants and creatures at the old site) are emptied, and the stages `ground`,
`sap` and `clearance` run on the place as it now stands, then `seat` reseats every piece. A hand-made land row or
clear row is listed as dropped, to be made again where it is needed; the `ground` stage runs only for a place that
carried its source's ground (rows by `ground`). The ground bundle must cover the new site
(`extract --ground <place_id> --force` after the record moved); the stages are refused when it does not.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from tools.places.draft import io

OUTSIDE_KEYS = ("pos", "points", "outline", "route", "arrival", "to_pos")


def _add(v, d):
    """v + d, an integer kept an integer when the sum is whole (the files keep their own text)."""
    n = round(v + d, 2)
    return int(n) if isinstance(v, int) and n == int(n) else n


def _xy(p, dx, dy, dz=0.0):
    if isinstance(p, list) and len(p) >= 2 and all(isinstance(v, (int, float)) for v in p[:2]):
        out = [_add(p[0], dx), _add(p[1], dy), *p[2:]]
        if dz and len(out) >= 3 and isinstance(out[2], (int, float)):
            out[2] = _add(out[2], dz)
        return out
    return p


def _pts(v, dx, dy, dz=0.0):
    """A point, or a list of points."""
    if isinstance(v, list) and v and isinstance(v[0], list):
        return [_xy(p, dx, dy, dz) for p in v]
    return _xy(v, dx, dy, dz)


def _deep(o, dx, dy, outside: bool):
    """Every outside position in a person's row: a dict whose space is exterior (or, with no space, inside an
    outside parent) has its pos, points, outline and route moved."""
    if isinstance(o, dict):
        here = o.get("space", "exterior" if outside else None) == "exterior"
        for k, v in o.items():
            if here and k in OUTSIDE_KEYS:
                o[k] = _pts(v, dx, dy)
            else:
                _deep(v, dx, dy, here)
    elif isinstance(o, list):
        for v in o:
            _deep(v, dx, dy, outside)


def _rows(f: Path) -> list[dict]:
    return io.read_jsonl(f) if f.exists() else []


def _write(f: Path, rows: list[dict]) -> None:
    from tools.places import hands
    hands.write_rows(f, rows)   # in the place files' canonical order


def shift_files(pdir: Path, dx: float, dy: float, dz: float = 0.0) -> dict:
    """Move every outside position of a place's files; return what was let go ({land, clear}: the dropped rows)."""
    ext = pdir / "spaces" / "exterior" / "refs.jsonl"
    rows = _rows(ext)
    for r in rows:
        r["pos"] = _xy(r["pos"], dx, dy, dz)
        d = r.get("door") or {}
        for k in ("arrival", "to_pos"):
            if d.get(k) and (k == "arrival" or d.get("to_space") in (None, "exterior")):
                d[k] = _xy(d[k], dx, dy, dz)
    _write(ext, rows)
    for sp in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        if sp.parent.name == "exterior":
            continue
        rows = _rows(sp)
        for r in rows:
            d = r.get("door") or {}
            if d.get("to_space") == "exterior" and d.get("to_pos"):
                d["to_pos"] = _xy(d["to_pos"], dx, dy, dz)
        _write(sp, rows)
    q = _rows(pdir / "quests.jsonl")
    for r in q:
        if (r.get("space") or "exterior") == "exterior":
            r["pos"] = _xy(r["pos"], dx, dy)
    if q:
        _write(pdir / "quests.jsonl", q)
    for name in ("paths.jsonl", "walk.jsonl"):
        rows = _rows(pdir / name)
        for r in rows:
            if (r.get("space") or "exterior") == "exterior":
                for k in ("points", "outline", "line"):
                    if r.get(k):
                        r[k] = _pts(r[k], dx, dy, dz if name == "walk.jsonl" else 0.0)
        if rows:
            _write(pdir / name, rows)
    paint = _rows(pdir / "paint.jsonl")
    for r in paint:
        for k in ("polygon", "stroke"):
            if r.get(k):
                r[k] = _pts(r[k], dx, dy)
        if r.get("circle"):
            r["circle"] = _xy(r["circle"], dx, dy)
    if paint:
        _write(pdir / "paint.jsonl", paint)
    folk = _rows(pdir / "people.jsonl")
    for r in folk:
        _deep(r, dx, dy, True)   # a row with no space of its own (its patrol) is outside
    if folk:
        _write(pdir / "people.jsonl", folk)
    pj = pdir / "place.json"
    p = json.loads(pj.read_text())
    fit = p.get("fit") or {}
    if fit.get("anchor"):
        fit["anchor"] = _xy(fit["anchor"], dx, dy)
    for c in (fit.get("clusters") or {}).values():
        if c.get("to"):
            c["to"] = _xy(c["to"], dx, dy)
    for a in (p.get("draft") or {}).get("add") or []:
        if not a.get("space"):
            a["pos"] = _xy(a["pos"], dx, dy)
            if (a.get("room") or {}).get("arrival") and len(a["room"]["arrival"]) == 2:
                a["room"]["arrival"] = _xy(a["room"]["arrival"], dx, dy)
    if dz and p.get("wholesale"):
        p["wholesale"]["offset"] = round(float(p["wholesale"].get("offset", 0.0)) + dz, 2)
    pj.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    af = pdir / "arrival.json"
    if af.exists():
        a = json.loads(af.read_text())
        a["x"], a["y"] = round(a["x"] + dx, 2), round(a["y"] + dy, 2)
        if a.get("face"):
            a["face"] = _xy(a["face"], dx, dy)
        af.write_text(json.dumps(a, indent=1, ensure_ascii=False) + "\n")
    for f in sorted((pdir / "agent-edits").glob("*.json")):
        s = json.loads(f.read_text())
        for op in s.get("ops") or []:
            if (op.get("space") or "exterior") == "exterior" and isinstance(op.get("ref"), dict) and op["ref"].get("pos"):
                op["ref"]["pos"] = _xy(op["ref"]["pos"], dx, dy, dz)
        f.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
    let_go = {}
    for name in ("land.jsonl", "clear.jsonl"):
        rows = _rows(pdir / name)
        let_go[name] = [r for r in rows if r.get("by") not in ("draft", "sap", "ground", None)]
        if name == "land.jsonl":
            let_go["stages"] = ["ground"] * any(r.get("by") in ("ground", None) for r in rows) + ["sap", "clearance"]
        if (pdir / name).exists():
            (pdir / name).write_text("")
    if (pdir / "place.json").exists() and (pdir / "spaces").is_dir():
        from tools.places import edits     # the files in the contract's one order and text, as the studio writes them
        edits.write_place(pdir, edits.load_place(pdir))
    return let_go


def covers(bundle: Path, x: float, y: float) -> bool:
    """Whether a ground bundle's area holds the point."""
    b = json.loads((bundle / "bundle.json").read_text())
    for a in b.get("areas") or []:
        if math.hypot(a["x"] - x, a["y"] - y) <= a["r"]:
            return True
    c, r = b.get("place") or {}, b.get("radius_m")
    return bool(c and r) and math.hypot(c["world_x"] - x, c["world_y"] - y) <= float(r) * 70.0


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print("usage: python -m tools.places shift <place_id> <dx> <dy> [dz]", file=sys.stderr)
        return 2
    pid, dx, dy = argv[0], float(argv[1]), float(argv[2])
    dz = float(argv[3]) if len(argv) == 4 else 0.0
    pdir = io.PLACES / pid
    let_go = shift_files(pdir, dx, dy, dz)
    print(f"shift {pid}: every outside row moved by {dx:.0f}, {dy:.0f}" + (f", {dz:.0f} up" if dz else ""))
    for name, rows in let_go.items():
        for r in rows if name != "stages" else []:
            print(f"  dropped from {name} (made by hand at the old site): {r.get('id') or r.get('ref') or r.get('base')}"
                  f" {r.get('why', '')}")
    anchor = json.loads((pdir / "place.json").read_text())["fit"]["anchor"]
    if not covers(io.BUNDLES / f"ground.{pid}", *anchor[:2]):
        print(f"the ground bundle does not cover the new site: run `extract --ground {pid} --force` (after the record "
              f"moved), then `draft ground`, `draft sap`, `draft clearance` and `seat {pid}`")
        return 1
    from tools.places.draft import stages
    from tools.places.seat import reseat_place
    for st in let_go["stages"]:
        stages.run(st, pid, log=lambda *_: None, whole=True)   # the site moved: every row laid again
        print(f"  stage {st}: laid again")
    print(f"  seat: {reseat_place(pid)} refs moved")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
