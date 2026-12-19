"""A place's local map, drawn by hand in ink: a design sheet for the map a player opens in a town (owner, #131 item 40).

Drawn from the place's map (tools/places/placemap.py: footprints traced from each mesh, doors and the rooms behind
them, services, squares, streets and lanes with their names, ways in, the Hist) and the place's ground (water). Each
building is one inked outline (the union of its mesh's rings, so a many-ringed building such as the Xanmeer shows no
inner lines); every named building is on the map, the halls and trades by name, the homes by a number keyed beside
the map; streets carry their names along their line; north and a scale in metres. `--fog` draws the map as a player
would have it after one walk in (the ways walked revealed, the rest under cloud).

Treatments (`--style`): ink (sepia ink on parchment, water hatched, reeds at its edge), woodcut (bone paper, water cut
black with pale ripples, buildings solid), wash (a painted wash of colour under inked lines and labels).

  python -m tools.places localmap <place_id> [--style ink|woodcut|wash] [--fog] [--size 1920x1080] [--out png]
  python -m tools.places localmap <place_id> --set <outdir>   # every sheet: each style whole at 16:9 and square,
        # each quarter of newworld/places/<place>/localmap.json at the game's 800x450, the fog; bars.json beside them

Prints the bars as JSON: smallest label height in pixels at the size drawn, label overlaps (must be 0), named
buildings drawn against named buildings held, north and scale drawn. Exit 1 when a bar fails.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
UNITS_PER_M = 70.0
MAX_LEAD_PX = 55             # the bar: no label further than this from its building, at the size shown
HIST_R = 40                  # the Hist's drawn radius in px at the size shown           # tools/places/extract.py: 1 game unit = 1.428 cm
SS = 2                       # drawn at twice the size, then reduced
MIN_LABEL_PX = 13            # the bar: the smallest label's cap-to-descender height at the size shown
FONTS = Path.home() / ".argonia/art/menus/fonts"
SKIP_MODELS = ("allight", "woodpole", "wallhanging", "lantern", "torch", "banner", "jaegerstand")
WALK_MODELS = ("dock", "bridge", "scaffold", "porch", "deck", "steps")
SIGN_MODELS = ("signpost",)
HOME = re.compile(r"('s House|'s Hut)$")

STYLES = {
    "ink": dict(paper=(236, 222, 190), ink=(58, 40, 24), land=None, water=(236, 222, 190), building=(214, 190, 150),
                walk=(196, 164, 118), street=(226, 206, 166), halo=(240, 228, 198), label=(48, 32, 18),
                rock=(170, 150, 120), fog=(214, 198, 166)),
    "woodcut": dict(paper=(232, 223, 200), ink=(20, 18, 16), land=None, water=(232, 223, 200), building=(232, 223, 200),
                    walk=(232, 223, 200), street=(232, 223, 200), halo=(232, 223, 200), label=(20, 18, 16),
                    rock=(120, 112, 100), fog=(205, 196, 174)),
    "wash": dict(paper=(240, 232, 212), ink=(40, 34, 30), land=(176, 184, 132), water=(112, 150, 150),
                 building=(196, 150, 110), walk=(170, 130, 90), street=(222, 200, 150), halo=(244, 236, 216),
                 label=(30, 26, 22), rock=(150, 140, 125), fog=(226, 218, 198)),
}

# service words from the place map -> a short glyph key drawn beside the label
GLYPH = {"Food and drink": "bowl", "Room for the night": "bed", "Smith": "anvil", "Apothecary": "mortar",
         "General goods": "coin", "Trader hunter": "coin", "Trader clothier": "coin", "Jeweller": "coin",
         "Fletcher": "coin", "Spells": "star", "Trainer": "book", "Boat": "boat", "Rootworm": "worm",
         "Communion": "star"}
GLYPH_WORDS = {"bowl": "food and drink", "bed": "a bed for the night", "anvil": "smith", "mortar": "apothecary",
               "coin": "trader", "star": "spells", "book": "trainer", "boat": "boat", "worm": "rootworm"}


# ---------- data ----------------------------------------------------------------------------------------------------

def maps_dir() -> Path:
    from tools.places import placemap
    return placemap.MAPS


def load(place: str) -> dict:
    from tools.places import placemap
    p = placemap.MAPS / f"{place}.json"
    if not p.exists():
        placemap.ensure(place)
    return json.loads(p.read_text())


def ground_grid(place: str, box, cell: float, cache: Path) -> tuple[np.ndarray, np.ndarray]:
    """Heights and water depth on a grid over the box, south row last; cached by box and cell."""
    key = cache / f"ground.{place}.{int(box[0])}.{int(box[1])}.{int(box[2])}.{int(box[3])}.{int(cell)}.npz"
    if key.exists():
        z = np.load(key)
        return z["h"], z["d"]
    from tools.places import placemap
    from tools.places.seat import Ground
    g = Ground.load(placemap.BUNDLES / f"ground.{place.split('@')[0]}")
    land = ROOT / "newworld" / "places" / place / "land.jsonl"
    if land.exists():
        g.apply_patches([json.loads(x) for x in land.read_text().splitlines() if x.strip()])
    X0, Y0, X1, Y1 = box
    nx, ny = int((X1 - X0) / cell) + 1, int((Y1 - Y0) / cell) + 1
    h = np.full((ny, nx), np.nan, np.float32)
    d = np.zeros((ny, nx), np.float32)
    for j in range(ny):
        y = Y1 - (j + .5) * cell
        for i in range(nx):
            x = X0 + (i + .5) * cell
            hv = g.height(x, y)
            if hv is None:
                continue
            h[j, i] = hv
            w = g.water(x, y)
            if w is not None and w > hv:
                d[j, i] = w - hv
    cache.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(key, h=h, d=d)
    return h, d


def short(name: str) -> str:
    """A hall's name as the map writes it: without its leading article."""
    return name[4:] if name.startswith("The ") else name


def area(ring) -> float:
    return 0.5 * sum(ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1] for i in range(len(ring)))


def model_of(M, r) -> str:
    return (M["base_models"].get(r["base"]) or "").lower()


def ring_world(M, r, ring):
    rz = r["rot"][2]
    c, s = math.cos(rz), math.sin(rz)
    k = r.get("scale") or 1.0
    return [(r["pos"][0] + k * (u * c + v * s), r["pos"][1] + k * (-u * s + v * c)) for u, v in ring]


def named_places(M) -> list[dict]:
    """Every named building: its name, its anchor (the footprint's middle, or its door), home or hall, its services."""
    refs = {r["id"]: r for r in M["refs"]}
    svc_by_space: dict[str, list[str]] = {}
    for s in M.get("services") or []:
        if s.get("space") and s["space"] != "exterior":
            svc_by_space.setdefault(s["space"], []).append(s["word"])
    out = []
    for space, room in (M.get("rooms") or {}).items():
        doors = [d for d in M["doors"] if d["to"] == space]
        if not doors:
            continue
        d = doors[0]
        st = d.get("structure")
        anchor = d["pos"][:2]
        if st and st in refs:
            r = refs[st]
            fp = M["models"].get(M["base_models"].get(r["base"]) or "")
            pts = [p for ring in (fp or {}).get("rings", []) for p in ring_world(M, r, ring)]
            if pts:
                anchor = [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)]
        name = room["name"]
        out.append({"space": space, "name": name, "at": anchor, "door": d["pos"][:2], "structure": st,
                    "home": bool(HOME.search(name)) and not svc_by_space.get(space),
                    "glyphs": sorted({GLYPH[w] for w in svc_by_space.get(space, []) if w in GLYPH})})
    return out


# ---------- drawing helpers -----------------------------------------------------------------------------------------

def font(name: str, px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), px)


