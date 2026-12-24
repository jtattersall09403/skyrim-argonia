"""How a room's walls are composed, read the same way of Skyrim's own rooms and of ours (decision 0034): each wall cut into bays by its
posts, its doors and its corners, and in each bay what stands at its foot, what hangs over it, how high, how wide and on whose middle.

    ~/.argonia/bin/heavy python -m tools.places.placing.wallread skyrim           into newworld/sources/life/skyrim_walls.json
    ~/.argonia/bin/heavy python -m tools.places.placing.wallread <place> [--rooms A,B]"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

from .density import SHELL, FURNISHES, SKYRIM, pieces

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "newworld/sources/life/skyrim_walls.json"
AGAINST = 0.3        # m off the wall: what is nearer belongs to it
POST = 0.08          # m proud of the wall for most of its height: it parts two bays
LEAST = 0.5          # m: a shorter stretch of wall is a corner, not a bay
KINDS = ("home", "rich house", "inn", "general store", "apothecary", "smith", "temple", "guard room", "hall", "books and learning")
WHAT = (("light", r"candle|sconce|lantern|torch|brazier"), ("shelf", r"shelf|shelves|cupboard"), ("cloth", r"tapestry|banner|rug|cloth|curtain|weav|hangingcloth"), ("arms", r"weapon|shield|sword|axe|plaque|mace|bow|dagger"),
        ("trophy", r"head|antler|pelt|hide|horn|skull|mounted|trophy|mammoth|sabre"), ("food and herbs", r"garlic|herb|elves|lavender|fish|rabbit|pheasant|meat|hangingmoss|frostmirriam|goat|leek|dried"),
        ("tools and pans", r"pot|pan|ladle|rack|hook|tool|saw|broom|tongs|kettle|basket"), ("picture or map", r"map|paint|picture|mirror|sign|wreath|charm|mask|totem"))


def what(name: str) -> str:
    return next((k for k, w in WHAT if re.search(w, name, re.I)), "other")


def bays(f) -> list:
    """[(from, to, window)] along a wall: cut where a door is open to its foot or a post stands proud of it; `window` the stretch of a window in it."""
    cut = [(o["along"][0], o["along"][1]) for o in f.openings if o["z"][0] < 0.5]
    cut += [tuple(p["along"]) for p in f.proud if p["depth"] >= POST and p["z"][0] < 0.5 and p["z"][1] > 1.8 and p["along"][1] - p["along"][0] < 0.8]
    at, out = 0.0, []
    for a, b in [*sorted(cut), (f.length, f.length)]:
        if a - at >= LEAST:
            win = [o["along"] for o in f.openings if o["z"][0] >= 0.5 and o["along"][0] < a and o["along"][1] > at]
            out.append((at, a, win))
        at = max(at, b)
    return out


def on_wall(f, q: np.ndarray):
    """(from, to, low, high, off) of points on a wall: along it, over its floor and how far their nearest is off it; None where they are another wall's."""
    a, t, n = np.asarray(f.a), np.asarray(f.tan), np.asarray(f.into)
    d = (q[:, :2] - a) @ n
    u = (q[:, :2] - a) @ t
    mid = float(np.median(u))
    if not -0.1 < mid < f.length + 0.1 or d.min() < -0.35 or d.min() > AGAINST or q[:, 2].min() - f.floor > 3.5 or q[:, 2].max() < f.floor:
        return None
    return float(u.min()), float(u.max()), float(q[:, 2].min() - f.floor), float(q[:, 2].max() - f.floor), float(d.min()), float(d.max())


def read(survey, stands: list) -> list:
    """The bays of the room, each {width, high, window, foot: [...], hung: [...]}, places along it in metres from its middle."""
    faces = [f for f in survey.faces if not f.low and f.length >= LEAST and f.height >= 1.6]
    mine: dict = {}
    for s in stands:
        if s["tris"] is None or float((s["hi"] - s["lo"]).max()) < 0.18:
            continue
        q = s["tris"].reshape(-1, 3)
        got = [(abs(w[4]), n, w) for n, f in enumerate(faces) if (w := on_wall(f, q)) and (w[5] - w[4] < 1.3)]
        if not got:
            continue
        _d, n, w = min(got)
        up, deep = w[2] > 0.45, w[5] - w[4]
        if up and deep > 0.6 and w[1] - w[0] < deep:       # it stands out from another wall, or hangs from the roof
            continue
        mine.setdefault(n, []).append(dict(name=s["name"], what=what(s["name"]), up=up, w=w))
    out = []
    for n, f in enumerate(faces):
        for a, b, win in bays(f):
            c = (a + b) / 2
            has = [m for m in mine.get(n, ()) if a - 0.15 <= (m["w"][0] + m["w"][1]) / 2 <= b + 0.15]
            say = [dict(name=m["name"], what=m["what"], at=round((m["w"][0] + m["w"][1]) / 2 - c, 2), wide=round(m["w"][1] - m["w"][0], 2), low=round(m["w"][2], 2), high=round(m["w"][3], 2), up=m["up"]) for m in has]
            out.append(dict(width=round(b - a, 2), high=round(f.height, 2), window=[[round(x - c, 2) for x in w] for w in win],
                            foot=[{k: v for k, v in q.items() if k != "up"} for q in say if not q["up"]], hung=[{k: v for k, v in q.items() if k != "up"} for q in say if q["up"] and q["high"] < 3.6]))
    return out


def hangs(b: dict) -> list:
    """What truly hangs in a bay: not what stands on a piece against the wall or on one of its shelves."""
    return [h for h in b["hung"] if h["what"] in ("light", "shelf") or not any(
        q["wide"] >= 0.25 and q["low"] < h["low"] < q["high"] + 0.12 and q["at"] - q["wide"] / 2 - 0.05 < h["at"] < q["at"] + q["wide"] / 2 + 0.05 for q in b["foot"] + [x for x in b["hung"] if x["what"] == "shelf"])]


