"""`python -m tools.places furniture_kit`: the furniture kit, measured from how makers used each piece.

The owner's city kit places its own parts exactly because it knows each part: its size, its frame, its front and
back, what joins it and how its assemblies go together. A piece of Skyrim's or a mod's carries none of that written
down, so it is measured here from every source interior we hold (out/places/bundles/src.*): each piece as its maker
stood it, read from its real triangles.

    furniture_kit build [--limit N]          every source interior read; writes ~/.argonia/cache/furniture_kit/
                                             pieces.json (a piece's measured properties) and assemblies.jsonl
                                             (every arrangement a maker composed, whole, with its relative places)
    furniture_kit show <words of an editor id, or a form key>
                                             a piece's properties and the arrangements makers built round it
    furniture_kit like <words> [--with <words> ...] [--kind <room kind>]
                                             the arrangements round such a piece, the fullest first

A piece's properties: its real size; the side makers back to a wall and how far off it (`back`, `gap`); its front
(the side away from the wall, or for a seat the side that faces what it is drawn up to); what makers stand on it and
at it. An arrangement is one anchor (a table, a bed, a counter, a shelf, a hearth's bench) with what its maker set
`on` it (where across its top, on which board, turned how) and `at` it (at which side, how far along, how close,
turned how): the composition of a level designer, kept whole. `layout` places an arrangement as one group.

Sides are the piece's own: -y, +y, -x, +x of its model. Lengths are metres. The files are derived from game and mod
data and stay on the machine, never committed.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLES = ROOT / "out/places/bundles"
OUT = Path.home() / ".argonia/cache/furniture_kit"   # one copy a machine, shared by every worktree
UNITS = 70.0
SIDES = ("-y", "+x", "+y", "-x")
NORMAL = {"-y": (0.0, -1.0), "+x": (1.0, 0.0), "+y": (0.0, 1.0), "-x": (-1.0, 0.0)}
SHELL = re.compile(r"wall|floor|interior|shell|ceiling|roof|corner|platform|plank|hut|house|room|cave|hall|stair|"
                   r"corridor|tunnel|pillar|column|beam|door|window|rubble|rock|cliff|dirt|mound", re.I)
SKIP_KINDS = ("marker", "actor", "light", "sound", "door")


def _shape(model: str | None, cache: dict) -> dict | None:
    """A model's real reach in its own frame, in metres."""
    import numpy as np

    from tools.places.look import outline
    if not model:
        return None
    k = model.lower()
    if k not in cache:
        t = outline.model_tris(k)
        if t is None or not len(t):
            cache[k] = None
        else:
            P = np.asarray(t, float).reshape(-1, 3) / UNITS
            cache[k] = {"lo": P.min(0), "hi": P.max(0), "tris": np.asarray(t, float) / UNITS}
    return cache[k]


def _pieces(src: Path, sp: Path, bases: dict, cache: dict) -> list[dict]:
    import numpy as np

    from tools.places import xform
    out = []
    for line in (sp / "refs.jsonl").read_text().splitlines():
        r = json.loads(line)
        b = bases.get(r.get("base"))
        if not b or b.get("kind") in SKIP_KINDS or "disabled" in (r.get("flags") or []) or not r.get("pos"):
            continue
        sh = _shape(b.get("model"), cache)
        if sh is None:
            continue
        rot = r.get("rot") or [0, 0, 0]
        sc = float(r.get("scale") or 1.0)
        M = np.asarray(xform.matrix([v / UNITS for v in r["pos"]], rot, sc), float)
        lo, hi = sh["lo"] * sc, sh["hi"] * sc
        size = hi - lo
        c = M[:3, :3] @ ((sh["lo"] + sh["hi"]) / 2) + M[:3, 3]
        tilt = max(abs(math.sin(rot[0])), abs(math.sin(rot[1])))
        ed = b.get("edid") or ""
        big = max(size[0], size[1]) > 4.5 or size[2] > 3.4
        out.append({"id": r["id"], "base": r["base"], "edid": ed, "kind": b.get("kind"), "model": b.get("model"),
                    "M": M, "lo": lo, "hi": hi, "size": size, "c": c, "yaw": float(rot[2]), "tilt": tilt, "sc": sc,
                    "z0": float(c[2] - size[2] / 2), "z1": float(c[2] + size[2] / 2), "sh": sh,
                    "shell": big or bool(SHELL.search(ed)) and b.get("kind") in ("static", "building", "other"),
                    "seat": bool(((b.get("furniture") or {}).get("markers")))})
    return out


def _local(a: dict, p) -> tuple[float, float]:
    """A world point in the anchor's own plan frame, about its middle."""
    import numpy as np
    R = a["M"][:2, :2] / a["sc"]
    d = np.asarray(p[:2], float) - a["c"][:2]
    v = R.T @ d
    return float(v[0]), float(v[1])