def noise(w: int, h: int, scale: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def paper(w: int, h: int, base, seed: int = 7) -> Image.Image:
    n = 0.55 * noise(w, h, 180, seed) + 0.3 * noise(w, h, 40, seed + 1) + 0.15 * noise(w, h, 6, seed + 2)
    a = np.asarray(base, np.float32)[None, None, :] * (0.93 + 0.12 * n[..., None])
    # darker edges, as old paper
    yy, xx = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / (0.08 * min(w, h))
    a *= (0.86 + 0.14 * np.clip(e, 0, 1))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def wobble(pts, amp: float, seed: int, step: float = 6.0):
    """A hand's line: the polyline resampled every `step` px and nudged by a smooth noise."""
    if len(pts) < 2:
        return pts
    rnd = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            t = k / n
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    out.append(pts[-1])
    ph1, ph2 = rnd.random() * 6.3, rnd.random() * 6.3
    res = []
    for i, (x, y) in enumerate(out):
        res.append((x + amp * math.sin(i * 0.21 + ph1), y + amp * math.sin(i * 0.17 + ph2)))
    return res


def edge_of(mask: Image.Image, width: int) -> Image.Image:
    """The mask's outline, `width` px thick inside its edge: one line round a union, none inside it."""
    er = mask.filter(ImageFilter.MinFilter(2 * width + 1))
    return ImageChops.subtract(mask, er)


def hatch(w: int, h: int, spacing: int, angle: float, width: int, wave: float = 0.0, seed: int = 3) -> Image.Image:
    """A sheet of parallel inked lines (wavy when wave > 0), as an L mask."""
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    diag = int(math.hypot(w, h))
    ca, sa = math.cos(angle), math.sin(angle)
    rnd = random.Random(seed)
    for k in range(-diag, diag, spacing):
        pts = []
        for t in range(-diag, diag, 8):
            off = wave * math.sin(t * 0.045 + rnd.random() * 0.3 + k * 0.7) if wave else 0.0
            x = w / 2 + t * ca - (k + off) * sa
            y = h / 2 + t * sa + (k + off) * ca
            pts.append((x, y))
        d.line(pts, fill=255, width=width)
    return im


def tint(base: Image.Image, mask: Image.Image, colour, alpha: float = 1.0) -> Image.Image:
    layer = Image.new("RGB", base.size, colour)
    m = mask if alpha >= 1 else mask.point(lambda v: int(v * alpha))
    return Image.composite(layer, base, m)


# ---------- glyphs: small inked service signs drawn in a box of side s ------------------------------------------------

def glyph(d: ImageDraw.ImageDraw, kind: str, x: float, y: float, s: float, ink, fill):
    r = s / 2
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=ink, width=max(2, int(s / 12)))
    w = max(2, int(s / 10))
    q = s * 0.28
    if kind == "bowl":
        d.chord([x - q, y - q * 0.9, x + q, y + q * 0.9], 0, 180, fill=ink)
        d.line([x - q * 1.1, y, x + q * 1.1, y], fill=ink, width=w)
    elif kind == "bed":
        d.rectangle([x - q, y - q * 0.2, x + q, y + q * 0.35], fill=ink)
        d.rectangle([x - q, y - q * 0.75, x - q * 0.45, y - q * 0.2], fill=ink)
    elif kind == "anvil":
        d.polygon([(x - q, y - q * .5), (x + q, y - q * .5), (x + q * .4, y), (x + q * .5, y + q * .6),
                   (x - q * .5, y + q * .6), (x - q * .4, y)], fill=ink)
    elif kind == "mortar":
        d.chord([x - q, y - q * 0.6, x + q, y + q * 0.9], 0, 180, fill=ink)
        d.line([x, y - q * 1.0, x + q * 0.6, y + q * 0.1], fill=ink, width=w)
    elif kind == "coin":
        d.ellipse([x - q * .7, y - q * .7, x + q * .7, y + q * .7], outline=ink, width=w)
        d.ellipse([x - q * .25, y - q * .25, x + q * .25, y + q * .25], fill=ink)
    elif kind == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = q * (1.0 if i % 2 == 0 else 0.42)
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        d.polygon(pts, fill=ink)
    elif kind == "book":
        d.polygon([(x - q, y - q * .6), (x, y - q * .3), (x + q, y - q * .6), (x + q, y + q * .6), (x, y + q * .8),
                   (x - q, y + q * .6)], fill=ink)
        d.line([x, y - q * .3, x, y + q * .8], fill=fill, width=max(1, w // 2))
    elif kind == "boat":
        d.polygon([(x - q, y), (x + q, y), (x + q * .6, y + q * .55), (x - q * .6, y + q * .55)], fill=ink)
        d.line([x, y, x, y - q], fill=ink, width=w)
        d.polygon([(x + w, y - q), (x + q * .7, y - q * .1), (x + w, y - q * .1)], fill=ink)
    elif kind == "worm":
        pts = [(x - q + i * q / 6, y + q * 0.35 * math.sin(i * 0.9)) for i in range(13)]
        d.line(pts, fill=ink, width=int(w * 1.6))


def north(d: ImageDraw.ImageDraw, x, y, s, ink, fill, f):
    d.polygon([(x, y - s), (x + s * .32, y + s * .35), (x, y + s * .12)], fill=ink)
    d.polygon([(x, y - s), (x - s * .32, y + s * .35), (x, y + s * .12)], fill=fill, outline=ink)
    tw = d.textlength("N", font=f)
    d.text((x - tw / 2, y - s - f.size * 1.15), "N", font=f, fill=ink)


def oriented(pts):
    """A piece's centre, long axis, short axis (unit vectors) and half-length and half-width, from its points."""
    n = len(pts)
    cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    best = None
    for k in range(0, 180, 3):
        a = math.radians(k)
        ux, uy = math.cos(a), math.sin(a)
        us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in pts]
        vs = [-(p[0] - cx) * uy + (p[1] - cy) * ux for p in pts]
        L, Wd = (max(us) - min(us)) / 2, (max(vs) - min(vs)) / 2
        if best is None or L - Wd > best[0]:
            best = (L - Wd, (ux, uy), (-uy, ux), L, Wd, (sum(us) / n, sum(vs) / n))
    _, u, v, L, Wd, _ = best
    return (cx, cy), u, v, L, Wd


def xanmeer_tiers(M, r, P):
    """The Xanmeer drawn in plan: its footprint's box in its own frame, the door's side for the stair."""
    fp = M["models"].get(M["base_models"].get(r["base"]) or "")
    pts = [q for ring in fp["rings"] for q in ring]
    u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts)
    v0, v1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = r.get("scale") or 1.0
    rz = r["rot"][2]
    c, s = math.cos(rz), math.sin(rz)

    def W(u, v):
        return P(r["pos"][0] + k * (u * c + v * s), r["pos"][1] + k * (-u * s + v * c))
    door = next((d for d in M["doors"] if d["to"] == "HelstromXanmeer"), None)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    side = (0, -1)
    if door:
        dx, dy = door["pos"][0] - r["pos"][0], door["pos"][1] - r["pos"][1]
        du, dv = (dx * c - dy * s) / k, (dx * s + dy * c) / k
        nu, nv = (du - cu) / max(1, (u1 - u0) / 2), (dv - cv) / max(1, (v1 - v0) / 2)
        side = (1 if nu > 0 else -1, 0) if abs(nu) > abs(nv) else (0, 1 if nv > 0 else -1)
    return {"W": W, "box": (u0, v0, u1, v1), "side": side}


