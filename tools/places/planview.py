"""A place's town plan as one picture, from above: the ground (heights in shade, 64-unit contours, water), every
structure's footprint traced from its mesh, the world's roads, the place's streets, lanes and door walks drawn by
their level, every porch with its front (green when a walk passes within PORCH_WALK of it, red when not), doors, the
ways in (cyan, filled when a street meets them) and the open spaces (`draft.squares`). Drawn from the place's map
(tools/places/placemap.py) and the place's ground with its land patches; `--working` draws the paths and squares as
the working tree holds them, so a planned network is read before it is committed.

  python -m tools.places planview <place_id> [--box x0,y0,x1,y1] [--px 2400] [--working] [--mark id,id] [--out png]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORCH_WALK = 300.0   # a porch's front this near a walk's line is on that walk
LEVEL = {"street": ((205, 110, 30), 1.0), "path": ((240, 220, 80), 0.6), "walkway": ((170, 120, 70), 0.6),
         "spur": ((235, 235, 235), 0.35)}


def level_of(p: dict) -> str:
    """A walk's level on the plan: a street, a lane (a painted path), a walkway, or a door's own spur (trodden)."""
    k = p.get("kind") or "path"
    if k == "street":
        return "street"
    if k == "walkway":
        return "walkway"
    return "spur" if (p.get("style") == "trodden" and p.get("from")) else "path"


def seg_dist(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy or 1.0
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def walk_dist(p, lines) -> float:
    return min((seg_dist(p, L[i - 1], L[i]) for L in lines for i in range(1, len(L))), default=1e18)


def porch_rows(M: dict, paths: list[dict]) -> list[dict]:
    """Each porch of the map with its distance to the nearest walk (a path of the place or the world's road)."""
    lines = [[q[:2] for q in p.get("points") or []] for p in paths] + [r["pts"] for r in M.get("roads") or []]
    return [dict(p, walk=round(walk_dist(p["at"], lines))) for p in M.get("porches") or []]


def render(place_id: str, box=None, px: int = 2400, working: bool = False, mark=(), out: str | None = None) -> dict:
    import numpy as np
    from PIL import Image, ImageDraw
    from tools.places import placemap
    from tools.places.seat import Ground
    placemap.ensure(place_id)
    M = json.loads((placemap.MAPS / f"{place_id}.json").read_text())
    pdir = ROOT / "newworld" / "places" / place_id
    paths = M.get("paths") or []
    squares = M.get("squares") or []
    if working:
        paths = [json.loads(x) for x in (pdir / "paths.jsonl").read_text().splitlines() if x.strip()]
        squares = (json.loads((pdir / "place.json").read_text()).get("draft") or {}).get("squares") or []
    if box is None:
        b = M["bounds"]
        pad = 0.08 * max(b[2] - b[0], b[3] - b[1])
        box = (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)
    X0, Y0, X1, Y1 = box
    s = px / max(X1 - X0, Y1 - Y0)
    W, H = int((X1 - X0) * s), int((Y1 - Y0) * s)
    g = Ground.load(placemap.BUNDLES / f"ground.{place_id.split('@')[0]}")
    land = pdir / "land.jsonl"
    if land.exists():
        g.apply_patches([json.loads(x) for x in land.read_text().splitlines() if x.strip()])
    cell = max(16.0, (X1 - X0) / 700)
    nx, ny = int((X1 - X0) / cell) + 1, int((Y1 - Y0) / cell) + 1
    img = np.zeros((ny, nx, 3), np.uint8)
    hs = np.full((ny, nx), np.nan)
    for j in range(ny):
        for i in range(nx):
            x, y = X0 + (i + .5) * cell, Y1 - (j + .5) * cell
            h, w = g.height(x, y), g.water(x, y)
            if h is None:
                continue
            hs[j, i] = h
            if w is not None and w > h:
                d = min(1.0, (w - h) / 80)
                img[j, i] = (int(70 - 40 * d), int(115 - 50 * d), int(190 - 40 * d))
            else:
                v = int(max(0.0, min(1.0, (h + 100) / 800)) * 120) + 70
                img[j, i] = (v, v + 8, int(v * .72))
    band = np.floor(np.nan_to_num(hs, nan=-1e6) / 64)
    edge = (np.diff(band, axis=1, prepend=band[:, :1]) != 0) | (np.diff(band, axis=0, prepend=band[:1, :]) != 0)
    img[edge & ~np.isnan(hs)] = (img[edge & ~np.isnan(hs)] * 0.75).astype(np.uint8)
    im = Image.fromarray(img).resize((W, H), Image.BILINEAR)
    dr = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - X0) * s, (Y1 - y) * s)

    def pose(r, u, v):
        rz = r["rot"][2]
        c, sn = math.cos(rz), math.sin(rz)
        return P(r["pos"][0] + r["scale"] * (u * c + v * sn), r["pos"][1] + r["scale"] * (-u * sn + v * c))
    fills = {"building": (214, 190, 150), "static": (160, 160, 150), "rock": (125, 112, 100), "activator": (190, 120, 190),
             "furniture": (200, 200, 120)}
    marked = set(mark)
    for r in M["refs"]:
        fp = M["models"].get(M["base_models"].get(r["base"]) or "")
        if not fp or r["kind"] == "tree":
            continue
        for ring in fp["rings"]:
            pts = [pose(r, u, v) for u, v in ring]
            if len(pts) >= 3:
                dr.polygon(pts, fill=fills.get(r["kind"], (180, 180, 180)),
                           outline=(255, 0, 255) if r["id"] in marked else (40, 30, 20), width=3 if r["id"] in marked else 1)
    for r in M.get("roads") or []:
        dr.line([P(*q) for q in r["pts"]], fill=(150, 90, 40), width=max(3, int(420 * s)))
    for lev in ("spur", "path", "walkway", "street"):
        col, wf = LEVEL[lev]
        for p in paths:
            if level_of(p) != lev or len(p.get("points") or []) < 2:
                continue
            dr.line([P(*q[:2]) for q in p["points"]], fill=col, width=max(1 if lev == "spur" else 2, int(float(p.get("width") or 160) * s)))
    for p in paths:
        if level_of(p) in ("street",) and p.get("name"):
            q = p["points"][len(p["points"]) // 2]
            dr.text(P(q[0], q[1]), p["name"], fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    for q in squares:
        x, y, rr = q["at"][0], q["at"][1], float(q.get("r") or 600)
        a, b = P(x - rr, y + rr), P(x + rr, y - rr)
        dr.ellipse([a, b], outline=(255, 255, 255), width=3)
        dr.text(P(x - rr, y + rr), q.get("name") or "square", fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    rows = porch_rows(M, paths)
    for p in rows:
        a = P(*p["at"])
        ok = p["walk"] <= PORCH_WALK
        col = (60, 230, 60) if ok else (240, 50, 50)
        tip = (a[0] + p["dir"][0] * 14, a[1] - p["dir"][1] * 14)
        dr.line([a, tip], fill=col, width=3)
        dr.ellipse([a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4], fill=col if p["door"] else None, outline=col, width=2)
    for k, w in enumerate(M.get("ways_in") or []):
        a = P(*w["at"])
        dr.rectangle([a[0] - 9, a[1] - 9, a[0] + 9, a[1] + 9], outline=(0, 230, 255), width=3,
                     fill=(0, 230, 255) if w.get("designed") else None)
        dr.text((a[0] + 12, a[1] - 6), w.get("label") or w["id"], fill=(0, 230, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    step = 1000 if X1 - X0 < 20000 else 2000
    for gx in range(int(X0 // step + 1) * step, int(X1), step):
        dr.text(P(gx, Y1), str(gx), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    for gy in range(int(Y0 // step + 1) * step, int(Y1), step):
        dr.text(P(X0, gy), str(gy), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    legend = ["streets (dark orange), lanes (yellow), door walks (white), world roads (brown)",
              "porch: green on a walk, red off one (filled: a door); ways in: cyan, filled when a street meets them",
              "open spaces: white circles; magenta outline: marked buildings"]
    for i, t in enumerate(legend):
        dr.text((8, H - 16 * (len(legend) - i) - 4), t, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    from tools.places.look.scene import data_out
    path = Path(out) if out else data_out() / "planview" / f"{place_id}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    off = [p for p in rows if p["walk"] > PORCH_WALK]
    return {"png": str(path), "size": [W, H], "porches": len(rows), "porches_off_walk": len(off),
            "off": [{"ref": p["ref"], "at": p["at"], "walk": p["walk"], "door": p["door"]} for p in off],
            "ways_in": [{"id": w["id"], "designed": w.get("designed")} for w in M.get("ways_in") or []]}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places planview", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--box", help="x0,y0,x1,y1 in game units")
    ap.add_argument("--px", type=int, default=2400)
    ap.add_argument("--working", action="store_true", help="the paths and squares as the working tree holds them")
    ap.add_argument("--mark", default="", help="ref ids to outline (buildings turned or moved)")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    box = tuple(float(v) for v in a.box.split(",")) if a.box else None
    res = render(a.place, box, a.px, a.working, [m for m in a.mark.split(",") if m], a.out)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
