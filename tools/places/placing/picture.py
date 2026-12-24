"""What a furnished room looks like, drawn by the run that placed it, from the triangles it already holds: the plan of
each floor cut at head height, and views from where a person can stand, chosen to see the most of what was placed.
Textured from the kit's own materials and the pieces' own textures, lit by the room's own lights with their shadows.
No viewer is started and the room is not read again.

    draw(space, refs, lights, out) -> [picture files]        refs {thing id: the ref as it is written}
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from .geom import Rays

UNITS = 70.0
TEX = 256            # the side textures are read at: a view is judged at arm's length, never a grain
VIEW = (640, 448)
EYE = 1.55
MADE_OUT = 250        # rays of a view on a thing before a reader makes it out: 32 pixels square of the still
PASSES = 5           # how many see-through faces a ray goes on past
AMBIENT = 0.16
DIM = 0.27           # the light a face can be read by, a little over what comes from everywhere
_TEX: dict = {}
_PIECE: dict = {}


def _file(p) -> np.ndarray | None:
    from PIL import Image
    p = Path(p)
    if p not in _TEX:
        _TEX[p] = np.asarray(Image.open(p).convert("RGBA").resize((TEX, TEX)), "f") / 255 if p.exists() else None
    return _TEX[p]


def piece_faces(model: str) -> list:
    """[(triangles in the model's frame, uv, texture or None, colour, cut-off)] of a held piece."""
    from tools.places import assets
    from tools.places.assets import glb
    from tools.places.assets.nifglb import uri_path
    k = str(model).lower()
    if k in _PIECE:
        return _PIECE[k]
    out = _PIECE[k] = []
    j, b = glb.read(Path(assets.mesh_info(k)["glb"]).read_bytes())
    for n in j.get("nodes", []):
        if "mesh" not in n or (n.get("extras") or {}).get("moves"):
            continue
        m = np.array(n.get("matrix", np.eye(4).T.ravel()), float).reshape(4, 4).T
        for p in j["meshes"][n["mesh"]]["primitives"]:
            a, mat = p["attributes"], j["materials"][p["material"]]
            idx = glb.accessor(j, b, p["indices"]).reshape(-1, 3)
            tri = (glb.accessor(j, b, a["POSITION"]) @ m[:3, :3].T + m[:3, 3])[idx]
            uv = glb.accessor(j, b, a["TEXCOORD_0"])[idx] if "TEXCOORD_0" in a else np.zeros((len(idx), 3, 2))
            pbr, t = mat.get("pbrMetallicRoughness", {}), None
            if "baseColorTexture" in pbr:
                info = assets.tex_info(uri_path(j["images"][j["textures"][pbr["baseColorTexture"]["index"]]["source"]]["uri"]), 512)
                t = _file(info["webp"]) if info else None
            cut = mat.get("alphaCutoff", 0.5) if mat.get("alphaMode") in ("MASK", "BLEND") else 0.0
            out.append((tri, uv, t, np.array(pbr.get("baseColorFactor", [1, 1, 1, 1]), "f"), cut))
    return out


class Picture:
    def __init__(self, space, refs: dict):
        from tools.places import xform
        self.space, sc = space, space.scene
        tris, uvs, mats, tex, cuts, tints, owner = [], [], [], [], [], [], []

        def add(tri, uv, t, col, cut, who):
            tris.append(np.asarray(tri, "f"))
            uvs.append(np.asarray(uv, "f"))
            mats.append(np.full(len(tri), len(tex), np.int32))
            owner.append(np.full(len(tri), who, np.int32))
            tex.append(np.ones((1, 1, 4), "f") * [0.6, 0.55, 0.5, 1] if t is None else t)
            cuts.append(cut)
            tints.append(col)
        if sc.work is not None and sc.city:
            self._fabric(add, sc)
        else:
            add(sc.fabric, np.zeros((len(sc.fabric), 3, 2)), None, np.ones(4), 0, -1)
        self.names = []
        for i, model, m in [*((p.id, p.model, p.m) for p in sc.pieces if p.model),
                            *((i, sc_model(r["base"]), self._m(xform, r, sc)) for i, r in refs.items())]:
            if not model or str(model).lower().startswith("effects/fxsmoke"):
                continue
            try:
                faces = piece_faces(model)
            except Exception:  # noqa: BLE001 - a model that cannot be drawn is missing in the picture, never a stop
                continue
            self.names.append(i)
            for tri, uv, t, col, cut in faces:
                add(tri @ m[:3, :3].T + m[:3, 3], uv, t, col, cut, len(self.names) - 1)
        self.tri, self.uv = np.concatenate(tris), np.concatenate(uvs)
        self.mat, self.owner = np.concatenate(mats), np.concatenate(owner)
        self.tex, self.cut, self.tint = tex, np.array(cuts), np.array(tints, "f")
        self.rays = Rays(self.tri)

    @staticmethod
    def _m(xform, r, sc):
        m = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1)), float).copy()
        m[:3, 3] -= np.asarray(sc.origin, float)
        m[:3] /= UNITS
        return m

    @staticmethod
    def _fabric(add, sc):
        from .scene import kit
        nav = kit(sc.work)[1]
        v = np.memmap(sc.work / "atlas" / "rooms" / sc.room / "atlas" / "city0.bin", mode="r", dtype="<f4").reshape(-1, 8)
        made = next((q / "materials" for q in [sc.work, *sorted(sc.work.parent.glob("*"))] if (q / "materials").is_dir()), None)
        for key, x, y, z, a, _g, u, t, w in sc.city["layout"]:
            m = (np.diag([u, t, w]) @ nav.nav.frame(a).T if hasattr(nav, "nav") else np.diag([u, t, w]) @ nav.frame(a).T).astype("f")
            for name, i, k in sc.city["pieces"][key]["0"]:
                q = v[i // 32:i // 32 + k]
                png = _file(made / f"{name}.png") if made else None
                add((q[:, :3] @ m + [x, y, z]).reshape(-1, 3, 3), q[:, 6:8].reshape(-1, 3, 2), png, np.ones(4), 0.5, -1)

    def look(self, o, d, limit=60.0):
        """For each ray: how far, the face's normal, its colour and whose it is, past what is cut away there."""
        n = len(o)
        far, nor = np.full(n, np.inf), np.zeros((n, 3), "f")
        col, who = np.zeros((n, 3), "f"), np.full(n, -2)
        live, start = np.arange(n), np.zeros(n)
        for _ in range(PASSES):
            t, prim, ng = self.rays.cast(o[live] + d[live] * start[live, None], d[live], limit)
            hit = prim >= 0
            live, t, prim, ng = live[hit], t[hit], prim[hit], ng[hit]
            if not len(live):
                break
            at = o[live] + d[live] * (start[live] + t)[:, None]
            a, b, c = (self.tri[prim, k] for k in range(3))
            v0, v1, v2 = b - a, c - a, at - a
            d00, d01, d11 = (np.einsum("ij,ij->i", p, q) for p, q in ((v0, v0), (v0, v1), (v1, v1)))
            d20, d21 = (np.einsum("ij,ij->i", v2, q) for q in (v0, v1))
            den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-14, 1, d00 * d11 - d01 * d01)
            q1, q2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            w = np.column_stack((1 - q1 - q2, q1, q2))
            uv = np.nan_to_num(np.einsum("ij,ijk->ik", w, self.uv[prim]))
            rgba = np.ones((len(live), 4), "f")
            for m in np.unique(self.mat[prim]):
                k = self.mat[prim] == m
                tx = self.tex[m]
                h, wd = tx.shape[:2]
                rgba[k] = tx[(np.mod(uv[k, 1], 1) * h).astype(int) % h, (np.mod(uv[k, 0], 1) * wd).astype(int) % wd] * self.tint[m]
            seen = rgba[:, 3] >= self.cut[self.mat[prim]]
            i = live[seen]
            far[i], nor[i], col[i], who[i] = (start[live] + t)[seen], ng[seen], rgba[seen, :3], self.owner[prim][seen]
            start[live[~seen]] += t[~seen] + 1e-3
            live = live[~seen]
        return far, nor, col, who

    def light(self, at, nor, lights) -> np.ndarray:
        """Each point's light: a little from everywhere, more from above, and the room's own lights where they reach."""
        out = np.ones((len(at), 3), "f") * (AMBIENT * (1 + 0.5 * nor[:, 2:3]))
        for lt in lights:
            v = np.asarray(lt["at"], float) - at
            r = np.linalg.norm(v, axis=1)
            v /= np.maximum(r, 1e-6)[:, None]
            f = np.clip(np.einsum("ij,ij->i", v, nor), 0, 1) * np.clip(1 - (r / lt["reach"]) ** 2, 0, 1) ** 2 * lt["power"]
            k = f > 0.004
            if k.any():
                t, _p, _n = self.rays.cast(at[k] + nor[k] * 0.01, v[k], 60.0)
                f[k] *= np.where(t < r[k] - 0.25, 0.12, 1)      # the fixture's own body never puts its light out
            out += f[:, None] * np.asarray(lt["colour"], "f")
        return out

    def shoot(self, o, d, lights, shape):
        far, nor, col, who = self.look(o, d)
        k = np.isfinite(far)
        img = np.zeros((len(o), 3), "f")
        img[k] = (col[k] ** 2.2) * self.light(o[k] + d[k] * far[k, None], nor[k], lights)
        img = np.clip(img * 1.5, 0, None)
        img = (img / (1 + img * 0.45)).clip(0, 1) ** (1 / 2.2)
        return (img.reshape(*shape, 3) * 255).astype("u1"), who.reshape(shape)

    def view(self, eye, to, lights, fov=78.0):
        d, shape = self.through(eye, to, fov)
        return self.shoot(np.tile(np.asarray(eye, float), (len(d), 1)), d, lights, shape)

    def frame(self, eye, to, fov=84.0, px=(96, 70)):
        """What fills a view, cheaply: how far each of its rays goes and whose the thing it meets is."""
        d, _shape = self.through(eye, to, fov, px)
        far, _n, _c, who = self.look(np.tile(np.asarray(eye, float), (len(d), 1)), d)
        return far, who

    @staticmethod
    def through(eye, to, fov, px=VIEW):
        w, h = px
        f = np.asarray(to, float) - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1.0])
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        s = np.tan(np.radians(fov / 2))
        x, y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h * 2)
        d = f + x.reshape(-1, 1) * s * r + y.reshape(-1, 1) * s * h / w * u
        return d / np.linalg.norm(d, axis=1)[:, None], (h, w)

    def plan(self, floor, lights, px=70):
        lo, hi = self.space.survey.centre(floor.ij.min(0)) - 0.5, self.space.survey.centre(floor.ij.max(0)) + 0.5
        w, h = (np.ceil((hi - lo) * px)).astype(int)
        x, y = np.meshgrid(lo[0] + (np.arange(w) + 0.5) / px, hi[1] - (np.arange(h) + 0.5) / px)
        o = np.column_stack((x.ravel(), y.ravel(), np.full(x.size, floor.z + 1.9)))
        return self.shoot(o, np.tile([0.0, 0.0, -1.0], (len(o), 1)), lights, (h, w))[0], lo, hi, px