def landmarks(img, S, style, hists, xan):
    """The two things a player looks for first, drawn as themselves: the Xanmeer's stepped tiers with its stair on
    the door's side and its shrine on top, and the Hist as a great tree with its roots."""
    d = ImageDraw.Draw(img)
    ink = S["ink"]
    if xan:
        W = xan["W"]
        u0, v0, u1, v1 = xan["box"]
        cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
        hu, hv = (u1 - u0) / 2, (v1 - v0) / 2
        tones = [S["building"], S["paper"], S["building"], S["paper"], ink]
        if style == "woodcut":
            tones = [ink, S["paper"], ink, S["paper"], ink]
        for t, f in enumerate((1.0, 0.8, 0.6, 0.42, 0.24)):
            q = [W(cu - hu * f, cv - hv * f), W(cu + hu * f, cv - hv * f), W(cu + hu * f, cv + hv * f), W(cu - hu * f, cv + hv * f)]
            d.polygon(q, fill=tones[t], outline=ink)
            d.polygon(q, outline=ink, width=max(2, SS + 1))
        su, sv = xan["side"]
        # the stair: a band from the outer edge to the top, on the door's side, ruled with its steps
        wu, wv = (hu * 0.16, 0) if sv else (0, hv * 0.16)
        ou, ov = cu + su * hu * 1.0, cv + sv * hv * 1.0
        iu, iv = cu + su * hu * 0.24, cv + sv * hv * 0.24
        band = [W(ou - wu, ov - wv), W(ou + wu, ov + wv), W(iu + wu, iv + wv), W(iu - wu, iv - wv)]
        d.polygon(band, fill=S["paper"] if style != "woodcut" else S["paper"], outline=ink)
        for k in range(1, 12):
            t = k / 12
            a_ = (ou + (iu - ou) * t, ov + (iv - ov) * t)
            d.line([W(a_[0] - wu, a_[1] - wv), W(a_[0] + wu, a_[1] + wv)], fill=ink, width=max(1, SS))
        d.polygon(band, outline=ink, width=max(2, SS))
    for x, y in hists:
        rr = HIST_R * SS
        rnd = random.Random(int(x + y))
        # roots, spreading and tapering
        for i in range(14):
            a = i * 2 * math.pi / 14 + rnd.random() * 0.2
            pts = [(x + rr * t * math.cos(a + 0.25 * math.sin(t * 3)), y + rr * t * math.sin(a + 0.25 * math.sin(t * 3)))
                   for t in [0.6 + 0.08 * j for j in range(13)]]
            for j in range(len(pts) - 1):
                d.line([pts[j], pts[j + 1]], fill=ink, width=max(1, int((3.2 - j * 0.22) * SS)))
        # the crown: lobes round a darker heart
        green = (96, 118, 70) if style != "woodcut" else S["paper"]   # cut white out of the black ground
        light = (142, 160, 98) if style != "woodcut" else ink
        for i in range(9):
            a = i * 2 * math.pi / 9
            cx_, cy_ = x + rr * 0.48 * math.cos(a), y + rr * 0.48 * math.sin(a)
            r_ = rr * 0.42
            d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=green, outline=ink, width=max(1, SS))
        r_ = rr * 0.55
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=green)
        for i in range(9):
            a = i * 2 * math.pi / 9 + 0.3
            cx_, cy_ = x + rr * 0.3 * math.cos(a), y + rr * 0.3 * math.sin(a)
            d.arc([cx_ - rr * .2, cy_ - rr * .2, cx_ + rr * .2, cy_ + rr * .2], 200, 340, fill=light, width=max(1, SS))
        d.ellipse([x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS], fill=ink)


def exits(M, box, P):
    """Each world road's way out of the frame: where it crosses the frame's edge (or ends inside it), and the place
    it leads to (the place map's ways in: the road's `from`, walked outward against its `look`)."""
    X0, Y0, X1, Y1 = box
    roads = {r["id"]: r["pts"] for r in M.get("roads") or []}
    inside = (lambda p: X0 < p[0] < X1 and Y0 < p[1] < Y1)
    out = []
    for w in M.get("ways_in") or []:
        if w.get("kind") != "road" or not w.get("from") or w.get("road") not in roads:
            continue
        pts = roads[w["road"]]
        i = min(range(len(pts)), key=lambda j: math.hypot(pts[j][0] - w["at"][0], pts[j][1] - w["at"][1]))
        lx, ly = -w["look"][0], -w["look"][1]
        step = 1 if i + 1 < len(pts) and ((pts[i + 1][0] - pts[i][0]) * lx + (pts[i + 1][1] - pts[i][1]) * ly) > 0 else -1
        seq = list(pts[i::step] if step > 0 else pts[i::-1])
        used = {w["road"]}
        for _ in range(6):   # a road that ends inside the frame goes on along the road that meets its end
            if not all(inside(q) for q in seq):
                break
            end = seq[-1]
            nxt = None
            for rid, rp in roads.items():
                if rid in used:
                    continue
                for cand in (rp, rp[::-1]):
                    if math.hypot(cand[0][0] - end[0], cand[0][1] - end[1]) < 200:
                        nxt = (rid, cand)
            if not nxt:
                break
            used.add(nxt[0])
            seq += list(nxt[1][1:])
        last, cross = seq[0], None
        for q in seq[1:]:
            if not inside(q):
                cross = (last, q)
                break
            last = q
        if cross:
            a, b = cross
            ts = []
            for k, (lo, hi) in enumerate(((X0, X1), (Y0, Y1))):
                da = b[k] - a[k]
                for edge in (lo, hi):
                    if da and 0 <= (edge - a[k]) / da <= 1:
                        ts.append((edge - a[k]) / da)
            t = min(ts) if ts else 1.0
            e = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            dirv = (b[0] - a[0], b[1] - a[1])
        else:
            e = seq[-1]
            dirv = (seq[-1][0] - seq[-2][0], seq[-1][1] - seq[-2][1]) if len(seq) > 1 else (lx, ly)
        dest = w["from"][0]
        same = next((o for o in out if math.hypot(o["at"][0] - e[0], o["at"][1] - e[1]) < 1500), None)
        if same:   # one road out to two places: one sign for both
            if dest not in same["to"]:
                same["to"] += f" and {dest}"
            continue
        out.append({"to": dest, "at": e, "dir": dirv, "edge": bool(cross)})
    # one sign per place: a place inside the frame is marked where it stands (the world's place table); a place
    # beyond it, at the way out that points most nearly towards it
    from tools.places import placemap
    where = {}
    for line in (placemap.DB / "place.jsonl").read_text().splitlines():
        r = json.loads(line)
        where.setdefault(r.get("name"), (r["world_x"], r["world_y"]))
    best: dict[str, dict] = {}
    for o in out:
        for nm in o["to"].split(" and "):
            at = where.get(nm)
            if at and inside(at):
                best[nm] = {"to": nm, "at": list(at), "dir": (0, 0), "edge": False}
                continue
            if at:
                v = (at[0] - o["at"][0], at[1] - o["at"][1])
                cosang = (v[0] * o["dir"][0] + v[1] * o["dir"][1]) / ((math.hypot(*v) * math.hypot(*o["dir"])) or 1)
            else:
                cosang = 0
            if nm not in best or (best[nm]["edge"] and cosang > best[nm].get("cos", -2)):
                best[nm] = dict(o, to=nm, cos=cosang)
    merged: list[dict] = []
    for o in best.values():   # two places through one way out: one sign for both
        same = next((m for m in merged if m["edge"] and o["edge"] and math.hypot(m["at"][0] - o["at"][0], m["at"][1] - o["at"][1]) < 1500), None)
        if same:
            same["to"] += f" and {o['to']}"
        else:
            merged.append(o)
    return merged


def letters_title(M, lettered) -> str:
    hist = [n["pos"][:2] for n in M.get("notable") or [] if n["what"] == "hist" and n["space"] == "exterior"]
    if hist and all(math.hypot(n["at"][0] - hist[0][0], n["at"][1] - hist[0][1]) < 4000 for _, n in lettered):
        return "Round the Hist"
    return "Lettered on the map"


# ---------- the map ------------------------------------------------------------------------------------------------

def default_route(M, named) -> list[list[float]]:
    """The fog sheet's first walk: off the boat at the Landing, across the Hist Square, up the Hist Road and Market
    Street to the Market Cave."""
    pts = []
    byname = {p.get("name"): p for p in M.get("paths") or [] if p.get("name")}
    for nm in ("The Landing Walk", "The Hist Road", "Market Street"):
        if nm in byname:
            pts += [q[:2] for q in byname[nm]["points"]]
    for q in M.get("squares") or []:
        if q["name"] in ("The Hist Square", "The Landing", "The Market Cave Square"):
            pts.append(q["at"])
    # every 300 units along the walk, so the cloud lifts evenly
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 300))
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 6000:
            out.append(a)
            continue
        out += [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n] for k in range(n)]
    return out + pts[-1:]


