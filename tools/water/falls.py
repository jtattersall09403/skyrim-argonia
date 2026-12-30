"""The game's waterfalls as they stand: every falling piece grouped with what touches it, and one group taken apart.

    python -m tools.water.falls                 every group, tallest first
    python -m tools.water.falls take <n> [...]  a group's pieces, sounds, lights and rocks, each from the top piece's own frame"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict

import numpy as np

from tools.places.xform import rotation
from tools.water.models import DOC
from tools.water.tables import World

FALL = re.compile(r"waterfall(body|thin|cliff)|wrterwind01waterfall|mrkkeepwaterfall")
PART = re.compile(r"water|splash|rapids|fall|drip|mist|creek|stream|jet|river", re.I)


def turn(rx: float, ry: float, rz: float) -> np.ndarray:
    return np.array(rotation([rx, ry, rz]))


def models() -> dict[str, dict]:
    return {r["model"]: r for r in map(json.loads, (DOC / "water-models.jsonl").read_text().splitlines())}


def box(p: np.ndarray, m: dict) -> tuple[np.ndarray, np.ndarray]:
    R = turn(*p[3:6]) * p[6]
    lo, hi = m.get("min") or [0] * 3, m.get("max") or [0] * 3
    c = np.array([[a, b, d] for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for d in (lo[2], hi[2])]) @ R.T + p[:3]
    return c.min(0), c.max(0)


class Falls:
    def __init__(self, W: World | None = None):
        self.W = W = W or World()
        self.M = models()
        self.model = {b["id"]: (b["model"] or "").removeprefix("meshes\\") for b in W.bases.values()}
        rows = []
        for b, m in self.model.items():
            if PART.search(m.rsplit("\\", 1)[-1]) and (m in self.M or PART.search(m)) and not re.search(r"lod|fallforest|trapfall|fallen|chandelier|salmon|wheel|barrel|trough|cave|imp|nor", m.split("\\")[-1]):
                rows += [(int(i), b, m) for i in W.of(b)]
        self.rows = rows
        by = defaultdict(list)
        for k, (i, b, m) in enumerate(rows):
            by[int(W.cell[i]) if W.indoors(i) else W.space(i)].append(k)
        up = list(range(len(rows)))

        def top(a):
            while up[a] != a:
                up[a] = up[up[a]]
                a = up[a]
            return a
        self.boxes = [box(W.pos[i], self.M.get(m, {})) for i, b, m in rows]
        for ks in by.values():
            fall = [k for k in ks if FALL.search(rows[k][2])]
            for a in fall:
                la, ha = self.boxes[a]
                for k in ks:
                    if k != a:
                        l, h = self.boxes[k]
                        if (l - 60 < ha).all() and (h + 60 > la).all():
                            up[top(k)] = top(a)
        g = defaultdict(list)
        for k in range(len(rows)):
            g[top(k)].append(k)
        self.groups = [v for v in g.values() if any(FALL.search(rows[k][2]) for k in v)]
        self.groups.sort(key=lambda v: -self.drop(v))

    def falls(self, v):
        return [k for k in v if FALL.search(self.rows[k][2])]

    def drop(self, v) -> float:
        f = self.falls(v)
        return float(max(self.boxes[k][1][2] for k in f) - min(self.boxes[k][0][2] for k in f))

    def line(self, n: int) -> dict:
        v = self.groups[n]
        i = self.rows[self.falls(v)[0]][0]
        c = self.W.cells.get(self.W.key(self.W.cell[i]), {})
        c2 = Counter(self.rows[k][2].rsplit("\\", 1)[-1][:-4] for k in v)
        at = np.mean([self.W.pos[self.rows[k][0]][:3] for k in self.falls(v)], 0)
        near = c.get("edid")
        return {"n": n, "space": self.W.space(i), "cell": near, "at": [round(float(x)) for x in at], "drop": round(self.drop(v)), "falls": len(self.falls(v)), "pieces": dict(c2)}

    def frame(self, n: int):
        v = self.groups[n]
        t = max(self.falls(v), key=lambda k: self.boxes[k][1][2])
        return self.rows[t][0]


    # ---- the water under a thing
    def _levels(self):
        W, g = self.W, {}
        for c in W.cells.values():
            if c["xy"] and c["world"]:
                g[(c["world"], *c["xy"])] = c
        base = {w["edid"]: (w["land_water_height"] or [0, 0])[1] for w in W.worlds.values()}
        planes = defaultdict(list)
        for b in W.bases.values():
            if b.get("water"):
                m = self.M.get(self.model[b["id"]], {})
                for i in W.of(b["id"]):
                    lo, hi = box(W.pos[i], m)
                    planes[W.space(i)].append((lo, hi, b["edid"]))
        self._g = g, base, planes

    def level(self, i: int, at, near: float) -> tuple[float, str] | None:
        """The height of the water nearest `near` at this spot: the cell's own, or a placed plane's."""
        if not hasattr(self, "_g"):
            self._levels()
        g, base, planes = self._g
        W, sp, out = self.W, self.W.space(i), []
        if W.indoors(i):
            c = W.cells[W.key(W.cell[i])]
            if c["flags"] & 2 and c["h"] is not None and abs(c["h"]) < 1e8:
                out.append((c["h"], "the room's own"))
        else:
            c = g.get((sp, math.floor(at[0] / 4096), math.floor(at[1] / 4096)))
            if c and c["flags"] & 2 or not c:
                h = c["h"] if c and c["h"] is not None and abs(c["h"]) < 1e8 else base.get(sp)
                if h is not None:
                    out.append((h, "the cell's own"))
        out += [(float(hi[2]), "a plane: " + e) for lo, hi, e in planes[sp] if (lo[:2] - 30 <= at[:2]).all() and (at[:2] <= hi[:2] + 30).all()]
        return min(out, key=lambda t: abs(t[0] - near)) if out else None

    # ---- one group taken apart
    def take(self, n: int, reach: float = 1500) -> dict:
        W, v = self.W, self.groups[n]
        t = self.frame(n)
        p0, R0 = W.pos[t], turn(*W.pos[t][3:6])
        F0 = [k for k in v if self.rows[k][0] == t][0]
        lo, hi = self.boxes[F0]
        # the falls that carry on this one (each touching the last), then what lies within reach of them
        run, grew = {F0}, True
        while grew:
            grew = False
            for k in self.falls(v):
                if k not in run and any((self.boxes[k][0] - 60 < self.boxes[r][1]).all() and (self.boxes[k][1] + 60 > self.boxes[r][0]).all() for r in run):
                    run.add(k)
                    grew = len(run) < 14
        lo = np.min([self.boxes[k][0] for k in run], 0)
        hi = np.max([self.boxes[k][1] for k in run], 0)

        def row(i, name):
            q = W.pos[i]
            return {"piece": name, "at": ((q[:3] - p0[:3]) @ R0).round().astype(int).tolist(), "turn": round(math.degrees(q[5] - p0[5]) % 360),
                    "tilt": [round(math.degrees(a)) for a in q[3:5]], "scale": round(float(q[6]), 2)}
        out = {**self.line(n), "top_piece_at": p0[:3].round().astype(int).tolist(), "faces": round(math.degrees(p0[5])) % 360, "run": len(run), "pieces": []}
        done = set()
        for k in v:
            l, h = self.boxes[k]
            i, b, m = self.rows[k]
            if (l - 200 < hi).all() and (h + 200 > lo).all():
                r = row(i, W.bases[b]["edid"] or m)
                f = np.array([(self.boxes[k][0][0] + self.boxes[k][1][0]) / 2, (self.boxes[k][0][1] + self.boxes[k][1][1]) / 2])
                w = self.level(i, f, float(l[2]))
                if w and abs(w[0] - l[2]) < 3000 and "ater" not in m.split("\\")[-1][:5]:
                    r["foot_over_water"], r["water"] = round(float(l[2]) - w[0]), w[1]
                r["fall"] = k in run
                out["pieces"].append(r)
                done.add(i)
        out["pieces"].sort(key=lambda r: (not r["fall"], -r["at"][2]))
        x = np.where((np.abs(W.pos[:, :3] - np.clip(W.pos[:, :3], lo, hi)) < reach).all(1))[0]
        x = [int(i) for i in x if W.space(i) == out["space"] and int(i) not in done]
        near, snd, lig = Counter(), [], []
        for i in x:
            b = W.bases.get(W.key(W.base[i]))
            if not b:
                continue
            if b["sig"] == "SOUN":
                snd.append(row(i, b["edid"]))
            elif b["sig"] == "LIGH":
                lig.append({**row(i, b["edid"]), **{k: b.get("light", {}).get(k) for k in ("radius", "rgb")}})
            elif b["sig"] in ("STAT", "MSTT") and b["model"] and (np.abs(W.pos[i, :3] - np.clip(W.pos[i, :3], lo, hi)) < 500).all():
                near[b["model"].rsplit("\\", 1)[-1][:-4]] += 1
        return {**out, "sounds": snd, "lights": lig, "stands_round": dict(near.most_common(14))}

    # ---- all of them: how high a piece's foot is against the water, how far stacked falls overlap
    def rules(self) -> dict:
        W = self.W
        gap, lap, scale, tilt = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
        for i, b, m in self.rows:
            k = m.rsplit("\\", 1)[-1][:-4]
            q = W.pos[i]
            scale[k].append(float(q[6]))
            tilt[k].append(max(abs((math.degrees(a) + 180) % 360 - 180) for a in q[3:5]))
            lo, hi = box(q, self.M.get(m, {}))
            z = float(lo[2]) if FALL.search(m) else float(q[2])
            w = self.level(i, (lo[:2] + hi[:2]) / 2, z)
            if w and abs(w[0] - z) < 1200:
                gap[k].append(z - w[0])
        for v in self.groups:
            f = self.falls(v)
            for a in f:
                below = [b for b in f if b != a and self.boxes[b][1][2] < self.boxes[a][1][2] - 100 and (self.boxes[b][0][:2] < self.boxes[a][1][:2]).all()
                         and (self.boxes[b][1][:2] > self.boxes[a][0][:2]).all() and self.boxes[b][1][2] > self.boxes[a][0][2] - 60]
                if below:
                    b = max(below, key=lambda b: self.boxes[b][1][2])
                    k = self.rows[a][2].rsplit("\\", 1)[-1][:-4]
                    zb, za = W.pos[self.rows[b][0]][2], self.boxes[a][0][2]
                    lap[k].append(float(zb - za))

        def q(x):
            return {"n": len(x), **{f"p{p}": round(float(np.percentile(x, p)), 2) for p in (10, 25, 50, 75, 90)}}
        return {"height_over_water": {k: q(v) for k, v in gap.items() if len(v) > 4}, "next_piece_over_this_foot": {k: q(v) for k, v in lap.items() if len(v) > 3},
                "scale": {k: q(v) | {"max": round(max(v), 2), "min": round(min(v), 2)} for k, v in scale.items() if len(v) > 4},
                "tilt": {k: q(v) for k, v in tilt.items() if len(v) > 4}}


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("take", nargs="*", help="rules, or take and the groups' numbers")
    q = a.parse_args()
    F = Falls()
    if not q.take:
        for n in range(len(F.groups)):
            print(json.dumps(F.line(n)))
    elif q.take == ["rules"]:
        for k, v in F.rules().items():
            for m, r in sorted(v.items(), key=lambda t: -t[1]["n"]):
                print(json.dumps({"what": k, "piece": m, **r}))
    else:
        for n in q.take[q.take[0] == "take":]:
            print(json.dumps(F.take(int(n))))


if __name__ == "__main__":
    main()
