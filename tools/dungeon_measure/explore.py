"""The order in which a player meets a dungeon's rooms, read from its records.

From the way in, the walking mesh is followed outward. A closed gate, a raised bridge, a barred or key-locked door stops the
way until what opens it has been reached: the lever, button, plate or key is found by following activate parents and links
back from it. A ledge the mesh marks as a drop is crossed downward only. Where the mesh is in pieces (a pit, a pool, a ladder,
a way made by a script), the nearest unreached piece is taken next and the step is marked as a gap in the mesh. A room's place
in the order is the distance walked when its floor is first reached. What this cannot see is said in `notes`."""
from __future__ import annotations

import heapq
import math
from collections import defaultdict

import numpy as np

from tools.dungeon_measure import rooms
from tools.dungeon_measure.kinds import kind
from tools.dungeon_measure.sites import remap

SHUT_LATE = 1e6
OPENERS = ("control", "trigger", "puzzle", "ambush")


def turned(r: dict, x: float, y: float) -> tuple[float, float]:
    """A point of a ref's own plan in the cell: the game turns clockwise about z, seen from above."""
    a, k = r["rot"][2], r.get("scale", 1.0)
    c, s = math.cos(a), math.sin(a)
    return r["pos"][0] + k * (x * c + y * s), r["pos"][1] + k * (-x * s + y * c)


def reversed_open(ix: dict, r: dict, b: dict) -> bool:
    """default2StateActivator's isOpen: on a bridge the opening animation is the raise, so open is the way closed."""
    for v in (r.get("vmad", {}), b["vmad"]):
        for p in v.values():
            if "isopen" in p:
                return bool(p["isopen"])
    return False