def sc_model(base: str):
    from tools.places.draft_bundle import catalogue
    return (catalogue().get(base) or {}).get("model")


def eyes(pic: Picture, floor, things: dict) -> list:
    """Where to stand on a floor to see what was placed: the best place, then the best for what that one missed."""
    sv = pic.space.survey
    pts = sv.centre(floor.ij[floor.stood])
    if not len(pts) or not things:
        return []
    pts = pts[np.linspace(0, len(pts) - 1, min(60, len(pts))).astype(int)]
    mid = np.array([(np.asarray(b[0]) + b[1]) / 2 for b in things.values()])
    size = np.array([np.linalg.norm(np.subtract(b[1], b[0])) for b in things.values()])
    size = np.minimum(size, 1.2) + 0.15
    see = np.zeros((len(pts), len(mid)))
    for i, p in enumerate(pts):
        v = mid - [*p, floor.z + EYE]
        r = np.linalg.norm(v, axis=1)
        t, _p, _n = pic.rays.cast(np.tile([*p, floor.z + EYE], (len(mid), 1)), v / r[:, None], 60)
        see[i] = (t > r - size / 2 - 0.1) * np.clip(r / 1.4, 0.1, 1) * size
    out, left = [], np.ones(len(mid))
    for _ in range(2):
        best = None
        for i, p in enumerate(pts):
            v = mid[:, :2] - p
            a = np.arctan2(v[:, 1], v[:, 0])
            for c in np.arange(0, 2 * np.pi, np.pi / 6):
                k = np.abs((a - c + np.pi) % (2 * np.pi) - np.pi) < np.radians(36)
                s = float((see[i] * left)[k].sum())
                if best is None or s > best[0]:
                    best = (s, i, c, k)
        s, i, c, k = best
        out.append(([*pts[i], floor.z + EYE], [pts[i][0] + np.cos(c), pts[i][1] + np.sin(c), floor.z + EYE - 0.24]))
        left = left * np.where(k & (see[i] > 0), 0.15, 1)
    return out


