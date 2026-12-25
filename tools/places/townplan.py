"""A place's plan as a town (owner #108): what the streets check adds to "every walk is clear".

- No building stands on the world road's painted bed (the road's track textures at ROAD_SHARE or more under its
  mesh footprint, past ROAD_BED square metres), nor in a city a rock: a house on the road is moved off it to front
  it; the ways check alone misses it where the walking mesh goes round the house. The footprint is what stands on
  the ground (its `feet`, placemap.foot_columns): a gate the road passes under stands on its legs, as Skyrim's city
  gates stand over their roads, and only legs in the bed count.
- In a city (the record's kind), every world road that comes into the place meets a street of the place
  (the place map's ways in), and every porch (a door's front, or a doorless house's porch whose model's doored copies
  show its front) lies within PORCH_WALK of a walk (a path of the place or the world's road).

`faults(place_id)` lists them as the streets check's findings; each is mended in the place, or accepted with its
reason (`draft.accepted_checks`, check `streets`).

  python -m tools.places townplan <place_id>
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROAD_BED = 4.0          # square metres of a footprint on the road's bed: an edge or a step, never a wall
TOWN_KINDS = {"city"}
SAMPLE = 32.0           # footprints are read on this grid (units)
M2 = (SAMPLE / 70.0) ** 2


def footprint_points(ref: dict, rings: list) -> list[tuple[float, float]]:
    """Sample points inside a structure's footprint rings in the world (SAMPLE apart)."""
    rz, sc = float(ref["rot"][2]), float(ref.get("scale") or 1)
    c, s = math.cos(rz), math.sin(rz)
    out = []
    for g in rings:
        W = [(ref["pos"][0] + sc * (u * c + v * s), ref["pos"][1] + sc * (-u * s + v * c)) for u, v in g]
        if len(W) < 3:
            continue
        xs, ys = [p[0] for p in W], [p[1] for p in W]
        x = min(xs) + SAMPLE / 2
        while x < max(xs):
            y = min(ys) + SAMPLE / 2
            while y < max(ys):
                if _inside((x, y), W):
                    out.append((x, y))
                y += SAMPLE
            x += SAMPLE
    return out


def _inside(p, poly) -> bool:
    x, y = p
    n, c = len(poly), False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def on_road_bed(M: dict, share_at, accept_kinds=("building", "static")) -> list[dict]:
    """Structures of the map whose footprint stands on the world road's bed: [{ref, model, m2}]."""
    import numpy as np
    from tools.places.ways import ROAD_SHARE
    out = []
    for r in M.get("refs") or []:
        if r.get("kind") not in accept_kinds:
            continue
        fp = (M.get("models") or {}).get((M.get("base_models") or {}).get(r["base"]) or "")
        if not fp:
            continue
        pts = footprint_points(r, fp.get("feet") or fp["rings"])   # what stands on the ground: a gate's legs, never its span
        if not pts:
            continue
        on = int((share_at(np.asarray(pts, float)) >= ROAD_SHARE).sum())
        if on * M2 > ROAD_BED:
            out.append({"ref": r["id"], "model": (M.get("base_models") or {}).get(r["base"]), "m2": round(on * M2, 1)})
    return out


def own_rows(pdir: Path) -> set[str]:
    """The ids of the open air's things the owner's city kit built there (each row holds its `kit`)."""
    p = pdir / "spaces" / "exterior" / "refs.jsonl"
    return {r["id"] for r in map(json.loads, p.read_text().splitlines()) if r.get("kit")} if p.exists() else set()


def faults(place_id: str, M: dict | None = None, share_at=None, kind: str | None = None, paths=None) -> list[str]:
    from tools.places import placemap
    from tools.places.planview import PORCH_WALK, porch_rows
    if M is None:
        from tools.places import draft_bundle
        try:   # the map of the place files as they stand: the draft bundle brought level first, as `placemap` does
            if placemap.BUNDLES.is_relative_to(placemap.ROOT):
                draft_bundle.build(place_id, placemap.PLACES, placemap.BUNDLES)
        except Exception:  # noqa: BLE001 - the last good draft bundle still maps
            pass
        placemap.ensure(place_id)
        M = json.loads((placemap.MAPS / f"{place_id}.json").read_text())
    if share_at is None:
        from tools.places import ways
        share_at = ways.road_paint(place_id.split("@")[0]).many
    kind = kind if kind is not None else M.get("kind")
    f = placemap.PLACES / place_id.split("@")[0] / "place.json"
    own_paving = not (paths or M.get("paths")) and f.exists() and json.loads(f.read_text()).get("kind") == "kit"
    kinds = ("building", "static", "rock") if kind in TOWN_KINDS else ("building", "static")
    # the city kit's own street, bridge or road wall is the road where the world's road enters it
    kit = own_rows(f.parent) if f.exists() else set()
    out = [f"{x['ref']} ({Path(x['model'] or '').name}) stands on the world road's painted bed ({x['m2']} m2): move it "
           "off the road to front it" for x in on_road_bed(M, share_at, kinds) if x["ref"] not in kit]
    if kind in TOWN_KINDS:
        for w in M.get("ways_in") or []:
            if own_paving:
                break          # a kit's streets are its own paving, no paths of ours: `places reach` proves the way in
            if w.get("kind") == "road" and not w.get("designed"):
                out.append(f"way in {w['id']} ({w.get('label')}) at {[round(v) for v in w['at']]}: no street of the "
                           "place meets the world road there; lay the street in and mark the arrival")
        for p in porch_rows(M, paths if paths is not None else M.get("paths") or []):
            if p["walk"] > PORCH_WALK:
                what = "door" if p.get("door") else "porch"
                out.append(f"{p['ref']}: its {what}'s front at {[round(v) for v in p['at']]} is {p['walk']} units "
                           f"from any walk (past {PORCH_WALK:.0f}): turn the house to a walk or lay its lane")
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.split("\n\n")[0])
        return 2
    got = faults(argv[0])
    print("\n".join(got) if got else f"{argv[0]}: the town plan holds (no house on the road, every way in met, every porch on a walk)")
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