def _turn(a: dict, b: dict) -> float:
    """The member's turn against its anchor's, in degrees (-180, 180], counter-clockwise seen from above."""
    d = -(b["yaw"] - a["yaw"])   # our turns run clockwise
    return round(math.degrees((d + math.pi) % (2 * math.pi) - math.pi), 1)


def _walls(pieces: list[dict]):
    """Points over the room's fabric, for reading which side of a piece a wall stands at."""
    import numpy as np
    from scipy.spatial import cKDTree
    pts = []
    n = 0
    for p in pieces:
        if not p["shell"]:
            continue
        t = (p["sh"]["tris"].reshape(-1, 3) * p["sc"]) @ (p["M"][:3, :3] / p["sc"]).T + p["M"][:3, 3]
        t = t.reshape(-1, 3, 3)
        n += len(t)
        if n > 600000:
            return None
        e = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1))
        k = np.clip(np.ceil(e / 0.08).astype(int), 1, 40)
        for kk in np.unique(k):
            G = t[k == kk]
            ij = [(i / kk, j / kk) for i in range(kk + 1) for j in range(kk + 1 - i)]
            u = np.array([a for a, _ in ij])[None, :, None]
            v = np.array([b for _, b in ij])[None, :, None]
            pts.append((G[:, None, 0] * (1 - u - v) + G[:, None, 1] * u + G[:, None, 2] * v).reshape(-1, 3))
    if not pts:
        return None
    return cKDTree(np.concatenate(pts))


def _backed(a: dict, tree) -> dict[str, float]:
    """Each of the piece's sides a wall stands at, and how far off: three probes across the side at two heights,
    a wall where most of them find fabric within 0.35 m."""
    import numpy as np
    out = {}
    R = a["M"][:2, :2] / a["sc"]
    for side in SIDES:
        n = np.array(NORMAL[side])
        ax = 0 if n[0] else 1
        half, wide = a["size"][ax] / 2, a["size"][1 - ax]
        t = np.array([-n[1], n[0]])
        ds = []
        for u in (-0.3, 0.0, 0.3):
            for f in (0.35, 0.8):
                best = None
                for step in (0.03, 0.1, 0.17, 0.24, 0.31):
                    loc = n * (half + step) + t * u * wide
                    w = np.array([*(R @ loc + a["c"][:2]), a["z0"] + f * a["size"][2]])
                    if tree.query(w, distance_upper_bound=0.06)[0] < 0.06:
                        best = step
                        break
                ds.append(best)
        got = [d for d in ds if d is not None]
        if len(got) >= 4:
            out[side] = round(float(np.median(got)), 2)
    return out


def _cell(src: Path, sp: Path, bases: dict, cache: dict, kind: str | None) -> list[dict]:
    """Every arrangement of one interior: each anchor with what stands on it and at it."""
    pieces = _pieces(src, sp, bases, cache)
    things = [p for p in pieces if not p["shell"] and p["tilt"] < 0.2]
    if not things:
        return []
    tree = _walls(pieces)
    # what each thing rests on: the smallest bigger thing whose plan covers its middle and whose height holds its foot
    for p in things:
        p["on"] = None
        best = None
        for a in things:
            if a is p or a["size"][0] * a["size"][1] <= p["size"][0] * p["size"][1]:
                continue
            x, y = _local(a, p["c"])
            if abs(x) <= a["size"][0] / 2 + 0.02 and abs(y) <= a["size"][1] / 2 + 0.02 \
                    and a["z0"] + 0.12 <= p["z0"] <= a["z1"] + 0.12:
                area = a["size"][0] * a["size"][1]
                if best is None or area < best[0]:
                    best = (area, a)
        if best:
            p["on"] = best[1]
    floor = [p for p in things if p["on"] is None]
    anchors = [p for p in floor if max(p["size"][:2]) >= 0.5 and p["size"][2] >= 0.25]
    # what stands at an anchor: a smaller floor thing within 0.9 m of its plan, given to its nearest anchor
    at = defaultdict(list)
    for p in floor:
        best = None
        for a in anchors:
            if a is p or a["size"][0] * a["size"][1] <= p["size"][0] * p["size"][1] * 1.05:
                continue
            if abs(p["z0"] - a["z0"]) > 0.35:
                continue
            x, y = _local(a, p["c"])
            r = math.hypot(*p["size"][:2]) / 2
            gx, gy = abs(x) - a["size"][0] / 2, abs(y) - a["size"][1] / 2
            gap = max(gx, gy)
            if gap - min(p["size"][:2]) / 2 > 0.9 or gap < -r:
                continue
            side = ("+x" if x > 0 else "-x") if gx > gy else ("+y" if y > 0 else "-y")
            along = y if side in ("+x", "-x") else x
            if best is None or gap < best[0]:
                best = (gap, a, side, along)
        if best:
            at[best[1]["id"]].append((p, best[2], best[3], best[0]))
    out = []
    for a in anchors:
        ons = [p for p in things if p["on"] is a]
        ats = at.get(a["id"], [])
        if not ons and not ats:
            continue

        def on_row(p, a=a):
            x, y = _local(a, p["c"])
            return {"base": p["base"], "edid": p["edid"], "kind": p["kind"],
                    "size": [round(float(v), 2) for v in p["size"]],
                    "u": round(x / max(a["size"][0], 1e-6) + 0.5, 3), "v": round(y / max(a["size"][1], 1e-6) + 0.5, 3),
                    "up": round(p["z0"] - a["z0"], 2), "turn": _turn(a, p)}
        rows_at = []
        for p, side, along, gap in ats:
            faces = _faces(a, p)
            rows_at.append({"base": p["base"], "edid": p["edid"], "kind": p["kind"], "seat": p["seat"],
                            "size": [round(float(v), 2) for v in p["size"]], "side": side,
                            "along": round(along, 2), "off": round(gap, 2), "turn": _turn(a, p), "faces": faces,
                            "on": [on_row(q, p) for q in things if q["on"] is p]})
        out.append({"cell": f"{src.name}/{sp.name}", "kind": kind,
                    "anchor": {"base": a["base"], "edid": a["edid"], "kind": a["kind"],
                               "size": [round(float(v), 2) for v in a["size"]],
                               "backed": _backed(a, tree) if tree is not None else None},
                    "on": [on_row(p) for p in ons], "at": rows_at})
    # each floor thing's own backing, for the pieces file
    singles = []
    for p in floor:
        if max(p["size"][:2]) >= 0.3 and tree is not None:
            singles.append({"base": p["base"], "edid": p["edid"], "kind": p["kind"], "seat": p["seat"],
                            "size": [round(float(v), 2) for v in p["size"]], "backed": _backed(p, tree)})
    return [{"_arr": out, "_singles": singles}]