SHELL = re.compile(r"wall|floor|deck|ceil|door|leaf|beam|post|pillar|stair|step|frame|window|niche|slab|roof|rafter|sill|sconce|plinth|mat", re.I)


def fittings(sc) -> dict:
    """The boxes of what the builder built into the room for its trade (a carving half done, a loom, a wheel): a piece of the fabric met
    once or twice, small enough to be a thing and no part of the shell."""
    names = [str(q) for q in sc.owners or []]
    out = {}
    for i, q in enumerate(names):
        if names.count(q) > 2 or SHELL.search(q):
            continue
        t = np.asarray(sc.fabric)[np.asarray(sc.owner) == i].reshape(-1, 3)
        if len(t) and 0.3 < np.ptp(t, axis=0).max() < 2.7:
            out[f"room:{i}"] = (t.min(0), t.max(0))
    return out


CLOSE = 1.0          # m: a view with a surface nearer than this in it is of that surface
MOST = 1 / 3         # one piece filling more of a view than this hides the room
TRIED = 40           # the best eyes looked through before the least bad is taken


def open_view(far, who) -> bool:
    """Whether a view shows a room, and is not pressed against one thing of it: a hundredth of its rays may meet something near."""
    met = who[who >= 0]
    return float(np.quantile(far, 0.01)) >= CLOSE and (not len(met) or np.bincount(met).max() <= MOST * len(who))


