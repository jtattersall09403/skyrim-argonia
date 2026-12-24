"""What a placed place costs the game to draw, counted from its files the way the game loads it: kit, dressing, plants and lamps together.

    python -m tools.kits.view_cost <place[,place]> [--root <checkout>] [--check]

The heaviest single view (from each door and from spots all over the place, twelve ways round, all whose bounding ball meets
the picture and that stands in the five by five squares of ground round the eye, walls in between or not) and all of the five
by five heaviest squares, which is what stands loaded at full detail at once. Neighbours that a player sees together are
counted together. Streets count as the models they are joined into (kit_blocks.json) and the fixed dressing as the build
joins it (tools/places/joined.py). People, grass and the far landscape are not in it, and the frame time it prints is a guide only. BUDGET is measured: the kit repository's docs/cost.md
says on what. `--check` ends with an error where a figure is over."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
# Jal-Veesa's heaviest view has 1,514 draws and stood at 26.9 ms on the play machine (24 December 2026, by day), its emptiest at 22.1.
BUDGET = {"draws": 1520, "triangles": 1_500_000, "textures": 330, "lamps": 35, "shadow lamps": 0}
BARE, PER_DRAW = 24.4, .00315        # ms a frame, fitted to seventeen stands in Helstrom, Jal-Veesa and Gideon: within 2.5 on average, 4.4 at worst
SKYRIM = "Skyrim's five walled cities: 2,099 to 2,890 draws, 0.54 to 0.92 M triangles, 280 to 364 textures, 20 to 34 lamps, no shadow lamp"
CELL, EYE, FAR = 4096.0, 120.0, 10240.0
PICTURE = 1.885         # the picture's own area one unit from the eye, 85 by 54 degrees


def in_view(e: np.ndarray, way: float, C: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Which balls meet a picture 85 by 54 degrees from e, `way` degrees round from north."""
    h, a, b = np.radians(way), np.radians(42.5), np.radians(27.2)
    f, r, u, d = np.array([np.sin(h), np.cos(h), 0]), np.array([np.cos(h), -np.sin(h), 0]), np.array([0, 0, 1.]), C - e
    ok = np.ones(len(C), bool)
    for n in (f * np.sin(a) + r * np.cos(a), f * np.sin(a) - r * np.cos(a), f * np.sin(b) + u * np.cos(b), f * np.sin(b) - u * np.cos(b)):
        ok &= d @ n > -R
    return ok


def shape_of(data: bytes) -> dict | None:
    """A model's cost: triangles, one material a shape, its box."""
    from tools.places.assets import nifglb
    drawn = [s for s in nifglb.dump(data)["shapes"] if not s["hidden"] and s["tris"]]
    if not drawn:
        return None
    P = np.vstack([s["P"] @ (m := np.asarray(s["m"], float).reshape(3, 4))[:, :3].T + m[:, 3] for s in drawn])
    mats = [(tuple((t or "").lower() for t in (s.get("tex") or [])), json.dumps(s.get("shader"), sort_keys=True, default=str), str(s.get("alpha"))) for s in drawn]
    return dict(tris=sum(s["tris"] for s in drawn), mats=mats, lo=P.min(0), hi=P.max(0), cards=sum(card_area(s) for s in drawn))


def card_area(s: dict) -> float:
    """The area of a shape whose material is see-through or cut out: the card shades every layer of it, one behind the other."""
    if not (s.get("alpha") or {}).get("flags", 0) & 513:
        return 0.
    P, i = s["P"] @ np.asarray(s["m"], float).reshape(3, 4)[:, :3].T, np.asarray(s["I"])
    return float(np.linalg.norm(np.cross(P[i[:, 1]] - P[i[:, 0]], P[i[:, 2]] - P[i[:, 0]]), axis=1).sum() / 2)


def layers(got, k: np.ndarray, e: np.ndarray) -> float:
    """How many times over leaves, cloth and other cut-out cards cover the whole picture from e, half of each turned away."""
    pick = [got[i] for i in np.flatnonzero(k) if got[i][6]]
    return sum(t[6] / 2 / max(float(np.linalg.norm(t[2] - e)), t[3], 60.) ** 2 for t in pick) / PICTURE


