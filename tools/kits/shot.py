"""A built kit place from a person's eye, before and after a change, in seconds: one ray a pixel into its real triangles,
with its own textures, a sun with shadows and an open sky. The quick look of every round; no path tracer, no bake.

    python -m tools.kits.shot <out.jpg> <place,place> <view[,view...]|stands> "Before=now" "After=<folder>" [--wire] [--size 1000]

`now` is the place as its files stand; a folder is what tools/kits/economy/blocks.py left with --out, or replacement nifs
under the kit's own file names. A view is one of the kit site's own (survey/views.json); `stands` is the twelve every round
is judged from. The figures printed for each pair: the share of the picture where sky and city changed places, and the mean
difference of the rest (0 to 255). A face seen from behind, which the game would not draw, is painted magenta and counted."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tools.kits import block as K
from tools.kits.economy.blocks import LEAFY, UNITS, origin, short, struck, turn
from tools.places.kit_blocks import SQUARE
from tools.places.kit_intake import DERIVED

STANDS = ["Street", "Pivot", "Rise", "Climb", "Court", "Shop", "StreetCompany", "Customs", "Quay", "Lodge1", "Arena", "Heights"]
_tex: dict = {}


def texture(data: Path, uri: str, wide: int = 1024):
    """Colour and normal, each with its smaller copies."""
    if uri not in _tex:
        got = []
        for u in (uri, uri.replace(".dds", "_n.dds")):
            f = K.picture(data, u, wide)
            whole = np.asarray(Image.open(f).convert("RGB")) if f else None
            a = np.asarray(whole, "f4") / 255 if f else np.full((4, 4, 3), .5, "f4")
            m = [whole if f else a]      # the largest copy stays in its file's bytes: a quarter of its size, the same colours
            while min(a.shape[:2]) > 4:
                a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
                m.append(a)
            got.append(m)
        _tex[uri] = got
    return _tex[uri]


def sample(copies, uv, level):
    out, L = np.empty((len(uv), 3), "f4"), np.clip(np.round(level), 0, len(copies) - 1).astype(int)
    for l in np.unique(L):
        k, a = L == l, copies[l]
        h, w = a.shape[:2]
        of = (lambda y, x: a[y, x]) if a.dtype != np.uint8 else (lambda y, x: a[y, x].astype("f4") / 255)
        x, y = uv[k, 0] * w - .5, uv[k, 1] * h - .5
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = (x - i)[:, None], (y - j)[:, None]
        out[k] = ((of(j % h, i % w) * (1 - fx) + of(j % h, (i + 1) % w) * fx) * (1 - fy)
                  + (of((j + 1) % h, i % w) * (1 - fx) + of((j + 1) % h, (i + 1) % w) * fx) * fy)
    return out


def scene(kind: str, places: list[str], eye, at, reach: float):
    """[(texture, P, U, N, I)] in the site's metres, and the draws they make."""
    base = np.array(K.SITES[places[0]][0])
    org = origin(places[0])

    def close(p):      # by whole squares of ground, so before and after show the same things
        return min(np.hypot(*(np.asarray(p)[:2] - np.array(v)[:2])) for v in (eye, at)) < reach
    near, out = [base + np.array(v) * UNITS for v in (eye, at)], []
    folder = None if kind == "now" else Path(kind).expanduser()
    if folder and not folder.is_dir():
        raise SystemExit(f"no folder {folder}")
    if folder and (folder / "blocks.json").exists():
        for name, (corner, *_) in json.loads((folder / "blocks.json").read_text()).items():
            o = np.array(corner) - base / UNITS
            if close(o):
                z = np.load(folder / f"{name}.npz")
                out += [(str(t), z[f"P{i}"] + o, z[f"U{i}"], z[f"N{i}"], z[f"I{i}"]) for i, t in enumerate(z["tex"])]
    for model, r, ns in K.rows_near(places, near, reach + SQUARE):
        w = np.array(r["pos"][:2]) / UNITS - org[:2]
        if not close((np.floor(w / SQUARE) + .5) * SQUARE + org[:2] - base[:2] / UNITS):
            continue
        if folder and (folder / "blocks.json").exists() and r["kind"] != "door":
            continue
        f = DERIVED / f"argonia-{ns}" / "meshes" / model
        f = folder / f.name if folder and (folder / f.name).exists() else f
        npz, tex = K.decoded(f)
        z, R, p = np.load(npz), turn(*r["rot"]) * r["scale"], (np.array(r["pos"]) - base) / UNITS
        out += [(t, z[f"P{i}"] @ R.T + p, z[f"U{i}"], z[f"N{i}"] @ R.T / r["scale"], z[f"I{i}"].reshape(-1, 3)) for i, t in enumerate(tex)]
    return out