def of_a_great_room(pic: Picture, said: dict, worth: dict, n: int = 2) -> list:
    """The builder's own views of a great room that show it best: first the one into it from beside its way in, at what the
    room is about (its altar, bench or dais), then those that show the most of what the ones before missed. [(eye, to)];
    `worth`: {a thing's name: what seeing it counts for}. A view that is blocked is left out."""
    views = [(np.asarray(v[0], float), np.asarray(v[1], float)) for v in (said.get("views") or {}).values()]
    seen = [(q, who) for q in views for far, who in [pic.frame(*q)] if open_view(far, who)]
    if not seen or not said.get("arrival"):
        return []
    at = np.asarray(said["arrival"][:3], float)
    into = [q for q, _w in seen if np.linalg.norm(q[0][:2] - at[:2]) < 3 and abs(q[0][2] - at[2]) < 2.2
            and np.linalg.norm(q[1][:2] - at[:2]) > np.linalg.norm(q[0][:2] - at[:2])]
    out, left = into[:1], dict(worth)

    def shows(who):
        ids, px = np.unique(who[who >= 0], return_counts=True)
        return {pic.names[i] for i, q in zip(ids, px) if q >= 4}
    while len(out) < n:
        for q, who in seen:
            if any(q is p for p in out):
                left = {k: v * (0.05 if k in shows(who) else 1) for k, v in left.items()}
        rest = [(sum(left.get(k, 0) for k in shows(who)), i) for i, (q, who) in enumerate(seen) if not any(q is p for p in out)]
        if not rest or max(rest)[0] <= 0:
            break
        out.append(seen[max(rest, key=lambda r: (r[0], -r[1]))[1]][0])
    return out


ENTERS = 6.0         # m: from this near where a street or a stair comes in, whoever walks in sees an outdoor space


def in_view(pic: Picture, eye, to, boxes: dict) -> list:
    """The things a view shows: what enough of its rays end on, by where they end, for what a city modelled stands in the
    drawn fabric too and is met there first."""
    d, _shape = pic.through(eye, to, 84.0)
    o = np.tile(np.asarray(eye, float), (len(d), 1))
    far = pic.look(o, d)[0]
    k = np.isfinite(far)
    at = o[k] + d[k] * far[k, None]
    return sorted(i for i, (lo, hi) in boxes.items() if not i.endswith((".cord", ".frame")) and not i.startswith("room:")
                  and ((at >= np.asarray(lo) - 0.03) & (at <= np.asarray(hi) + 0.03)).all(1).sum() >= MADE_OUT)