class Site:
    def __init__(self, ix: dict, cells: list[int]):
        self.ix, self.B = ix, ix["bases"]
        self.cells = [c for c in cells if c in ix["refs"]]
        self.refs = {g: r for c in self.cells for g, r in ix["refs"][c].items()}
        self.where = {g: c for c in self.cells for g in ix["refs"][c]}
        self.mesh, self.cut, self.base = {}, {}, {}
        n = 0
        for c in self.cells:
            m = rooms.mesh(ix["navs"].get(c, {}))
            if m:
                self.mesh[c], self.cut[c], self.base[c] = m, rooms.cut(m), n
                n += len(m["T"])
        self.n = n
        self.C = np.vstack([self.mesh[c]["C"] for c in self.mesh]) if n else np.zeros((0, 3))
        self.cell_of = np.concatenate([np.full(len(self.mesh[c]["T"]), i) for i, c in enumerate(self.mesh)]) if n else np.zeros(0)
        self.order_cells = list(self.mesh)
        self.into = defaultdict(list)          # ref -> refs that activate it
        for g, r in self.refs.items():
            for a, _ in r.get("act", ()):
                self.into[g].append(a)
            if kind(self.B.get(r["base"]))[0] in ("control", "trigger", "relay", "puzzle", "trap") or "defaultactivate" in " ".join(r.get("vmad", {})):
                for _, t in r.get("links", ()):
                    self.into[t].append(g)
            for v in r.get("vmad", {}).values():
                for p in v.values():
                    for x in (p if isinstance(p, list) else [p]):
                        if isinstance(x, tuple) and x[0] == "f" and x[1] in self.refs:
                            self.into[x[1]].append(g)
        self.trees = {}

    def carries(self, base: int) -> set[int]:
        """The forms a person or container is given in its record, one level deep."""
        b = self.B.get(base)
        if not b or b["sig"] not in ("NPC_", "CONT"):
            return set()
        return {remap(b, int.from_bytes(d[:4], "little")) for s, d in b["subs"] if s == "CNTO"}

    def edid(self, g: int) -> str:
        return (self.B.get(g) or {}).get("edid") or f"{g:08X}"

    def tri(self, pos, cell: int, up: float = 200.0) -> int | None:
        """The floor triangle nearest a point, a floor just under it before one beside it."""
        from scipy.spatial import cKDTree
        if cell not in self.mesh:
            return None
        if cell not in self.trees:
            m = self.mesh[cell]
            pts, own = [m["C"]], [np.arange(len(m["C"]))]
            for k in range(3):
                pts.append((m["C"] + m["V"][m["T"][:, k]]) / 2)
                own.append(np.arange(len(m["C"])))
            self.trees[cell] = cKDTree(np.vstack(pts)), np.concatenate(own)
        tree, own = self.trees[cell]
        best = None
        for dz in (0.0, 120.0, 300.0):
            d, i = tree.query((pos[0], pos[1], pos[2] - dz), k=1)
            s = d + dz * 0.3
            if best is None or s < best[0]:
                best = (s, own[i])
        return int(best[1]) + self.base[cell]

    def part(self, t: int) -> tuple[int, int]:
        c = self.order_cells[int(self.cell_of[t])]
        return c, int(self.cut[c]["part"][t - self.base[c]])

    # ---- what stops the way
    def barriers(self) -> dict:
        out = {}
        for g, r in self.refs.items():
            b = self.B.get(r["base"])
            if not b or r.get("off") or "door" in r:
                continue
            grp, name = kind(b)
            if grp == "barrier" and name in ("portcullis", "secret wall", "retractable bridge", "water gate", "rotating wall", "folding stairs", "falmer fence gate", "web across the way"):
                if name in ("falmer fence gate", "web across the way"):
                    continue
                o = reversed_open(self.ix, r, b)
                shut = o if name == "retractable bridge" else not o
                if name == "secret wall" and b["sig"] == "DOOR" and not self.into[g] and r.get("lock", (0, 0))[0] < 255:
                    continue
                out[g] = {"name": name, "shut": shut, "key": 0}
            elif grp == "puzzle" and "PuzzleDoorBase" in (b["edid"] or ""):
                out[g] = {"name": "claw door", "shut": True, "key": 0}
            elif b["sig"] == "DOOR" and "lock" in r and (r["lock"][0] >= 255 or r["lock"][1]):
                out[g] = {"name": "locked door", "shut": r["lock"][0] >= 255, "key": r["lock"][1], "level": r["lock"][0]}
        bars = [(g, r) for g, r in self.refs.items() if kind(self.B.get(r["base"]))[1] == "door bar"]
        for g, r in bars:
            near = [(math.dist(r["pos"], q["pos"]), h) for h, q in self.refs.items() if (self.B.get(q["base"]) or {}).get("sig") == "DOOR" and self.where[h] == self.where[g]]
            if near and min(near)[0] < 300:
                out[min(near)[1]] = {"name": "barred door", "shut": True, "key": 0, "bar": g}
        return out

    def openers(self, g: int, deep: int = 6) -> list[int]:
        """The refs a player can work that end by activating `g`, at most `deep` links back."""
        seen, todo, out = {g}, [(g, 0)], []
        while todo:
            x, d = todo.pop()
            for a in self.into.get(x, ()):
                if a in seen or d > deep:
                    continue
                seen.add(a)
                r = self.refs.get(a)
                grp = kind(self.B.get(r["base"]))[0] if r else ""
                if grp in OPENERS or r and (r["sig"] == "ACHR" or r.get("prim") or (self.B.get(r["base"]) or {}).get("sig") in ("CONT", "FURN", "BOOK", "MISC", "WEAP")):
                    out.append(a)
                    if grp != "puzzle":
                        continue
                todo.append((a, d + 1))
        rank = {"control": 0, "trigger": 1, "puzzle": 2}
        out.sort(key=lambda a: rank.get(kind(self.B.get(self.refs[a]["base"]))[0], 3))
        return out

    def crossed(self, bars: dict) -> dict:
        """{(a, b): [barrier]} of the mesh edges each barrier stands across, and the triangles a raised bridge carries."""
        out = defaultdict(list)
        for g, w in bars.items():
            r, b = self.refs[g], self.B[self.refs[g]["base"]]
            c = self.where[g]
            if c not in self.mesh:
                continue
            m, o = self.mesh[c], self.base[c]
            x0, y0, z0, x1, y1, z1 = b.get("obnd", (-64, -8, 0, 64, 8, 128))
            if w["name"] in ("retractable bridge", "folding stairs"):
                box = [turned(r, x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                lo, hi = np.min(box, axis=0) - 20, np.max(box, axis=0) + 20
                inside = np.where((m["C"][:, 0] > lo[0]) & (m["C"][:, 0] < hi[0]) & (m["C"][:, 1] > lo[1]) & (m["C"][:, 1] < hi[1])
                                  & (abs(m["C"][:, 2] - r["pos"][2]) < 200))[0]
                for t in inside:
                    for e in m["E"][t]:
                        if e >= 0:
                            out[(min(t, e) + o, max(t, e) + o)].append(g)
                continue
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if x1 - x0 >= y1 - y0:
                p, q = turned(r, x0 - 24, cy), turned(r, x1 + 24, cy)
            else:
                p, q = turned(r, cx, y0 - 24), turned(r, cx, y1 + 24)
            p, q = np.array(p), np.array(q)
            z = r["pos"][2] + (z0 + z1) / 2 * r.get("scale", 1)
            d = q - p
            near = np.where((np.hypot(*(m["C"][:, :2] - (p + q) / 2).T) < np.hypot(*d) / 2 + 400) & (abs(m["C"][:, 2] - z) < (z1 - z0) / 2 + 160))[0]
            for t in near:
                for e in m["E"][t]:
                    if e < 0:
                        continue
                    a, bb = m["C"][t][:2], m["C"][e][:2]
                    f = bb - a
                    det = d[0] * f[1] - d[1] * f[0]
                    if abs(det) < 1e-6:
                        continue
                    u = ((a[0] - p[0]) * f[1] - (a[1] - p[1]) * f[0]) / det
                    v = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / det
                    if 0 <= u <= 1 and 0 <= v <= 1:
                        out[(min(t, e) + o, max(t, e) + o)].append(g)
        return out

    def ways_in(self) -> list[tuple[int, int]]:
        """(door ref, triangle) of every load door that leads out of the site."""
        out = []
        for g, r in self.refs.items():
            if "door" in r and r["door"][0] not in self.refs:
                t = self.door_tri(g)
                if t is not None:
                    out.append((g, t))
        return out

    def door_tri(self, g: int) -> int | None:
        c = self.where[g]
        if c not in self.mesh:
            return None
        for t, d in self.mesh[c]["doors"]:
            if d == g:
                return t + self.base[c]
        return self.tri(self.refs[g]["pos"], c)

    def hop(self, T: np.ndarray, left: np.ndarray) -> tuple | None:
        """The shortest step off the reached mesh onto the unreached: (length, from, to). A fall is a step however deep."""
        from scipy.spatial import cKDTree
        best = None
        for i in range(len(self.order_cells)):
            here = np.where((self.cell_of == i) & np.isfinite(T))[0]
            gone = left[self.cell_of[left] == i]
            if not len(here) or not len(gone):
                continue
            for zw in (0.5, 0.02):
                w = (1, 1, zw)
                d, j = cKDTree(self.C[here] * w).query(self.C[gone] * w)
                if zw < 0.1:
                    d = np.where(self.C[gone][:, 2] < self.C[here[j]][:, 2] - 100, d + 300, 1e9)
                k = int(np.argmin(d))
                if d[k] < 1500 and (best is None or d[k] < best[0]):
                    best = (float(d[k]), int(here[j[k]]), int(gone[k]))
        return best

    def walk(self, start: int | None = None) -> dict:
        """The exploration: the distance walked when each triangle is first reached, when each barrier opened and by what."""
        bars = self.barriers()
        cross = self.crossed(bars)
        adj: list[list[tuple[int, float, tuple | None]]] = [[] for _ in range(self.n)]
        for c, m in self.mesh.items():
            o = self.base[c]
            for t in range(len(m["T"])):
                for e in m["E"][t]:
                    if e >= 0:
                        k = (min(t, e) + o, max(t, e) + o)
                        adj[t + o].append((int(e) + o, float(np.linalg.norm(m["C"][t] - m["C"][e])), k if k in cross else None))
            for a, b in m["drops"]:
                adj[a + o].append((b + o, float(np.linalg.norm(m["C"][a] - m["C"][b])), ("drop", a + o, b + o)))
        for g, r in self.refs.items():
            if "door" in r and r["door"][0] in self.refs:
                a, b = self.door_tri(g), self.door_tri(r["door"][0])
                if a is not None and b is not None:
                    lock = bars.get(g) or bars.get(r["door"][0])
                    adj[a].append((b, 100.0, ("load", g) if not lock else ("load", g, g if g in bars else r["door"][0])))
        ways = self.ways_in()
        if start is None:
            if not ways:
                return {}
            start = ways[0][0]
        s = self.door_tri(start)
        opened = {g: 0.0 for g, w in bars.items() if not w["shut"]}
        how = {g: "open at first" for g in opened}
        by = {g: self.openers(g) for g, w in bars.items() if w["shut"]}
        for g, w in bars.items():
            if w["shut"] and w["key"]:
                by[g] = [h for h, r in self.refs.items() if r["base"] == w["key"] or w["key"] in self.carries(r["base"])] + by[g]
        spot = defaultdict(list)
        for g, os in by.items():
            for o in os:
                t = self.tri(self.refs[o]["pos"], self.where[o])
                if t is not None:
                    spot[t].append((g, o))
        T = np.full(self.n, np.inf)
        came: dict[int, tuple] = {}
        heap = [(0.0, s, None)]
        waiting: dict[int, list] = defaultdict(list)
        gaps, forced, drops = [], [], []
        best_t = 0.0

        def shut(k) -> int | None:
            if k is None or k[0] in ("drop",):
                return None
            if k[0] == "load":
                return k[2] if len(k) > 2 and k[2] not in opened else None
            return next((g for g in cross[k] if g not in opened), None)

        def open_(g: int, t: float, what: str) -> None:
            opened[g], how[g] = t, what
            for a, b, w, k in waiting.pop(g, ()):
                h = shut(k)
                if h is None:
                    heapq.heappush(heap, (max(t, T[a]) + w, b, (a, k)))
                else:
                    waiting[h].append((a, b, w, k))
        while True:
            while heap:
                t, a, frm = heapq.heappop(heap)
                if t >= T[a]:
                    continue
                T[a] = best_t = t
                if frm:
                    came[a] = frm
                    if frm[1] and frm[1][0] == "drop":
                        drops.append((frm[0], a, t))
                for g, o in spot.get(a, ()):
                    if g not in opened:
                        open_(g, t, kind(self.B.get(self.refs[o]["base"]))[1] or ("key" if bars[g]["key"] == self.refs[o]["base"] else self.edid(self.refs[o]["base"])))
                        by[g] = [o] + [x for x in by[g] if x != o]
                for b, w, k in adj[a]:
                    if T[b] <= t:
                        continue
                    h = shut(k)
                    if h is None:
                        heapq.heappush(heap, (t + w, b, (a, k)))
                    else:
                        waiting[h].append((a, b, w, k))
            left = np.where(~np.isfinite(T))[0]
            stuck = [g for g in waiting if g not in opened and any(not np.isfinite(T[b]) for _, b, _, _ in waiting[g])]
            hop = self.hop(T, left)
            # when the way stops: a small break in the mesh, then a gate whose opener the records do not show, then a wide break,
            # then a lost key or a bar, and last what is opened from its far side
            def rank(g):
                return 4 if by.get(g) else 3 if bars[g]["key"] or bars[g]["name"] == "barred door" else 1
            pick = min(stuck, key=lambda g: (rank(g), min(T[a] for a, *_ in waiting[g]))) if stuck else None
            if pick is not None and (hop is None or rank(pick) < (0 if hop[0] < 400 else 2)):
                g = pick
                forced.append(g)
                open_(g, best_t, "bar on the near side" if bars[g]["name"] == "barred door" else "what opens it lies beyond it" if by.get(g) else
                      "key not placed in the dungeon" if bars[g]["key"] else "not readable")
                continue
            if hop is None:
                break
            gaps.append((hop[1], hop[2], best_t))
            heapq.heappush(heap, (best_t + hop[0], hop[2], (hop[1], ("gap",))))
        return {"T": T, "bars": bars, "how": how, "opened": opened, "by": by, "gaps": gaps, "forced": forced, "drops": drops, "start": start,
                "ways": ways, "came": came, "cross": cross, "adj": adj}

    def way_out(self, w: dict, at: int) -> tuple[float, int] | None:
        """The shortest way from triangle `at` to an outside door once everything is open: (length, the door). Falls go down only."""
        adj = {a: [b for b in w["adj"][a]] for a in range(self.n)}
        for a, b, _ in w["gaps"]:
            dz, d = self.C[b][2] - self.C[a][2], float(np.linalg.norm(self.C[a] - self.C[b]))
            adj[a].append((b, d, None))
            if abs(dz) < 140:
                adj[b].append((a, d, None))
        D, heap = {at: 0.0}, [(0.0, at)]
        ends = {t: g for g, t in w["ways"]}
        while heap:
            d, a = heapq.heappop(heap)
            if d > D[a]:
                continue
            if a in ends:
                return d, ends[a]
            for b, x, _ in adj[a]:
                if d + x < D.get(b, 1e18):
                    D[b] = d + x
                    heapq.heappush(heap, (d + x, b))
        return None