def render(place: str, style: str = "ink", size=(1920, 1080), fog: bool = False, out: str | None = None,
           box=None, title: str | None = None, cache: Path | None = None, homes_named: bool = False,
           _letters_box: int = 0) -> dict:
    S = STYLES[style]
    M = load(place)
    named = named_places(M)
    W, H = size
    Wd, Hd = W * SS, H * SS
    # the key's panel, right of the map; none when every home is named on the map itself
    key_frac = 0.0 if homes_named else 0.27 if W > H * 1.2 else 0.30
    portrait = False
    mw, mh = int(Wd * (1 - key_frac)), Hd
    # the map's box: every footprint and named thing, padded
    if box is None:
        xs, ys = [], []
        for r in M["refs"]:
            if r["kind"] in ("building", "rock") and not any(k in model_of(M, r) for k in SKIP_MODELS):
                xs.append(r["pos"][0]); ys.append(r["pos"][1])
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        pad = 0.06 * max(x1 - x0, y1 - y0)
        box = [x0 - pad, y0 - pad, x1 + pad, y1 + pad]
    X0, Y0, X1, Y1 = box
    sc = min(mw / (X1 - X0), mh / (Y1 - Y0))
    ox = (mw - (X1 - X0) * sc) / 2
    oy = (mh - (Y1 - Y0) * sc) / 2
    # widen the box to the whole map area so the ground fills it
    X0 -= ox / sc; X1 += ox / sc; Y0 -= oy / sc; Y1 += oy / sc

    def P(x, y):
        return ((x - X0) * sc, (Y1 - y) * sc)

    rnd = random.Random(11)
    cache = cache or Path.home() / ".argonia/scratch/localmap/cache"
    cell = max(24.0, (X1 - X0) / 900)
    hgt, dep = ground_grid(place, (X0, Y0, X1, Y1), cell, cache)
    wet = Image.fromarray(((dep > 4) * 255).astype(np.uint8)).resize((mw, mh), Image.BILINEAR)
    wet = wet.filter(ImageFilter.GaussianBlur(3 * SS)).point(lambda v: 255 if v > 128 else 0)

    img = paper(Wd, Hd, S["paper"]).crop((0, 0, mw, mh))
    if S["land"]:
        n = noise(mw, mh, 120, 5)
        landc = np.asarray(S["land"], np.float32)[None, None] * (0.9 + 0.18 * n[..., None])
        a = np.asarray(img, np.float32)
        img = Image.fromarray(np.clip(a * 0.35 + landc * 0.65, 0, 255).astype(np.uint8))
    # water
    if style == "ink":
        hw = hatch(mw, mh, 9 * SS, 0.0, max(1, SS), wave=3.0 * SS)
        img = tint(img, ImageChops.multiply(wet, hw), (90, 110, 120), 0.75)
        img = tint(img, wet, (205, 214, 205), 0.35)
    elif style == "woodcut":
        # cut wave lines on bare paper: the water never a solid black field, so buildings and shore stand out
        hw = hatch(mw, mh, 8 * SS, 0.0, max(2, int(1.5 * SS)), wave=2.5 * SS, seed=9)
        img = tint(img, ImageChops.multiply(wet.filter(ImageFilter.MinFilter(4 * SS + 1)), hw), S["ink"], 0.9)
    else:
        n = noise(mw, mh, 60, 8)
        wl = Image.fromarray((np.asarray(wet, np.float32) * (0.75 + 0.25 * n)).astype(np.uint8))
        img = tint(img, wl.filter(ImageFilter.GaussianBlur(2 * SS)), S["water"], 0.85)
    shore = edge_of(wet, 2 * SS)
    d = ImageDraw.Draw(img)
    img = tint(img, shore, S["ink"], 0.9)
    # reeds on the shore, a few tufts at random points of the edge
    d = ImageDraw.Draw(img)
    sh = np.argwhere(np.asarray(edge_of(wet, 1)) > 0)
    if len(sh):
        for k in rnd.sample(range(len(sh)), min(len(sh), 260)):
            y, x = sh[k]
            for t in (-1, 0, 1):
                d.line([(x + t * 3 * SS, y), (x + t * 5 * SS, y - (7 + 3 * abs(t)) * SS)],
                       fill=S["ink"] if style != "woodcut" else (110, 104, 90), width=max(1, SS))
    # contours on the land, faint
    if style != "woodcut":
        hb = np.floor(np.nan_to_num(hgt, nan=-1e6) / 160)
        ce = (np.diff(hb, axis=1, prepend=hb[:, :1]) != 0) | (np.diff(hb, axis=0, prepend=hb[:1, :]) != 0)
        ce &= dep <= 4
        cm = Image.fromarray((ce * 255).astype(np.uint8)).resize((mw, mh), Image.NEAREST)
        img = tint(img, cm.filter(ImageFilter.GaussianBlur(1)), S["ink"], 0.18)

    # trees as small canopies
    d = ImageDraw.Draw(img)
    for r in M["refs"]:
        if r["kind"] != "tree":
            continue
        x, y = P(*r["pos"][:2])
        rr = 5 * SS
        crown = S["ink"] if style == "woodcut" else (128, 140, 92) if style == "wash" else (150, 140, 100)
        for k, (u, v) in enumerate(((-.6, .2), (.6, .2), (0, -.5))):
            cx_, cy_ = x + u * rr, y + v * rr
            d.ellipse([cx_ - rr * .8, cy_ - rr * .8, cx_ + rr * .8, cy_ + rr * .8], fill=crown, outline=S["ink"], width=max(1, SS // 2))
        d.line([x, y + rr * .5, x, y + rr * 1.4], fill=S["ink"], width=SS)

    # footprints: buildings, walks and rocks as three masks; each drawn as one union with one outline
    bm, wm, rm = (Image.new("L", (mw, mh), 0) for _ in range(3))
    db, dw, dr = ImageDraw.Draw(bm), ImageDraw.Draw(wm), ImageDraw.Draw(rm)
    signs = []
    planks = []          # (centre, along, across, half-length, half-width) of each boardwalk piece, in px
    xan_ref = next((d_["structure"] for d_ in M["doors"] if d_["to"] == "HelstromXanmeer"), None)
    xan_ref = next((r for r in M["refs"] if r["id"] == xan_ref), None)
    for r in M["refs"]:
        mod = model_of(M, r)
        if xan_ref is not None and r["id"] == xan_ref["id"]:
            continue
        if r["kind"] in ("tree", "door", "marker") or any(k in mod for k in SKIP_MODELS):
            continue
        if any(k in mod for k in SIGN_MODELS):
            signs.append(P(*r["pos"][:2]))
            continue
        fp = M["models"].get(M["base_models"].get(r["base"]) or "")
        if not fp:
            continue
        target = dr if r["kind"] == "rock" else dw if any(k in mod for k in WALK_MODELS) else db
        if r["kind"] in ("activator", "furniture", "static") and target is db:
            if (M["structures"].get(r["id"]) or {}).get("area", 0) < 40000:
                continue
        k = r.get("scale") or 1.0
        if target is not dw and sum(abs(area(g)) for g in fp["rings"]) * k * k < 30000:
            continue
        for ring in fp["rings"]:
            pts = [P(*q) for q in ring_world(M, r, ring)]
            if len(pts) >= 3:
                target.polygon(pts, fill=255)
        if target is dw:
            planks.append(oriented([P(*q) for g in fp["rings"] for q in ring_world(M, r, g)]))
    # close the small gaps between a building's pieces, so each reads as one body
    bm = bm.filter(ImageFilter.MaxFilter(4 * SS + 1)).filter(ImageFilter.MinFilter(4 * SS + 1))
    rm = rm.filter(ImageFilter.GaussianBlur(4 * SS)).point(lambda v: 255 if v > 110 else 0)

    # streets and lanes under the buildings
    smask = Image.new("L", (mw, mh), 0)
    sd = ImageDraw.Draw(smask)
    for p in M.get("paths") or []:
        pts = [P(*q[:2]) for q in p.get("points") or []]
        if len(pts) < 2:
            continue
        k = p.get("kind")
        wid = (20 if k == "street" else 11 if p.get("name") and not p["name"].startswith("the walk") else 5) * SS
        sd.line(wobble(pts, 1.2 * SS, hash(p["id"]) % 997), fill=255, width=wid, joint="curve")
    for r in M.get("roads") or []:
        sd.line([P(*q) for q in r["pts"]], fill=255, width=16 * SS, joint="curve")
    smask = smask.filter(ImageFilter.GaussianBlur(SS)).point(lambda v: 255 if v > 120 else 0)
    img = tint(img, smask, S["street"])
    img = tint(img, edge_of(smask, 2 * SS if style == "woodcut" else SS), S["ink"], 0.75)
    # squares
    d = ImageDraw.Draw(img)
    for q in M.get("squares") or []:
        if q["name"] == "The Xanmeer Way":
            continue
        cx, cy = P(*q["at"])
        rr = float(q.get("r") or 600) * sc
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=S["street"], outline=S["ink"], width=SS)

    # rocks
    img = tint(img, rm, S["rock"], 0.8)
    hr = hatch(mw, mh, 7 * SS, -0.8, max(1, SS), seed=4)
    img = tint(img, ImageChops.multiply(rm, hr), S["ink"], 0.45)
    img = tint(img, edge_of(rm, SS), S["ink"], 0.6)
    # walks, plank hatched
    img = tint(img, wm, S["walk"])
    pl = Image.new("L", (mw, mh), 0)
    pd = ImageDraw.Draw(pl)
    for (cx_, cy_), (ax_, ay_), (bx_, by_), hl, hw in planks:
        # planks across the walk's length, every 5 px, the whole width
        n_ = int(2 * hl / (4 * SS))
        for k in range(n_ + 1):
            t = -hl + k * 2 * hl / max(1, n_)
            px_, py_ = cx_ + ax_ * t, cy_ + ay_ * t
            pd.line([px_ - bx_ * hw, py_ - by_ * hw, px_ + bx_ * hw, py_ + by_ * hw], fill=255, width=max(1, SS // 2))
    img = tint(img, ImageChops.multiply(wm, pl), S["ink"], 0.95)
    img = tint(img, edge_of(wm, SS), S["ink"], 0.9)
    # buildings
    img = tint(img, bm, S["building"])
    if style in ("ink", "woodcut"):
        hb_ = hatch(mw, mh, (6 if style == "ink" else 4) * SS, 0.785, max(1, SS), seed=2)
        img = tint(img, ImageChops.multiply(bm.filter(ImageFilter.MinFilter(5)), hb_), S["ink"], 0.55 if style == "ink" else 0.9)
    if style == "wash":
        sh_ = bm.filter(ImageFilter.GaussianBlur(3 * SS))
        sh_ = ImageChops.offset(sh_, 3 * SS, 3 * SS)
        img = tint(img, ImageChops.subtract(sh_, bm), (90, 80, 60), 0.35)
    img = tint(img, edge_of(bm, int((2.5 if style == "woodcut" else 1.5) * SS)), S["ink"])

    d = ImageDraw.Draw(img)
    hist = [n for n in M.get("notable") or [] if n["what"] == "hist" and n["space"] == "exterior"]
    landmarks(img, S, style, [P(*n["pos"][:2]) for n in hist], xan_ref and xanmeer_tiers(M, xan_ref, P))
    for x, y in signs:
        d.line([x, y - 8 * SS, x, y + 4 * SS], fill=S["ink"], width=SS)
        d.polygon([(x, y - 8 * SS), (x + 8 * SS, y - 6 * SS), (x, y - 4 * SS)], fill=S["ink"])

    # ---------- labels: placed greedily, largest first, never over another ----------
    placed: list[tuple[float, float, float, float]] = []
    labels = []
    occupied = np.asarray(bm.resize((mw // 4, mh // 4))) > 0

    def free(b):
        m_ = 10 * SS   # clear of the frame's line
        if b[0] < m_ or b[1] < m_ or b[2] > mw - m_ or b[3] > mh - m_:
            return False
        return not any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in placed)

    def cover(b):
        sub = occupied[int(b[1] // 4):int(b[3] // 4) + 1, int(b[0] // 4):int(b[2] // 4) + 1]
        return float(sub.mean()) if sub.size else 0.0

    face = {"big": ("Pelagiad.ttf", 30), "hall": ("Pelagiad.ttf", 19), "street": ("IMFELLDoublePica-Regular.ttf", 16),
            "num": ("Pelagiad.ttf", 15)}
    if W <= H * 1.2:   # a near-square screen: the key takes a third of the width
        face = {"big": ("Pelagiad.ttf", 28), "hall": ("Pelagiad.ttf", 16), "street": ("IMFELLDoublePica-Regular.ttf", 15),
                "num": ("Pelagiad.ttf", 14)}
    if H < 700:   # the game's own picture size (SkyUI's local map clip, 800 by 450)
        face = {"big": ("Pelagiad.ttf", 20), "hall": ("Pelagiad.ttf", 14), "street": ("IMFELLDoublePica-Regular.ttf", 13),
                "num": ("Pelagiad.ttf", 13)}

    u = 1.0 if H >= 700 else 0.7
    m100 = 100 * UNITS_PER_M * sc
    cart = (12 * SS, mh - 84 * SS * u, 12 * SS + 52 * SS * u + m100 + 30 * SS * u, mh - 12 * SS)
    placed.append(cart)
    if _letters_box:
        lbx = (mw - 230 * SS * u, 12 * SS, mw - 12 * SS, 12 * SS + (34 + 19 * _letters_box) * SS * u)
        placed.append(lbx)
    for hx, hy in [P(*n["pos"][:2]) for n in hist]:
        r_ = HIST_R * SS * 0.45
        placed.append((hx - r_, hy - r_, hx + r_, hy + r_))
    if xan_ref is not None:
        xt = xanmeer_tiers(M, xan_ref, P)
        u0, v0, u1, v1 = xt["box"]
        cs = [xt["W"](u, v) for u in (u0, u1) for v in (v0, v1)]
        placed.append((min(c[0] for c in cs), min(c[1] for c in cs), max(c[0] for c in cs), max(c[1] for c in cs)))

    def place_label(text, ax, ay, kind, glyphs=(), must=True, gap=10, reach=22):
        fn, px = face[kind]
        f = font(fn, px * SS)
        tb = f.getbbox(text)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        gs = int(px * 1.25 * SS)
        gw = len(glyphs) * (gs + 2 * SS)
        bw, bh = tw + gw + 6 * SS, max(th, gs) + 6 * SS
        best = None
        g = gap * SS
        ks = (0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 9, 12, 15, 18, 22) if kind in ("num", "letter", "numsmall") else (0, 1, 2, 3.5, 5, 7, 9, 12, 15, 18, 22)
        for dist in [k * g for k in ks if k <= reach]:
            for ang in range(0, 360, (15 if kind in ("num", "letter", "numsmall") else 30) if dist else 360):
                a = math.radians(ang)
                cx, cy = ax + dist * math.cos(a), ay + dist * math.sin(a)
                b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
                if not free(b):
                    continue
                if kind != "big":   # never further than a short step from its building
                    ex_, ey_ = min(max(ax, b[0]), b[2]), min(max(ay, b[1]), b[3])
                    if math.hypot(ex_ - ax, ey_ - ay) > MAX_LEAD_PX * SS * 0.95:
                        continue
                cost = dist + 400 * SS * cover(b)
                if best is None or cost < best[0]:
                    best = (cost, b)
            if best and best[0] < (dist + g):
                break
        if best is None:
            return None
        b = best[1]
        placed.append(b)
        labels.append({"text": text, "kind": kind, "box": b, "anchor": (ax, ay), "glyphs": list(glyphs), "f": f,
                       "gs": gs, "px": px, "th": th, "tb": tb})
        return b

    big = {"The Xanmeer", "The Hist Square", "The Landing"}
    # the ways out first, at the frame's edge where each road leaves it
    face["numsmall"] = ("Pelagiad.ttf", MIN_LABEL_PX)
    face["letter"] = ("IMFELLDoublePica-Regular.ttf", face["num"][1] + 1)
    face["exit"] = ("IMFELLDoublePica-Regular.ttf", face["street"][1] + 1)
    ways_out = exits(M, (X0, Y0, X1, Y1), P)
    for e in ways_out:
        ex, ey = P(*e["at"])
        dx, dy = e["dir"][0], -e["dir"][1]
        L = math.hypot(dx, dy) or 1
        e["px"], e["u"] = (min(max(ex, 20 * SS), mw - 20 * SS), min(max(ey, 20 * SS), mh - 20 * SS)), (dx / L, dy / L)
        ix, iy = e["px"][0] - e["u"][0] * 40 * SS, e["px"][1] - e["u"][1] * 40 * SS
        if not e["edge"]:   # the place itself, inside the frame: its ringed dot, and its name beside it
            ix, iy = e["px"]
            placed.append((ix - 11 * SS, iy - 11 * SS, ix + 11 * SS, iy + 11 * SS))
        txt = f"to {e['to']}" if e["edge"] else e["to"]
        e["label"] = place_label(txt, ix, iy, "exit", gap=8) is not None
        for back in (80, 120, 170):   # crowded by the edge: further in along the road's line
            if e["label"] or not e["edge"]:
                break
            e["px"] = (e["px"][0] - e["u"][0] * back * SS * 0.5, e["px"][1] - e["u"][1] * back * SS * 0.5)
            e["label"] = place_label(txt, e["px"][0] - e["u"][0] * 40 * SS, e["px"][1] - e["u"][1] * 40 * SS, "exit", gap=8) is not None
    inset = 0.04 * (Y1 - Y0)
    inside = (lambda x, y: X0 + inset <= x <= X1 - inset and Y0 + inset <= y <= Y1 - inset)
    named = [n for n in named if inside(*n["at"])]
    # services worked outdoors: the boat joins the Landing's label; the rootworm is its own landing; others a sign
    outdoor = {}
    for sv in M.get("services") or []:
        if sv.get("space") == "exterior" and sv["word"] in GLYPH and inside(*sv["pos"][:2]):
            k = (round(sv["pos"][0] / 400), round(sv["pos"][1] / 400))
            outdoor.setdefault(k, {"at": sv["pos"][:2], "glyphs": set()})["glyphs"].add(GLYPH[sv["word"]])
    # anchors
    sq = {q["name"]: P(*q["at"]) for q in M.get("squares") or []}
    xan = next((n for n in named if n["space"] == "HelstromXanmeer"), None)
    if xan:
        place_label("The Xanmeer", *P(*xan["door"]), "big")   # by its door, at the stair's foot
    for n in M.get("notable") or []:
        if n["what"] == "hist" and n["space"] == "exterior" and inside(*n["pos"][:2]):
            pass   # the Hist is named by its square
    for nm in ("The Hist Square", "The Landing"):
        if nm in sq:
            gl = sorted({g for o in outdoor.values() for g in o["glyphs"] if g == "boat"}) if nm == "The Landing" else ()
            place_label(nm, sq[nm][0], sq[nm][1] - (30 if nm == "The Hist Square" else 0) * SS, "big", gl)
    # streets: names along their middles, turned to the line
    street_labels = []
    for p in M.get("paths") or []:
        nm = p.get("name")
        if not nm or nm.startswith("the walk"):
            continue
        pts = [P(*q[:2]) for q in p["points"]]
        mid = p["points"][len(p["points"]) // 2]
        if inside(*mid[:2]):
            street_labels.append((nm, pts))
    # halls and trades, then homes by number
    halls = [n for n in named if not n["home"] and n["name"] not in big]
    homes = sorted([n for n in named if n["home"]], key=lambda n: (-n["at"][1], n["at"][0]))
    for o in outdoor.values():
        gl = sorted(o["glyphs"] - {"boat"})
        if gl:
            place_label("Rootworm Landing" if "worm" in gl else "", *P(*o["at"]), "hall", gl)
    lettered: list = []
    no_room = [n for n in sorted(halls, key=lambda n: -len(n["glyphs"]))
               if place_label(short(n["name"]), *P(*n["at"]), "hall", n["glyphs"]) is None]
    for n in no_room:
        ax, ay = P(*n["at"])
        if True:
            # no room beside it: a lettered roundel by the building, named in the key
            ch = "ABCDEFGHJKLMNPQRSTUVWXYZ"[len(lettered)]
            if place_label(ch, ax, ay, "letter", gap=6) is not None:
                labels[-1]["letter_of"] = n
                lettered.append((ch, n))
    for i, n in enumerate(homes, 1):
        n["num"] = i
        if homes_named:
            if place_label(n["name"], *P(*n["at"]), "hall", gap=6) is None:
                if place_label(str(i), *P(*n["at"]), "num", gap=6) is not None:
                    lettered.append((str(i), n))
        else:
            if place_label(str(i), *P(*n["at"]), "num", gap=6) is None:
                place_label(str(i), *P(*n["at"]), "numsmall", gap=5)
    # street names in what space is left
    rot_labels = []
    for nm, pts in street_labels:
        f = font(*face["street"][:1], face["street"][1] * SS)
        tw = f.getlength(nm)
        L = [math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(1, len(pts))]
        tot = sum(L)
        if tot < tw * 0.7:   # a walk much shorter than its name: named by the square it serves
            continue
        done = False
        for frac in (0.5, 0.35, 0.65, 0.2, 0.8):
            acc, i = 0.0, 0
            while i < len(L) - 1 and acc + L[i] < tot * frac:
                acc += L[i]; i += 1
            # the chord around that point, as long as the name
            j = i
            span = 0.0
            while j < len(L) - 1 and span < tw:
                span += L[j]; j += 1
            a0, a1 = pts[i], pts[j + 1 if j + 1 < len(pts) else j]
            ang = math.degrees(math.atan2(a1[1] - a0[1], a1[0] - a0[0]))
            if ang > 90:
                ang -= 180
            if ang < -90:
                ang += 180
            cx, cy = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2
            th = f.getbbox(nm)[3]
            ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
            bw, bh = tw * ca + th * sa, tw * sa + th * ca
            b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
            if free(b):
                placed.append(b)
                rot_labels.append((nm, cx, cy, ang, f, b))
                done = True
                break
        if not done:
            rot_labels.append((nm, None, None, None, f, None))

    # ---------- the fog ----------
    revealed = None
    if fog:
        route = default_route(M, named)
        fm = Image.new("L", (mw, mh), 0)
        fd = ImageDraw.Draw(fm)
        R = 2200 * sc
        for x, y in route:
            px_, py_ = P(x, y)
            fd.ellipse([px_ - R, py_ - R, px_ + R, py_ + R], fill=255)
        n = noise(mw, mh, 50, 12)
        fm = fm.filter(ImageFilter.GaussianBlur(40 * SS))
        fa = np.clip((np.asarray(fm, np.float32) / 255.0 - 0.35 + 0.3 * (n - 0.5)) * 3.0, 0, 1)
        revealed = fa
        cloud = paper(mw, mh, S["fog"], seed=21)
        img = Image.composite(img, cloud, Image.fromarray((fa * 255).astype(np.uint8)))
        # the Xanmeer and the Hist stand above the marsh: seen from afar, they are on the map before they are reached
        landmarks(img, S, style, [P(*n["pos"][:2]) for n in hist], xan_ref and xanmeer_tiers(M, xan_ref, P))

    def seen(x, y):
        if revealed is None:
            return True
        return revealed[min(mh - 1, max(0, int(y))), min(mw - 1, max(0, int(x)))] > 0.5

    # ---------- draw the labels ----------
    d = ImageDraw.Draw(img)
    ink, halo = S["ink"], S["halo"]
    drawn = []
    for lb in labels:
        b, (ax, ay) = lb["box"], lb["anchor"]
        if not seen(ax, ay):
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if math.hypot(cx - ax, cy - ay) > 14 * SS:
            ex = min(max(ax, b[0]), b[2]); ey = min(max(ay, b[1]), b[3])
            n_ = max(2, int(math.hypot(ex - ax, ey - ay) / (5 * SS)))
            for k in range(1, n_):   # a dotted lead, so it never reads as a post or a fence
                px_, py_ = ax + (ex - ax) * k / n_, ay + (ey - ay) * k / n_
                d.ellipse([px_ - .9 * SS, py_ - .9 * SS, px_ + .9 * SS, py_ + .9 * SS], fill=ink)
            d.ellipse([ax - 2.5 * SS, ay - 2.5 * SS, ax + 2.5 * SS, ay + 2.5 * SS], fill=ink)
        x = b[0] + 3 * SS
        if lb["kind"] in ("num", "letter", "numsmall"):
            r = max(b[2] - b[0], b[3] - b[1]) / 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=halo, outline=ink, width=SS)
            tw = d.textlength(lb["text"], font=lb["f"])
            d.text((cx - tw / 2, cy - lb["th"] / 2 - lb["tb"][1]), lb["text"], font=lb["f"], fill=ink)
            drawn.append(lb); continue
        for gk in lb["glyphs"]:
            glyph(d, gk, x + lb["gs"] / 2, cy, lb["gs"], ink, halo)
            x += lb["gs"] + 2 * SS
        sw = 4 * SS if lb["kind"] == "big" else 3 * SS
        d.text((x, cy - lb["th"] / 2 - lb["tb"][1]), lb["text"], font=lb["f"], fill=S["label"],
               stroke_width=sw, stroke_fill=halo)
        drawn.append(lb)
    for nm, cx, cy, ang, f, b in rot_labels:
        if cx is None or not seen(cx, cy):
            continue
        tw = int(f.getlength(nm)) + 8 * SS
        th = f.getbbox(nm)[3] + 6 * SS
        t = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        td.text((4 * SS, 2 * SS), nm, font=f, fill=S["label"] + (255,), stroke_width=3 * SS, stroke_fill=halo + (255,))
        t = t.rotate(-ang, expand=True, resample=Image.BICUBIC)
        img.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t)

    d = ImageDraw.Draw(img)
    arrows = Image.new("L", (mw, mh), 0)
    ad = ImageDraw.Draw(arrows)
    for e in ways_out:
        if not e.get("label") or not seen(*e["px"]):
            continue
        (x, y), (ux, uy) = e["px"], e["u"]
        if not e["edge"]:   # the place at the road's end: a ringed dot, as a mapmaker marks a settlement
            d.ellipse([x - 9 * SS, y - 9 * SS, x + 9 * SS, y + 9 * SS], fill=halo, outline=ink, width=2 * SS)
            d.ellipse([x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS], fill=ink)
            ad.ellipse([x - 30 * SS, y - 30 * SS, x + 30 * SS, y + 30 * SS], fill=255)
            continue
        tip = (x, y)
        base = (x - ux * 22 * SS, y - uy * 22 * SS)
        d.line([base, tip], fill=ink, width=3 * SS)
        ad.ellipse([x - 30 * SS, y - 30 * SS, x + 30 * SS, y + 30 * SS], fill=255)
        d.polygon([tip, (tip[0] - ux * 12 * SS - uy * 7 * SS, tip[1] - uy * 12 * SS + ux * 7 * SS),
                   (tip[0] - ux * 12 * SS + uy * 7 * SS, tip[1] - uy * 12 * SS - ux * 7 * SS)], fill=ink)
    # north and scale, in the map's lower left
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(cart, 8 * SS * u, fill=halo, outline=ink, width=SS)
    fN = font("Pelagiad.ttf", int(16 * u) * SS)
    north(d, cart[0] + 24 * SS * u, cart[3] - 22 * SS * u, 26 * SS * u, ink, halo, fN)
    sx, sy = cart[0] + 52 * SS * u, cart[3] - 22 * SS * u
    for k in range(2):
        d.rectangle([sx + k * m100 / 2, sy, sx + (k + 1) * m100 / 2, sy + 6 * SS * u], fill=ink if k == 0 else halo,
                    outline=ink, width=SS)
    fS = font("Pelagiad.ttf", max(13, int(15 * u)) * SS)
    d.text((sx, sy - 20 * SS * max(u, .9)), "0", font=fS, fill=ink)
    tw = d.textlength("100 m", font=fS)
    d.text((sx + m100 - tw / 2, sy - 20 * SS * max(u, .9)), "100 m", font=fS, fill=ink)
    # a frame
    d.rectangle([3 * SS, 3 * SS, mw - 3 * SS, mh - 3 * SS], outline=ink, width=2 * SS)

    full = paper(Wd, Hd, S["paper"], seed=3) if key_frac else img
    if key_frac:
        full.paste(img, (0, 0))
        kd = ImageDraw.Draw(full)
        kx = mw + 22 * SS
        fT = font("Pelagiad.ttf", 30 * SS)
        kd.text((kx, 24 * SS), title or M.get("title") or place.title(), font=fT, fill=S["label"])
        fK = font("Pelagiad.ttf", 15 * SS)
        y = 74 * SS
        used = sorted({g for lb in labels for g in lb["glyphs"]})
        for gk in used:
            glyph(kd, gk, kx + 11 * SS, y + 10 * SS, 20 * SS, ink, halo)
            kd.text((kx + 28 * SS, y), GLYPH_WORDS[gk], font=fK, fill=S["label"])
            y += 25 * SS
        y += 10 * SS
        kd.text((kx, y), "Homes", font=font("Pelagiad.ttf", 19 * SS), fill=S["label"]); y += 28 * SS
        cols = 2 if W > H * 1.2 else 1
        col_w = (Wd - kx - 10 * SS) / cols
        rows = math.ceil(len(homes) / cols)
        for i, n in enumerate(homes):
            if fog and not seen(*P(*n["at"])):
                txt = f"{n['num']}  not yet seen"
            else:
                txt = f"{n['num']}  {n['name']}"
            cx_ = kx + (i // rows) * col_w
            cy_ = y + (i % rows) * 22 * SS
            kd.text((cx_, cy_), txt, font=fK, fill=S["label"])
        y += rows * 22 * SS + 18 * SS
        if lettered:
            kd.text((kx, y), letters_title(M, lettered), font=font("Pelagiad.ttf", 19 * SS), fill=S["label"]); y += 28 * SS
            for ch, n in lettered:
                kd.text((kx, y), f"{ch}  {n['name']}", font=fK, fill=S["label"]); y += 22 * SS
            y += 14 * SS
        legend = ("street", "boardwalk", "water", "rock", "tree", "sign") if y + (30 + 6 * 26) * SS < Hd else ()
        if legend:
            kd.text((kx, y), "On the map", font=font("Pelagiad.ttf", 19 * SS), fill=S["label"]); y += 30 * SS
        for what in legend:
            x0_, y0_ = kx, y
            if what == "street":
                kd.rectangle([x0_, y0_ + 4 * SS, x0_ + 34 * SS, y0_ + 14 * SS], fill=S["street"], outline=ink, width=SS)
            elif what == "boardwalk":
                kd.rectangle([x0_, y0_ + 2 * SS, x0_ + 34 * SS, y0_ + 16 * SS], fill=S["walk"], outline=ink, width=SS)
                for t in range(4, 34, 5):
                    kd.line([x0_ + t * SS, y0_ + 2 * SS, x0_ + (t - 3) * SS, y0_ + 16 * SS], fill=ink, width=max(1, SS // 2))
            elif what == "water":
                kd.rectangle([x0_, y0_, x0_ + 34 * SS, y0_ + 18 * SS], fill=S["water"] if style != "ink" else (205, 214, 205),
                             outline=ink if style == "woodcut" else None)
                for t in (5, 11):
                    kd.line([(x0_ + u * SS, y0_ + (t + 1.5 * math.sin(u * .5)) * SS) for u in range(0, 35, 2)],
                            fill=ink if style == "woodcut" else (90, 110, 120), width=max(1, SS))
            elif what == "rock":
                kd.ellipse([x0_, y0_, x0_ + 34 * SS, y0_ + 18 * SS], fill=S["rock"], outline=ink, width=SS)
            elif what == "tree":
                for u in (8, 17, 26):
                    kd.ellipse([x0_ + (u - 5) * SS, y0_ + 3 * SS, x0_ + (u + 5) * SS, y0_ + 13 * SS], fill=ink if style == "woodcut" else (150, 140, 100), outline=ink)
            else:
                kd.line([x0_ + 17 * SS, y0_, x0_ + 17 * SS, y0_ + 18 * SS], fill=ink, width=SS)
                kd.polygon([(x0_ + 17 * SS, y0_), (x0_ + 27 * SS, y0_ + 3 * SS), (x0_ + 17 * SS, y0_ + 6 * SS)], fill=ink)
            words = {"street": "street or road", "boardwalk": "boardwalk, bridge or jetty", "water": "water",
                     "rock": "rock", "tree": "trees", "sign": "signpost"}[what]
            kd.text((x0_ + 44 * SS, y0_), words, font=fK, fill=S["label"])
            y += 26 * SS
    else:
        if lettered and not _letters_box:   # a frame with no panel: draw again with a key box reserved
            return render(place, style, size, fog, out, box, title, cache, homes_named, _letters_box=len(lettered))
        if lettered:
            kd = ImageDraw.Draw(img)
            fK = font("Pelagiad.ttf", 13 * SS)
            kd.rounded_rectangle(lbx, 8 * SS * u, fill=halo, outline=ink, width=SS)
            ty = lbx[1] + 8 * SS
            kd.text((lbx[0] + 10 * SS, ty), letters_title(M, lettered), font=font("Pelagiad.ttf", 15 * SS), fill=S["label"])
            ty += 22 * SS
            for ch, n in lettered:
                kd.text((lbx[0] + 10 * SS, ty), f"{ch}  {n['name']}", font=fK, fill=S["label"]); ty += 19 * SS * u
        full = img
    final = full.resize((W, H), Image.LANCZOS)
    path = Path(out) if out else Path.home() / f".argonia/scratch/localmap/{place}-{style}{'-fog' if fog else ''}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    final.save(path)

    # ---------- bars ----------
    def lead(lb):
        b, (ax, ay) = lb["box"], lb["anchor"]
        ex, ey = min(max(ax, b[0]), b[2]), min(max(ay, b[1]), b[3])
        return math.hypot(ex - ax, ey - ay) / SS
    longest = max((lead(lb) for lb in labels if lb["kind"] != "big"), default=0.0)
    # a solid black field: dark in every pixel of a 9 px square, off the buildings; none may touch a building
    g_ = np.asarray(img.convert("L"))
    dark = Image.fromarray(((g_ < 70) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9 * SS + 1))
    field = ImageChops.subtract(ImageChops.subtract(dark.filter(ImageFilter.MaxFilter(9 * SS + 1)), bm), arrows)
    tmask = np.asarray(ImageChops.multiply(field.filter(ImageFilter.MaxFilter(3)), edge_of(bm, SS))) > 0
    e_ = 16 * SS   # the frame's own line and the way-out arrows on it are not a field
    tmask[:e_, :] = tmask[-e_:, :] = False
    tmask[:, :e_] = tmask[:, -e_:] = False
    touching = int(tmask.sum())
    t_at = [round(float(v) / SS) for v in np.argwhere(tmask).mean(axis=0)[::-1]] if touching else None
    boxes = [lb["box"] for lb in labels] + [r[5] for r in rot_labels if r[5]]
    overl = sum(1 for i in range(len(boxes)) for j in range(i + 1, len(boxes))
                if boxes[i][0] < boxes[j][2] and boxes[j][0] < boxes[i][2] and boxes[i][1] < boxes[j][3] and boxes[j][1] < boxes[i][3])
    small = min([lb["px"] for lb in labels] + [face["street"][1]]) if labels else 0
    unplaced = [n["name"] for n in halls if not any(lb["text"] == short(n["name"]) or lb.get("letter_of") is n for lb in labels)]
    unplaced += [n["name"] for n in homes if not any(lb["text"] in (str(n.get("num")), n["name"]) for lb in labels)]
    for nm in ("The Xanmeer", "The Hist Square", "The Landing"):
        if nm in [n["name"] for n in named] + [q["name"] for q in M.get("squares") or [] if inside(*q["at"])] and not any(lb["text"] == nm for lb in labels):
            unplaced.append(nm)
    streets_missing = [r[0] for r in rot_labels if r[1] is None]
    res = {"png": str(path), "size": [W, H], "style": style, "fog": fog, "named_held": len(named),
           "named_drawn": len(named) - len([u for u in unplaced if u not in big]), "unplaced": unplaced,
           "streets_unnamed": streets_missing, "label_overlaps": overl, "smallest_label_px": small,
           "ways_out": [e["to"] for e in ways_out if e.get("label")],
           "ways_out_unlabelled": [e["to"] for e in ways_out if not e.get("label")],
           "longest_lead_px": round(longest, 1), "black_field_touching_buildings_px": touching, "black_field_at": t_at,
           "lettered": [f"{ch} {n['name']}" for ch, n in lettered],
           "north": True, "scale_m": 100, "ok": longest <= MAX_LEAD_PX and touching == 0 and not unplaced and not [e for e in ways_out if not e.get("label")] and overl == 0 and small >= MIN_LABEL_PX}
    return res


def render_set(place: str, outdir: Path) -> list[dict]:
    spec_p = ROOT / "newworld" / "places" / place / "localmap.json"
    spec = json.loads(spec_p.read_text()) if spec_p.exists() else {"frames": []}
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for st in STYLES:
        rows.append(dict(render(place, st, (1920, 1080), False, str(outdir / f"{st}-wide.png"), None, spec.get("title")), sheet="wide"))
        rows.append(dict(render(place, st, (1080, 1080), False, str(outdir / f"{st}-square.png"), None, spec.get("title")), sheet="square"))
        for fr in spec["frames"]:
            rows.append(dict(render(place, st, (800, 450), False, str(outdir / f"{st}-{fr['id']}.png"), fr["box"],
                                    spec.get("title"), homes_named=True), sheet=fr["id"], frame=fr["name"]))
        rows.append(dict(render(place, st, (1920, 1080), True, str(outdir / f"{st}-fog.png"), None, spec.get("title")), sheet="fog"))
    (outdir / "bars.json").write_text(json.dumps(rows, indent=1))
    return rows


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places localmap", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--style", default="ink", choices=sorted(STYLES))
    ap.add_argument("--fog", action="store_true")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--box", help="x0,y0,x1,y1 in game units (default: the place's footprints)")
    ap.add_argument("--title")
    ap.add_argument("--homes-named", action="store_true", help="each home by its name on the map, no key")
    ap.add_argument("--out")
    ap.add_argument("--set", help="render every sheet into this folder")
    a = ap.parse_args(argv)
    if a.set:
        rows = render_set(a.place, Path(a.set))
        for r in rows:
            print(Path(r["png"]).name, "ok" if r["ok"] else "FAIL", r["unplaced"], r["label_overlaps"], r["smallest_label_px"])
        return 0 if all(r["ok"] for r in rows) else 1
    w, h = (int(v) for v in a.size.lower().split("x"))
    box = [float(v) for v in a.box.split(",")] if a.box else None
    res = render(a.place, a.style, (w, h), a.fog, a.out, box, a.title, homes_named=a.homes_named)
    print(json.dumps(res, indent=1))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