def shots(space, refs: dict, boxes: dict, n: int = 2, great: bool = False, pic: Picture | None = None, ways=()) -> list:
    """The views that show a furnished room best, the most of what stands in it first and then what those missed, each
    with what it shows: every thing with enough of the picture to be made out. The studio takes its stills from them.
    A `great` room (a temple, a hall, a court) is seen first from its door, then from its midst; a space with `ways` in
    from near one of them, where one shows it."""
    pic = pic or Picture(space, refs)
    boxes = {**boxes, **fittings(space.scene)}
    names = [k for k, b in boxes.items() if not k.endswith((".cord", ".frame"))]
    trade = np.array([k.startswith("room:") for k in names])
    if not names:
        return []
    lo, hi = np.array([boxes[k][0] for k in names], float), np.array([boxes[k][1] for k in names], float)
    mid, size = (lo + hi) / 2, np.linalg.norm(hi - lo, axis=1)
    sv, best = space.survey, []
    for s in space.survey.surfaces:
        if s.kind != "floor" or s.area < 3:
            continue
        pts = sv.centre(s.ij[s.stood])
        for p in pts[np.linspace(0, len(pts) - 1, min(90, len(pts))).astype(int)] if len(pts) else []:
            eye = np.array([*p, s.z + EYE])
            v = mid - eye
            r = np.linalg.norm(v, axis=1)
            top = mid * [1, 1, 0] + np.column_stack((np.zeros((len(mid), 2)), hi[:, 2]))      # a thing is known by its top too
            free = np.zeros(len(mid))
            for q in (mid, top):
                w = q - eye
                d = np.linalg.norm(w, axis=1)
                t, _p, _n = pic.rays.cast(np.tile(eye, (len(q), 1)), w / d[:, None], 60)
                free = np.maximum(free, t > d - np.minimum(size, 1.2) / 2 - 0.08)
            ring = np.arange(0, 2 * np.pi, np.pi / 8)
            wall, _p, _n = pic.rays.cast(np.tile(eye, (16, 1)), np.column_stack((np.cos(ring), np.sin(ring), np.zeros(16))), 60)
            worth = free * np.clip(size / r / 0.09, 0, 1) * (r > 0.9) * np.where(trade, 3.0, 1.0)       # smaller than this in the picture it is a speck
            if len(ways) and min(float(np.linalg.norm(np.asarray(q[:2]) - p)) for q in ways) > ENTERS:
                worth = worth * 0.5
            a = np.arctan2(v[:, 1], v[:, 0])
            for c in np.arange(0, 2 * np.pi, np.pi / 8):
                k = np.abs((a - c + np.pi) % (2 * np.pi) - np.pi) < np.radians(34)
                near = min(float(wall[np.abs((ring - c + np.pi) % (2 * np.pi) - np.pi) < np.radians(46)].min()), 1.2) / 1.2     # no wall or post filling a side of it
                if (worth * k).sum() > 0:
                    best.append((worth * k * near, eye, c))
    out, left, ways = [], np.ones(len(mid)), []
    his = of_a_great_room(pic, space.scene.programme, dict(zip(names, np.minimum(size, 1.2))), n) if great else []
    for turn in range(n):
        if turn < len(his):
            eye, to = his[turn]
            worth = np.zeros(len(mid))
            ways.append(float(np.arctan2(*(to - eye)[1::-1])))
        elif not best:
            break
        else:
            best.sort(key=lambda q: -float((q[0] * left).sum()) * (0.4 if any(np.cos(q[2] - w) > 0.3 for w in ways) else 1))
            for worth, eye, c in [*best[:TRIED], best[0]]:
                at = (mid * (worth * left)[:, None]).sum(0) / max(float((worth * left).sum()), 1e-6)
                far = max(1.5, float(np.linalg.norm(at[:2] - eye[:2])))
                to = np.array([*(eye[:2] + far * np.array([np.cos(c), np.sin(c)])), max(at[2], eye[2] - 0.42 * far)])
                if open_view(*pic.frame(eye, to)):
                    break
            ways.append(c)
        _img, who = pic.view(eye, to, [], fov=84.0)
        ids, px = np.unique(who[who >= 0], return_counts=True)
        shown = sorted({pic.names[i] for i, q in zip(ids, px) if q >= MADE_OUT and pic.names[i] in names} | set(in_view(pic, eye, to, boxes)))
        o = np.asarray(space.scene.origin, float)
        out.append(dict(eye=(eye * UNITS + o).round(1).tolist(), to=(to * UNITS + o).round(1).tolist(), shown=shown))
        left = left * np.where(np.isin(names, shown) | trade & (worth > 0), 0.05, 1)
    return out


