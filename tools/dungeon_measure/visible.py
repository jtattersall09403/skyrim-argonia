"""How easy a trigger is to see where it stands: the size of its mesh, its colour beside the colour of the pieces round it, the
light that falls there, how wide the way is, and how far off the danger is. Meshes and textures are the game's own archives',
never a mod's.

Colour: points are laid over every surface about every 16 units; each takes its texture's colour there, times the mesh's painted
vertex colour. A trigger's colour is the mean of its own points, its surroundings' the mean of the static pieces' points within
1.4 m of it. Light: the cell's ambient colour, plus each lit lamp in whose reach the spot lies, its colour and strength fading
evenly to nothing at its radius; walls between are not looked at, so it is an upper figure."""
from __future__ import annotations

import io
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.dungeon_measure import describe, explore, rooms, sites
from tools.dungeon_measure.kinds import kind

NEAR, STEP = 100.0, 16.0
FLOOR = ("tripwire", "pressure plate", "bear trap", "fire plate", "safe floor plate")


def linear(c: np.ndarray) -> np.ndarray:
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lab(rgb: np.ndarray) -> np.ndarray:
    """CIE Lab of a linear colour (0 to 1)."""
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x = (m @ np.asarray(rgb, float)) / np.array([0.9505, 1.0, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def turn(rot) -> np.ndarray:
    """The game's turn: about z, then y, then x, each clockwise."""
    (sx, sy, sz), (cx, cy, cz) = np.sin(rot), np.cos(rot)
    X = np.array([[1, 0, 0], [0, cx, sx], [0, -sx, cx]])
    Y = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    Z = np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


class Meshes:
    def __init__(self):
        from tools.places.assets import resolve
        none = Path("/nonexistent")
        self.res, self.norm = resolve.Resolver(stack=none, asset_mods=none, derived=None), resolve.norm
        self.meshes, self.tex, self.lost = {}, {}, set()

    def texture(self, path: str) -> np.ndarray | None:
        if path not in self.tex:
            from PIL import Image
            b = self.res.read(self.norm(path, "textures"))
            try:
                im = Image.open(io.BytesIO(b)).convert("RGB") if b else None
                if im:
                    im.thumbnail((128, 128))
                self.tex[path] = linear(np.asarray(im) / 255) if im else None
            except (OSError, NotImplementedError, ValueError):
                self.tex[path] = None
            if self.tex[path] is None:
                self.lost.add(path)
        return self.tex[path]

    def get(self, model: str) -> dict | None:
        """{P points, C colours, up, lo, hi} of a mesh in its own space."""
        if model not in self.meshes:
            self.meshes[model] = self.lay(model)
        return self.meshes[model]

    def lay(self, model: str) -> dict | None:
        from tools.places.assets import nifglb
        b = self.res.read(self.norm(model, "meshes"))
        if not b:
            self.lost.add(model)
            return None
        try:
            shapes = [s for s in nifglb.drawable(nifglb.dump(b)) if not nifglb.is_effect(s)]
        except nifglb.MeshError:
            self.lost.add(model)
            return None
        P, C, up, lo, hi = [], [], [], np.full(3, 1e9), np.full(3, -1e9)
        for s in shapes:
            m = np.array(s["m"], float).reshape(3, 4)
            V = s["P"] @ m[:, :3].T + m[:, 3]
            lo, hi = np.minimum(lo, V.min(0)), np.maximum(hi, V.max(0))
            t = self.texture(s["tex"][0]) if s["tex"] and s["tex"][0] else None
            if t is None or s["UV"] is None:
                continue
            I = s["I"]
            a, u, v = V[I[:, 0]], V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]
            cross = np.cross(u, v)
            area = np.linalg.norm(cross, axis=1) / 2
            n = np.maximum(1, np.minimum(400, area / STEP ** 2)).astype(int)
            who = np.repeat(np.arange(len(I)), n)
            k = np.concatenate([np.arange(x) for x in n])
            r1, r2 = (0.5 + k * 0.7548777) % 1, (0.5 + k * 0.5698403) % 1      # an even spread over the triangle
            f = r1 + r2 > 1
            r1, r2 = np.where(f, 1 - r1, r1), np.where(f, 1 - r2, r2)
            P.append(a[who] + r1[:, None] * u[who] + r2[:, None] * v[who])
            w = np.stack([1 - r1 - r2, r1, r2], 1)
            uv = (s["UV"][I[who]] * w[:, :, None]).sum(1) % 1
            col = t[(uv[:, 1] * t.shape[0]).astype(int) % t.shape[0], (uv[:, 0] * t.shape[1]).astype(int) % t.shape[1]]
            if s["C"] is not None and s["shader"].get("vertex_colors"):
                col = col * (s["C"][I[who]][:, :, :3] * w[:, :, None]).sum(1)
            C.append(np.hstack([col, (area / n)[who][:, None]]))
            up.append((cross[:, 2] / np.maximum(1e-9, area * 2))[who])
        if not P:
            return {"P": np.zeros((0, 3)), "C": np.zeros((0, 4)), "up": np.zeros(0), "lo": lo, "hi": hi}
        return {"P": np.vstack(P), "C": np.vstack(C), "up": np.concatenate(up), "lo": lo, "hi": hi}


def ambient(ix: dict, cell: int) -> np.ndarray:
    """The cell's even light: its ambient colour, its own or its lighting template's, and its mean over the six sides."""
    v = ix["cells"][cell]
    s = dict(v["subs"])
    d = s.get("XCLL")
    if s.get("LTMP") and (not d or len(d) >= 92 and struct.unpack_from("<I", d, 88)[0] & 1):
        t = ix["bases"].get(next((g for g in (int.from_bytes(s["LTMP"], "little"),) if g in ix["bases"]), 0))
        d = sites.field(t, "DATA") if t else d
    if not d:
        return np.zeros(3)
    base = np.array(list(d[:3]), float) / 255
    six = np.array([list(d[40 + 4 * i:43 + 4 * i]) for i in range(6)], float).mean(0) / 255 if len(d) >= 64 else np.zeros(3)
    return np.maximum(base, six)


def lamps(ix: dict, cell: int) -> list[tuple]:
    """(position, colour times strength, reach) of each lamp that starts lit."""
    out = []
    for r in ix["refs"][cell].values():
        b = ix["bases"].get(r["base"])
        if not b or b["sig"] != "LIGH" or r.get("off"):
            continue
        d = sites.field(b, "DATA")
        _, reach, R, G, B = struct.unpack_from("<iI3B", d)
        fade = sites.field(b, "FNAM")
        reach += r.get("radius", 0)
        if reach > 0:
            out.append((np.array(r["pos"]), np.array([R, G, B]) / 255 * (struct.unpack("<f", fade)[0] if fade else 1.0), reach))
    return out


def light_at(p, amb: np.ndarray, L: list[tuple]) -> dict:
    got, near, n = amb.copy(), 1e9, 0
    for q, c, reach in L:
        d = float(np.linalg.norm(p - q))
        near = min(near, d)
        if d < reach:
            got, n = got + c * (1 - d / reach), n + 1
    return {"light": float(got @ (0.2126, 0.7152, 0.0722)), "ambient": float(amb @ (0.2126, 0.7152, 0.0722)), "lamps": n, "lamp_m": near / 70 if L else None}


def floor_light(m: dict, amb: np.ndarray, L: list[tuple]) -> np.ndarray:
    """The light at the middle of each triangle of a cell's walking mesh."""
    w = np.array([0.2126, 0.7152, 0.0722])
    got = np.full(len(m["C"]), float(amb @ w))
    for q, c, reach in L:
        got += np.maximum(0, 1 - np.linalg.norm(m["C"] - q, axis=1) / reach) * float(c @ w)
    return got


def measure(ix: dict, bases: list[int]) -> dict:
    """base -> a row for each placed one."""
    B, want, M = ix["bases"], set(bases), Meshes()
    home = {c: n for n, (_, cs) in sites.dungeons(ix).items() for c in cs}
    groups, out = defaultdict(list), defaultdict(list)
    for c, rs in ix["refs"].items():
        v = ix["cells"].get(c)
        if v and sites.is_real(v) and any(r["base"] in want for r in rs.values()):
            groups[home.get(c, c)].append(c)
    from scipy.spatial import cKDTree
    for name, cells in groups.items():
        site = explore.Site(ix, cells)
        for c in site.cells:
            here = {g: r for g, r in ix["refs"][c].items() if r["base"] in want}
            if not here:
                continue
            still = []
            for r in ix["refs"][c].values():
                b = B.get(r["base"])
                if b and b["sig"] == "STAT" and b.get("model") and not r.get("off") and "obnd" in b:
                    reach = max(map(abs, b["obnd"])) * 1.75 * r.get("scale", 1.0)
                    still.append((np.array(r["pos"]), reach, r, b["model"]))
            amb, L = ambient(ix, c), lamps(ix, c)
            m = site.mesh.get(c)
            W = rooms.walls(m) if m else None
            F = floor_light(m, amb, L) if m else None
            tree = cKDTree(W) if W is not None and len(W) else None
            for g, r in here.items():
                p = np.array(r["pos"])
                b = B[r["base"]]
                own = M.get(b["model"]) if b.get("model") else None
                mid = p + (turn(r["rot"]) @ ((own["lo"] + own["hi"]) / 2 if own and own["hi"][0] > -1e8 else np.zeros(3))) * r.get("scale", 1.0)
                row = {"at": g, "cell": ix["cells"][c]["edid"], **light_at(mid, amb, L)}
                if F is not None and len(F):
                    row["floor_light"], row["darker"] = float(np.median(F)), float((F < row["light"] - 1e-9).mean() + (abs(F - row["light"]) < 1e-9).mean() / 2)
                pts, cols, ups = [], [], []
                for q, reach, s, model in still:
                    if np.linalg.norm(q - mid) > reach + NEAR:
                        continue
                    k = M.get(model)
                    if not k or not len(k["P"]):
                        continue
                    P = k["P"] @ turn(s["rot"]).T * s.get("scale", 1.0) + q
                    ok = np.linalg.norm(P - mid, axis=1) < NEAR
                    pts.append(P[ok])
                    cols.append(k["C"][ok])
                    ups.append(k["up"][ok])
                P = np.vstack(pts) if pts else np.zeros((0, 3))
                if len(P) and own and len(own["C"]):
                    C = np.vstack(cols)
                    U = np.concatenate(ups)
                    if kind(b)[1] in FLOOR and (U > 0.5).sum() >= 5:
                        use = U > 0.5
                        if kind(b)[1] == "tripwire":
                            under = use & (np.linalg.norm(P[:, :2] - p[:2], axis=1) < 50)
                            if under.sum() >= 3:
                                wire = p[2] + 16 * r.get("scale", 1.0)
                                row["height_cm"] = (wire - float(np.median(P[under][:, 2]))) / 0.7
                    else:
                        use = np.ones(len(P), bool)
                    a = np.average(own["C"][:, :3], axis=0, weights=own["C"][:, 3])
                    z = np.average(C[use][:, :3], axis=0, weights=C[use][:, 3])
                    la, lz = lab(np.clip(a, 0, 1)), lab(np.clip(z, 0, 1))
                    row.update(own_l=float(la[0]), round_l=float(lz[0]), apart=float(np.linalg.norm(la - lz)))
                if tree is not None:
                    t = site.tri(r["pos"], c)
                    spot = m["C"][t - site.base[c]] if t is not None else None
                    if spot is not None and math.dist(spot[:2], p[:2]) < 250 and abs(spot[2] - p[2]) < 200:
                        row["way_m"] = 2 * float(tree.query((p[0], p[1], spot[2]))[0]) / 70
                fired = [math.dist(site.refs[t]["pos"], r["pos"]) / 70 for t in describe.reached_by(site, g) if site.where[t] == c and kind(B.get(site.refs[t]["base"]))[0] == "trap"]
                if fired:
                    row["danger_m"], row["danger_far_m"] = min(fired), max(fired)
                out[r["base"]].append(row)
    out["lost"] = sorted(M.lost)
    out["size"] = {b: (lambda k: [round(float(x) / 0.7) for x in k["hi"] - k["lo"]] if k and k["hi"][0] > -1e8 else None)(M.get(B[b]["model"])) if B[b].get("model") else None for b in bases}
    return out


def most_used(ix: dict, n: int = 30) -> list[tuple[int, int, int]]:
    """(base, placed indoors, outdoors) of the `n` most placed triggers: what is trodden on, walked into, opened or worked."""
    take = ("tripwire", "pressure plate", "weight pedestal", "tension trigger on a door or lid", "bear trap", "fire plate", "safe floor plate", "bone alarm")
    got = defaultdict(lambda: [0, 0])
    for c, rs in ix["refs"].items():
        if c in ix["cells"] and sites.is_real(ix["cells"][c]):
            for r in rs.values():
                got[r["base"]][0] += 1
    for (b, _), k in ix["out"].items():
        got[b][1] += k
    ok = [(b, *v) for b, v in got.items() if kind(ix["bases"].get(b))[1] in take or kind(ix["bases"].get(b))[0] == "control"]
    return sorted((x for x in ok if ix["bases"][x[0]].get("model")), key=lambda x: -x[1] - x[2])[:n]