def shoot(kind: str, places: list[str], eye, at, lens: float, wide: int, reach: float = 45, wire: bool = False):
    """`draw`, a place as its files stand drawn once and remembered."""
    if kind != "now":
        return draw(kind, places, eye, at, lens, wide, reach, wire)
    rows = [(m, r["pos"], r["rot"], r["scale"]) for m, r, _ in K.rows_near(places, [np.array(K.SITES[places[0]][0]) + np.array(v) * UNITS
                                                                              for v in (eye, at)], reach + SQUARE)]
    f = K.CACHE / "shots" / f"{short('p2', rows, eye, at, lens, wide, reach, wire)}.npz"
    if not f.exists():
        got = draw(kind, places, eye, at, lens, wide, reach, wire)
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, im=got[0], sky=got[1], rest=np.array(got[2:]))
    z = np.load(f)
    return z["im"], z["sky"], int(z["rest"][0]), int(z["rest"][1]), float(z["rest"][2])


def draw(kind: str, places: list[str], eye, at, lens: float, wide: int, reach: float = 45, wire: bool = False, fine: int = 2):
    """The picture, where it shows sky, and its triangles, draws and share of faces seen from behind."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    S, data = scene(kind, places, eye, at, reach), DERIVED / f"argonia-{places[0]}"
    eye, at = np.array(eye, float), np.array(at, float)
    first = np.cumsum([0] + [len(s[4]) for s in S])
    T = np.concatenate([s[1][s[4]] for s in S]).astype("f4")
    sc = EmbreeScene()
    TriangleMesh(sc, T)
    high = int(wide * .62)
    W, H = wide * fine, high * fine
    f = (at - eye) / np.linalg.norm(at - eye)
    r = np.cross(f, [0, 0, 1])
    r /= np.linalg.norm(r)
    k = 18 / abs(lens)
    x, y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2)
    D = (f + x.ravel()[:, None] * k * r + y.ravel()[:, None] * k * H / W * np.cross(r, f)).astype("f4")
    D /= np.linalg.norm(D, axis=1)[:, None]
    # a face is drawn from its front alone (leaves from both), so the picture comes from the faces turned to the eye; where
    # a back stands a hand's breadth or more before what is drawn, the model is open there and it shows as a fault
    leaf = np.concatenate([np.full(len(s[4]), Path(s[0]).stem in LEAFY) for s in S])
    front = np.flatnonzero(leaf | (np.einsum("ij,ij->i", np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), T[:, 0] - eye) <= 0))
    drawn = EmbreeScene()
    TriangleMesh(drawn, T[front])
    o = np.broadcast_to(eye.astype("f4"), D.shape).copy()
    q, every = drawn.run(o, D, output=1), sc.run(o, D, output=1)
    open_ = (every["geomID"] >= 0) & ((q["geomID"] < 0) | (q["tfar"] > every["tfar"] + .1))
    q["primID"] = np.where(q["geomID"] >= 0, front[np.maximum(q["primID"], 0)], -1)
    for key in ("geomID", "primID", "u", "v", "tfar"):
        q[key] = np.where(open_, every[key], q[key])
    hit = q["geomID"] >= 0
    img = np.array([.60, .70, .80], "f4") * (1 - .25 * np.clip(D[:, 2:3], 0, 1))
    at_ = np.flatnonzero(hit)
    tri, far, dirs = q["primID"][at_], q["tfar"][at_], D[at_]
    b = np.column_stack([1 - q["u"][at_] - q["v"][at_], q["u"][at_], q["v"][at_]])
    which = np.searchsorted(first, tri, "right") - 1
    C, N, back = np.zeros((len(at_), 3), "f4"), np.zeros((len(at_), 3), "f4"), np.zeros(len(at_), bool)
    g = np.cross(T[tri, 1] - T[tri, 0], T[tri, 2] - T[tri, 0])
    area = np.linalg.norm(g, axis=1)
    g /= np.maximum(area, 1e-12)[:, None]
    turned = np.einsum("ij,ij->i", g, dirs) > 0
    g[turned] *= -1
    for s in np.unique(which):
        m = which == s
        t, P, U, Nn, F = S[s]
        F = F[tri[m] - first[s]]
        uv, n = np.einsum("ij,ijk->ik", b[m], U[F]), np.einsum("ij,ijk->ik", b[m], Nn[F])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        p = P[F]
        e1, e2, d1, d2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]
        tan, bit = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det, (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det
        colour, normal = texture(data, t)
        level = np.log2(np.maximum(far[m] * 2 * k / W / np.maximum(np.linalg.norm(tan, axis=1), 1e-6) * colour[0].shape[1] * 1.3, 1))
        C[m], v = sample(colour, uv, level), sample(normal, uv, level) * 2 - 1
        tan /= np.maximum(np.linalg.norm(tan, axis=1), 1e-9)[:, None]
        bit /= np.maximum(np.linalg.norm(bit, axis=1), 1e-9)[:, None]
        n[np.einsum("ij,ij->i", n, dirs[m]) > 0] *= -1
        back[m] = turned[m] & (Path(t).stem not in LEAFY)
        n = v[:, :1] * tan + v[:, 1:2] * bit + np.maximum(v[:, 2:], .1) * n
        N[m] = n / np.linalg.norm(n, axis=1)[:, None]
    toward = np.arctan2(at[1] - eye[1], at[0] - eye[0]) + np.pi + .75
    sun = np.array([np.cos(toward) * .67, np.sin(toward) * .67, .74], "f4")
    X = (eye + dirs * far[:, None] + g * .006 - dirs * .002).astype("f4")
    light = np.clip(N @ sun, 0, 1) * ~struck(sc, X, np.broadcast_to(sun, X.shape))
    rng, sky = np.random.default_rng(0), np.zeros(len(X), "f4")
    for _ in range(6):
        v = rng.normal(size=X.shape).astype("f4")
        v = v / np.linalg.norm(v, axis=1)[:, None] + N
        v /= np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]
        sky += ~struck(sc, X, v.astype("f4"), np.full(len(X), 6, "f4"))
    sky /= 6
    lit = C ** 2.2 * (light[:, None] * np.array([2.5, 2.3, 2.0]) + sky[:, None] * np.array([.85, .95, 1.1]) * (.75 + .25 * N[:, 2:3]))
    if wire:
        edge = b.min(1) * np.sqrt(area) / (far * 2 * k / W)
        lit = np.where((edge < 1.1)[:, None], [.02, .04, .25], ((.35 + .5 * light) * (.5 + .5 * sky))[:, None])
    if kind != "now":
        lit[back] = [1, 0, 1]
    img[at_] = np.clip(lit, 0, 1) ** (1 / 2.2)
    small = img.reshape(high, fine, wide, fine, 3).mean((1, 3))
    draws = len({(i, s[0]) for i, s in enumerate(S)})
    return (small * 255).astype("u1"), ~hit.reshape(high, fine, wide, fine).any((1, 3)), len(T), draws, float(back.mean()) if len(back) else 0.


def differ(a, b, sky_a, sky_b) -> tuple[float, float]:
    """Outline changed, in 100 of the picture, and the mean difference elsewhere."""
    same = ~(sky_a ^ sky_b)
    return 100 * float((~same).mean()), float(np.abs(a.astype(int) - b.astype(int))[same].mean())


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out", type=Path)
    a.add_argument("places")
    a.add_argument("views")
    a.add_argument("of", nargs="+")
    a.add_argument("--wire", action="store_true")
    a.add_argument("--size", type=int, default=1000)
    a.add_argument("--reach", type=float, default=45)
    q = a.parse_args(argv)
    places, t0 = q.places.split(","), time.time()
    known = json.loads((K.SITES[places[0]][1] / "survey" / "views.json").read_text())
    views = STANDS if q.views == "stands" else q.views.split(",")
    of, high, top = [s.partition("=")[::2] for s in q.of], int(q.size * .62), 46
    sheet = Image.new("RGB", (q.size * len(of), (high * (1 + q.wire) + top) * len(views)), (250, 249, 246))
    d, big, small = ImageDraw.Draw(sheet), ImageFont.load_default(20), ImageFont.load_default(14)
    for j, name in enumerate(views):
        eye, at, lens = known[name]
        y, was = j * (high * (1 + q.wire) + top), None
        for i, (label, kind) in enumerate(of):
            im, sky, tris, draws, back = shoot(kind, places, eye, at, lens, q.size, q.reach)
            sheet.paste(Image.fromarray(im), (i * q.size, y + top))
            if q.wire:
                sheet.paste(Image.fromarray(shoot(kind, places, eye, at, lens, q.size, q.reach, wire=True)[0]), (i * q.size, y + top + high))
            d.text((i * q.size + 8, y + 3), label, fill=(25, 25, 25), font=big)
            d.text((i * q.size + 8, y + 27), f"{tris:,} triangles near this view", fill=(80, 80, 80), font=small)
            said = f"{name:16} {label:12} {tris:>10,} tris {draws:>5} shapes  behind {100 * back:.2f}%"
            if was:
                said += "  outline %.2f%%  mean %.1f" % differ(was[0], im, was[1], sky)
            else:
                was = im, sky
            print(said, f" {time.time() - t0:.0f}s", flush=True)
    sheet.save(q.out, quality=88)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