def _faces(a: dict, p: dict) -> str | None:
    """Which of the member's own sides looks at its anchor's middle."""
    x, y = _local(p, a["c"])
    if max(abs(x), abs(y)) < 1e-6:
        return None
    return ("+x" if x > 0 else "-x") if abs(x) > abs(y) else ("+y" if y > 0 else "-y")


def build(limit: int | None = None) -> dict:
    from tools.places.room_census import kind_of
    OUT.mkdir(parents=True, exist_ok=True)
    cache: dict = {}
    n = 0
    arr_n = 0
    back = defaultdict(lambda: {"n": 0, "sides": Counter(), "gaps": defaultdict(list), "none": 0})
    info: dict = {}
    faces = defaultdict(Counter)
    onit, atit = defaultdict(Counter), defaultdict(Counter)
    with (OUT / "assemblies.jsonl").open("w") as fh:
        for src in sorted(BUNDLES.glob("src.*")):
            if not (src / "bases.jsonl").exists() or not (src / "spaces").is_dir():
                continue
            bases = {}
            for line in (src / "bases.jsonl").read_text().splitlines():
                r = json.loads(line)
                bases[r["key"]] = r
            for sp in sorted((src / "spaces").iterdir()):
                if sp.name == "exterior" or not (sp / "refs.jsonl").exists():
                    continue
                if limit and n >= limit:
                    break
                n += 1
                try:
                    got = _cell(src, sp, bases, cache, kind_of(sp.name))
                except Exception as e:   # one unreadable cell is said and the rest still read
                    print(f"furniture_kit: {src.name}/{sp.name}: {type(e).__name__}: {e}", file=sys.stderr)
                    continue
                for g in got:
                    for a in g["_arr"]:
                        a["id"] = f"A{arr_n:05d}"
                        arr_n += 1
                        fh.write(json.dumps(a) + "\n")
                        for m in a["on"]:
                            onit[a["anchor"]["base"]][m["edid"]] += 1
                        for m in a["at"]:
                            atit[a["anchor"]["base"]][m["edid"]] += 1
                            if m["faces"]:
                                faces[m["base"]][m["faces"]] += 1
                    for s in g["_singles"]:
                        b = back[s["base"]]
                        info[s["base"]] = s
                        b["n"] += 1
                        if not s["backed"]:
                            b["none"] += 1
                        for side, gap in s["backed"].items():
                            b["sides"][side] += 1
                            b["gaps"][side].append(gap)
    pieces = {}
    for base, b in back.items():
        s = info[base]
        side, cnt = (b["sides"].most_common(1) or [(None, 0)])[0]
        # a back is said only where makers agree: five uses or more, three in five of them to one side
        backs = side if b["n"] >= 5 and cnt / b["n"] >= 0.6 else None
        gap = sorted(b["gaps"][side])[len(b["gaps"][side]) // 2] if backs else None
        seat_front = (faces[base].most_common(1) or [(None, 0)])[0]
        opposite = {"-y": "+y", "+y": "-y", "-x": "+x", "+x": "-x"}
        # a front is measured two ways only: the side away from the wall of a piece makers back to a wall, and
        # the side of a seat that faces what it is drawn up to; a crate or a barrel has none
        front = opposite[backs] if backs else (seat_front[0] if s["seat"] and seat_front[1] >= 2 else None)
        pieces[base] = {"edid": s["edid"], "kind": s["kind"], "seat": s["seat"], "size": s["size"], "seen": b["n"],
                        "back": backs, "back_share": round(cnt / b["n"], 2) if b["n"] else 0, "gap": gap,
                        "free_standing_share": round(b["none"] / b["n"], 2), "front": front,
                        "faces_its_anchor": dict(faces[base]), "on_it": onit[base].most_common(12),
                        "at_it": atit[base].most_common(8)}
    (OUT / "pieces.json").write_text(json.dumps(pieces, indent=0))
    return {"cells": n, "arrangements": arr_n, "pieces": len(pieces)}


def _load():
    if not (OUT / "pieces.json").exists():
        raise SystemExit("furniture_kit: not built on this machine yet: python -m tools.places furniture_kit build")
    pieces = json.loads((OUT / "pieces.json").read_text())
    arr = [json.loads(line) for line in (OUT / "assemblies.jsonl").read_text().splitlines()]
    return pieces, arr


def _match(words: list[str], base: str, edid: str) -> bool:
    return all(w.lower() in edid.lower() or w == base for w in words)


def fronts() -> dict[str, str]:
    """Each measured piece's front side; empty where the kit is not built on this machine."""
    if not (OUT / "pieces.json").exists():
        return {}
    return {b: p["front"] for b, p in json.loads((OUT / "pieces.json").read_text()).items()
            if p.get("front") and (p.get("seat") or (p.get("back") and p["seen"] >= 5 and p["back_share"] >= 0.6))}


def arrangement(aid: str) -> dict:
    return next(a for a in _load()[1] if a["id"] == aid)


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("build", "show", "like"):
        print(__doc__)
        return 2
    if argv[0] == "build":
        lim = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
        print(json.dumps(build(lim)))
        return 0
    pieces, arr = _load()
    rest = argv[1:]
    withs = []
    while "--with" in rest:
        i = rest.index("--with")
        withs.append(rest[i + 1])
        del rest[i:i + 2]
    kind = None
    if "--kind" in rest:
        i = rest.index("--kind")
        kind = rest[i + 1]
        del rest[i:i + 2]
    if argv[0] == "show":
        for base, p in pieces.items():
            if _match(rest, base, p["edid"]):
                print(f"{base} {p['edid']} ({p['kind']}{', a seat' if p['seat'] else ''}) "
                      f"{p['size'][0]}x{p['size'][1]}x{p['size'][2]} m, seen {p['seen']} times\n"
                      f"  back: {p['back'] or 'none (stands free)'}"
                      + (f" in {int(p['back_share'] * 100)}% of them, {p['gap']} m off the wall" if p["back"] else "")
                      + f"; front: {p['front'] or 'not measured'}\n"
                      f"  makers stand on it: {', '.join(f'{e} x{n}' for e, n in p['on_it']) or 'nothing'}\n"
                      f"  makers stand at it: {', '.join(f'{e} x{n}' for e, n in p['at_it']) or 'nothing'}")
        return 0
    hits = [a for a in arr if _match(rest, a["anchor"]["base"], a["anchor"]["edid"])
            and (kind is None or a["kind"] == kind)
            and all(any(w.lower() in m["edid"].lower() for m in a["on"] + a["at"]) for w in withs)]
    hits.sort(key=lambda a: -(len(a["on"]) + 2 * len(a["at"])))
    for a in hits[:12]:
        an = a["anchor"]
        print(f"{a['id']} {an['edid']} {an['size'][0]}x{an['size'][1]} m in {a['cell']} ({a['kind']}); "
              f"walls at {', '.join(an['backed'] or {}) or 'no side'}")
        for m in a["at"]:
            print(f"    at {m['side']} along {m['along']:+.2f} off {m['off']:.2f} turn {m['turn']:.0f}: {m['edid']}"
                  + (f" with {len(m['on'])} on it" if m["on"] else ""))
        if a["on"]:
            print("    on it: " + ", ".join(f"{m['edid']}@{m['u']:.2f},{m['v']:.2f}"
                                             + (f"^{m['up']}" if m["up"] < an["size"][2] - 0.15 else "")
                                             for m in a["on"][:14]))
    print(f"{len(hits)} arrangements")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