def room_lights(space, refs: dict) -> list:
    """The room's lights as the run knows them: the kit's own, and one for each fixture placed that carries one."""
    from tools.places.light_pairs import light_row
    out = []
    for q in space.scene.programme.get("lights") or []:
        at = q.get("position") or q.get("at")
        warm = q.get("kind") in ("fire", "flame") or (q.get("color") or [1, 1, 1])[2] < 0.7
        out.append(dict(at=at, colour=q.get("color") or ([1, .72, .45] if warm else [.86, .92, 1]), power=0.8, reach=7.0))
    for r in refs.values():
        lit = light_row(dict(r, id="x"), "x", exterior=False)
        if lit:
            out.append(dict(at=(np.asarray(lit["pos"], float) - space.scene.origin) / UNITS, colour=[1, .72, .42], power=0.7, reach=5.5))
    return out


def draw(space, refs: dict, boxes: dict, title: str, path: Path) -> dict:
    """One sheet for a room: every floor's plan with its things numbered, and two views a floor. Says how many of the
    things a person sees from those places."""
    from PIL import Image, ImageDraw
    pic = Picture(space, refs)
    lights = room_lights(space, refs)
    parts, seen = [], set()
    for s in sorted((q for q in space.survey.surfaces if q.kind == "floor" and q.area > 3), key=lambda q: q.z):
        here = {k: b for k, b in boxes.items() if s.z - 0.3 < b[0][2] < s.z + 2.3
                and s.ij.min(0)[0] * 0.05 - 0.5 <= (b[0][0] + b[1][0]) / 2 - space.survey.lo[0] <= s.ij.max(0)[0] * 0.05 + 0.5}
        img, lo, hi, px = pic.plan(s, [dict(at=[*space.survey.centre(s.ij.mean(0)), s.z + 2.6], colour=[1, 1, 1], power=1.1, reach=14.0)])
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        for k, b in here.items():
            if "~" in k:
                continue
            x, y = ((b[0][0] + b[1][0]) / 2 - lo[0]) * px, (hi[1] - (b[0][1] + b[1][1]) / 2) * px
            d.text((x - 3 * len(k[:14]), y - 5), k[:14], fill=(255, 255, 90), stroke_width=1, stroke_fill=(0, 0, 0))
        im.thumbnail((620, VIEW[1]))
        parts.append(im)
        for eye, to in eyes(pic, s, here):
            shot, who = pic.view(np.array(eye), np.array(to), lights)
            seen |= {pic.names[i] for i in np.unique(who) if i >= 0}
            parts.append(Image.fromarray(shot))
    if not parts:
        return dict(seen=0)
    floor = np.concatenate([np.column_stack((space.survey.centre(s.ij[s.stood][::9]), s.zs[s.stood][::9] + 1.2))
                            for s in space.survey.surfaces if s.kind == "floor" and s.area > 3])
    lum = pic.light(floor, np.tile([0.0, 0.0, 1.0], (len(floor), 1)), [dict(q, at=np.asarray(q["at"], float)) for q in lights])
    lit = round(float((lum.mean(1) > DIM).mean()), 2)
    rows, line, wide = [], [], 0
    for p in parts:
        if line and wide + p.width > 1960:
            rows.append(line)
            line, wide = [], 0
        line.append(p)
        wide += p.width + 6
    rows.append(line)
    sheet = Image.new("RGB", (max(sum(p.width + 6 for p in r) for r in rows), 24 + sum(max(p.height for p in r) + 6 for r in rows)), (24, 24, 26))
    ImageDraw.Draw(sheet).text((6, 6), title[:260], fill=(240, 240, 240))
    y = 24
    for r in rows:
        x = 0
        for p in r:
            sheet.paste(p, (x, y))
            x += p.width + 6
        y += max(p.height for p in r) + 6
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, quality=86)
    return dict(lit=lit, seen=len(seen & set(boxes)), of=len(boxes), sheet=str(path))