class Meshes:
    def __init__(self, bases: set[str], still: set[str] = frozenset()):
        from tools.places import joined
        self.j = joined.Models(bases, still)
        from tools.places.draft.io import catalogue_bases
        self.rows = catalogue_bases({b for b in bases if b not in self.j.table})
        self.name = lru_cache(None)(self._name)
        self.cost = lru_cache(None)(self._cost)

    def _name(self, base: str) -> str | None:
        return (self.j.table.get(base) or self.rows.get(base) or {}).get("model")

    def _cost(self, base: str) -> dict | None:
        from tools.places.joined import read
        m = self.name(base)
        try:
            data = read(m, base in self.j.table) if m else None
            return shape_of(data) if data else None
        except Exception:
            return None


def turned(row: dict, m: dict) -> tuple[np.ndarray, float]:
    from tools.kits.economy.blocks import turn
    s = row.get("scale") or 1
    return turn(*row["rot"]) @ ((m["lo"] + m["hi"]) / 2) * s + row["pos"], float(np.linalg.norm(m["hi"] - m["lo"]) / 2) * s


def things(places: list[str], root: Path = ROOT, join: bool = True):
    """(what is drawn, lamps, eyes, rows whose model is not known). A thing: (kind, name, middle, radius, triangles, materials, area of its cut-out cards)"""
    from tools.places import joined
    from tools.places.kit_blocks import DERIVED
    out, lamps, eyes, lost = [], [], [], Counter()
    for p in places:
        d = root / "newworld" / "places" / p
        rows = [r for r in map(json.loads, (d / "spaces/exterior/refs.jsonl").read_text().splitlines()) if not r.get("removed") and not r.get("disabled")]
        done = set()
        if (d / "kit_blocks.json").exists():
            for b in json.loads((d / "kit_blocks.json").read_text())["blocks"]:
                f = DERIVED / f"argonia-{b['model'].split('/')[1].lower()}" / "meshes" / b["model"]
                if f.is_file():
                    m = shape_of(f.read_bytes())
                    done |= set(b["members"])
                    out.append(("street blocks", "street blocks", np.array(b["pos"]) + (m["lo"] + m["hi"]) / 2, float(np.linalg.norm(m["hi"] - m["lo"]) / 2), m["tris"], m["mats"], m["cards"]))
        lamps += [r for r in rows if r.get("kind") == "light"]
        eyes += [r["pos"] for r in rows if r.get("kind") == "door"]
        rows = [r | {"space": "exterior"} for r in rows if r.get("kind") not in ("light", "marker") and r["id"] not in done]
        M = Meshes({r["base"] for r in rows}, {r["base"] for r in rows if r.get("still")})
        if join and any(r.get("kit") for r in rows):
            for sq in joined.squares(rows, M.j).values():
                got = [(r, M.cost(r["base"])) for r in sq]
                at = np.array([(*turned(r, m)[0], turned(r, m)[1]) for r, m in got])
                lo, hi = (at[:, :3] - at[:, 3:]).min(0), (at[:, :3] + at[:, 3:]).max(0)
                out.append(("joined dressing", "joined dressing", (lo + hi) / 2, float(np.linalg.norm(hi - lo) / 2), sum(m["tris"] for _, m in got), sorted({x for _, m in got for x in m["mats"]}), sum(m["cards"] * (r.get("scale") or 1) ** 2 for r, m in got)))
                done |= {r["id"] for r in sq}
        for r in rows:
            if r["id"] in done:
                continue
            m = M.cost(r["base"])
            if m:
                out.append(("kit pieces" if r.get("kit") else "loose dressing", Path((M.name(r["base"]) or "").replace("\\", "/")).stem, *turned(r, m), m["tris"], m["mats"], m["cards"] * (r.get("scale") or 1) ** 2))
            else:
                lost[M.name(r["base"]) or r["base"]] += 1
    return out, lamps, eyes, lost


def lit_from(e, way: float, L: np.ndarray) -> np.ndarray:
    """Which lamps' light can meet the picture."""
    return in_view(e, way, L, np.full(len(L), 512.)) & (np.linalg.norm(L[:, :2] - e[:2], axis=1) < FAR) if len(L) else np.zeros(0, bool)