def said(rooms: list) -> dict:
    """What the bays of these rooms have in common. Numbers are [the tenth, fiftieth, ninetieth part]."""
    every = [dict(b, hung=hangs(b)) for r in rooms for b in r]
    if not every:
        return {}
    def p(v):
        return [round(float(x), 2) for x in np.percentile(v, (10, 50, 90))] if len(v) else None
    hung = [(b, h) for b in every for h in b["hung"]]
    over = []
    for b, h in hung:
        under = [q for q in b["foot"] if min(q["at"] + q["wide"] / 2, h["at"] + h["wide"] / 2) - max(q["at"] - q["wide"] / 2, h["at"] - h["wide"] / 2) > 0.5 * min(h["wide"], q["wide"]) and q["wide"] >= 0.4]
        if under:
            q = max(under, key=lambda x: x["wide"])
            over.append((abs(q["at"] - h["at"]), h["wide"] / q["wide"], h["low"] - q["high"]))
    first = [h for _, h in hung if h["what"] not in ("light", "shelf")]
    many = [sum(h["what"] != "light" for h in b["hung"]) for b in every]
    pairs = [b for b in every if any(abs(x["at"] + y["at"]) < 0.15 and x["name"] == y["name"] and abs(x["at"]) > 0.2 for i, x in enumerate(b["hung"]) for y in b["hung"][i + 1:])]
    return dict(rooms=len(rooms), bays=len(every), bay_width=p([b["width"] for b in every]),
                bays_with_something_hung=round(np.mean([m > 0 for m in many]), 2), bays_with_something_at_the_foot=round(np.mean([bool(b["foot"]) for b in every]), 2),
                bays_with_neither=round(np.mean([not b["foot"] and not b["hung"] for b in every]), 2),
                bays_from_2_m_with_neither=round(np.mean([not b["foot"] and not b["hung"] for b in every if b["width"] >= 2] or [0]), 2),
                hung_in_a_bay_that_has_any=p([m for m in many if m]), hung_middle_height=p([(h["low"] + h["high"]) / 2 for h in first]), hung_foot_height=p([h["low"] for h in first]), hung_width=p([h["wide"] for h in first]),
                hung_width_to_bay=p([h["wide"] / b["width"] for b, h in hung if h["what"] not in ("light",)]), hung_off_the_bays_middle=p([abs(h["at"]) / b["width"] for b, h in hung if h["what"] not in ("light", "shelf")]),
                hung_over_furniture=round(len(over) / max(1, len(hung)), 2), off_the_furnitures_middle_m=p([o[0] for o in over]), width_to_the_furniture=p([o[1] for o in over]), gap_over_the_furniture_m=p([o[2] for o in over]),
                hung_across_a_window=round(np.mean([any(min(w[1], h["at"] + h["wide"] / 2) - max(w[0], h["at"] - h["wide"] / 2) > 0.1 for w in b["window"]) for b, h in hung] or [0]), 3), bays_with_a_pair=round(len(pairs) / len(every), 3),
                kinds={k: sum(h["what"] == k for _, h in hung) for k in [*dict(WHAT), "other"]})


def cell_of(tris, stands) -> list:
    from .survey import Survey
    here = np.array([(s["lo"] + s["hi"]) / 2 for s in stands])
    lo, hi = here.min(0) - 3, here.max(0) + 3
    near = tris[((tris.max(1) > lo) & (tris.min(1) < hi)).all(1)]
    return read(Survey(near), stands) if len(near) else []


def main(argv: list) -> int:
    from tools.places.draft_bundle import catalogue
    cat = catalogue()
    if argv[0] != "skyrim":
        from .density import split
        only = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
        for d in sorted((ROOT / "newworld/places" / argv[0] / "spaces").iterdir()):
            if d.name == "exterior" or only and d.name not in only or not (d / "refs.jsonl").exists():
                continue
            tris, stands = split([json.loads(x) for x in (d / "refs.jsonl").read_text().splitlines() if x.strip()], cat)
            if len(tris) and stands:
                print(d.name, json.dumps(said([cell_of(tris, stands)])), flush=True)
        return 0
    from . import markets
    cells = markets.insides(markets.ESM.read_bytes())
    got: dict = {}
    for kind in KINDS:
        for cell in sorted(c for c in cells if re.search(SKYRIM[kind], c) and not re.search(r"Cellar|Basement|Jail|Catacomb", c)):
            tris, stands = pieces([(*r, None) for r in cells[cell]], cat, lambda b, _r: (b.get("kind") == "building" or bool(SHELL.search(str(b.get("model") or "")))) and not FURNISHES.search(str(b.get("model") or "").rsplit("/", 1)[-1]))
            if not len(tris) or not stands:
                continue
            try:
                got.setdefault(kind, {})[cell] = cell_of(tris, stands)
            except (MemoryError, ValueError, IndexError) as e:
                print(kind, cell, "not read:", repr(e)[:120], flush=True)
                continue
            print(kind, cell, json.dumps({k: v for k, v in said([got[kind][cell]]).items() if k in ("bays", "bays_with_something_hung", "bays_with_neither")}), flush=True)
    say = {k: said(list(v.values())) for k, v in got.items()}
    say["every fitted room"] = said([r for v in got.values() for r in v.values()])
    OUT.write_text(json.dumps(dict(source="Skyrim.esm, its models as our load order draws them", unit="see tools/places/placing/wallread.py", kinds=say), indent=1) + "\n")
    print(json.dumps(say["every fitted room"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