def frame(view: dict) -> float:
    return BARE + PER_DRAW * view["draws"]


def shadows(lamps: list[dict]) -> np.ndarray:
    from tools.places.interiors import light_table
    table = light_table()
    return np.array(["Shadow" in ((table.get(r["base"]) or {}).get("flags") or "") for r in lamps], bool)


def count(got, k: np.ndarray, lit: int, shade: int) -> dict:
    pick = [got[i] for i in np.flatnonzero(k)]
    mats = {x for t in pick for x in t[5]}
    return {"draws": sum(len(t[5]) for t in pick), "triangles": sum(t[4] for t in pick), "materials": len(mats),
            "textures": len({t for m in mats for t in m[0] if t}), "lamps": lit, "shadow lamps": shade}


def measure(got, lamps, eyes) -> dict:
    C, R = np.array([t[2] for t in got]), np.array([t[3] for t in got])
    D, T = np.array([len(t[5]) for t in got]), np.array([t[4] for t in got])
    L, dark = np.array([r["pos"] for r in lamps], float).reshape(-1, 3), shadows(lamps)
    best = None
    for e in [*eyes, *C[:: max(1, len(C) // 80)]]:
        e = np.array(e, float) + [0, 0, EYE]
        near = np.linalg.norm(C[:, :2] - e[:2], axis=1) < FAR
        for h in range(0, 360, 30):
            k = in_view(e, h, C, R) & near
            w = D[k].sum() / BUDGET["draws"] + T[k].sum() / BUDGET["triangles"]
            if best is None or w > best[0]:
                best = (w, e, h, k)
    _, e, h, k = best
    lit = lit_from(e, h, L)
    by, kinds = Counter(), Counter()
    for i in np.flatnonzero(k):
        by[got[i][1]] += len(got[i][5])
        kinds[got[i][0]] += len(got[i][5])
    q, ql = np.floor(C[:, :2] / CELL), np.floor(L[:, :2] / CELL)
    c = max({tuple(x) for x in q}, key=lambda c: T[(np.abs(q - c) <= 2).all(1)].sum())
    here, hl = (np.abs(q - c) <= 2).all(1), (np.abs(ql - c) <= 2).all(1)
    return dict(view=count(got, k, int(lit.sum()), int((lit & dark).sum())), layers=layers(got, k, e), stand=[*(int(v) for v in e - [0, 0, EYE]), h],
                squares=count(got, here, int(hl.sum()), int((hl & dark).sum())), kinds=kinds, most=by.most_common(12),
                shadow=[r["id"] for r, s in zip(lamps, dark) if s])


def over(view: dict) -> list[str]:
    return [f"{view[k]:,} {k}, budget {n:,}" for k, n in BUDGET.items() if view[k] > n]


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--root", type=Path, default=ROOT)
    a.add_argument("--check", action="store_true")
    a = a.parse_args(argv)
    got, lamps, eyes, lost = things(a.places.split(","), a.root)
    m = measure(got, lamps, eyes)
    said = lambda n: ", ".join(f"{v:,} {k}" for k, v in n.items())
    print(f"{a.places}: heaviest view {said(m['view'])}\n  stand {m['stand']}\n  heaviest squares {said(m['squares'])}")
    print(f"  leaves and other cut-out cards cover the picture {m['layers']:.1f} times over")
    print(f"  about {frame(m['view']):.0f} ms a frame by day; the bar is 24 to 26 over a walk and under 33 in any one view")
    print("  draws by kind: " + ", ".join(f"{k} {v:,}" for k, v in m["kinds"].most_common()))
    print("  most draws: " + ", ".join(f"{k} {v}" for k, v in m["most"]))
    if m["shadow"]:
        print("  lamps that cast shadows: " + ", ".join(m["shadow"]))
    if lost:
        print(f"  not counted, no model read: {sum(lost.values())} ({', '.join(map(str, list(lost)[:5]))})")
    bad = over(m["view"])
    print("  " + ("OVER: " + "; ".join(bad) if bad else "inside the budget") + f"\n  {SKYRIM}")
    return int(bool(bad) and a.check)


if __name__ == "__main__":
    sys.exit(main())
