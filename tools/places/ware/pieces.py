"""The pieces, each a constructor on the kit's `Fabric`: metres, Z up, the side a person uses it from at -Y, standing
on z 0 (a hung piece with its highest point where it is tied). Sizes are the rooms' own: a person is 1.83 m.

Everything a hand would see at arm's length is shape (a lip, a slat's gap, a wane, a handle); weave, grain and glaze are
the kit's own tiling maps at their own scale. A piece is a few hundred to two thousand triangles.
"""
from __future__ import annotations

from math import atan2, cos, hypot, pi, sin, tau

PIECES: dict = {}
#   sig, copy, name   the held record a usable piece copies (a chair's, a barrel's), every field kept but its model
#   markers           what a person does at it, as Skyrim's own model of the kind carries it (x, y, z in game units,
#                     heading, 1 sit or 2 lie, entry sides), written into ours
#   store             the same model as a real container beside the still one: <Name>Store


def piece(about: str, **use):
    """Registers a constructor: what it is, and what else a palette needs to know of it."""
    def take(fn):
        name = "".join(w.title() for w in fn.__name__.split("_"))
        PIECES[name] = dict(make=fn, about=about, **use)
        return fn
    return take


# ---- shapes several pieces are made of ----
def ring(a, b, z, n, x=0.0, y=0.0, square=0.0):
    """An oval of n points, `square` 0 to 1 toward a rounded rectangle."""
    p = 2 / (2 + 3 * square)
    out = []
    for i in range(n):
        c, s = cos(tau * i / n), sin(tau * i / n)
        out.append((x + a * abs(c) ** p * (1 if c >= 0 else -1), y + b * abs(s) ** p * (1 if s >= 0 else -1), z))
    return out


def curve(pts, steps=3):
    """A soft line through the points (Catmull-Rom), `steps` cuts between each two."""
    P = [pts[0], *pts, pts[-1]]
    out = [tuple(pts[0])]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(1, steps + 1):
            t = k / steps
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                             for p, q, r, s in zip(a, b, c, d)))
    return out


def vessel(f, m, profile, n=20, x=0.0, y=0.0, soft=True):
    """A thrown or woven pot: `profile` [(z, r)] up the outside and down the inside. Its outside is drawn soft between
    its points; its foot, lip and inside are cut as given."""
    if soft and not f.lod:
        top = max(range(len(profile)), key=lambda i: profile[i][0])
        profile = [profile[0], *curve(profile[1:top + 1], 2), *profile[top + 1:]]
    elif f.lod:
        n = max(8, n // 2)
    thrown(f, m, [ring(r, r, z, n, x, y) for z, r in profile], 2 * pi * max(r for _z, r in profile))


def thrown(f, m, rings, round_):
    """Rings joined with one unbroken chart: round the pot one way, up its wall the other, one seam at the back (the
    kit's own loft cuts a chart at each change of slope, which shows as a patch on a smooth glaze)."""
    import numpy as np
    R = np.asarray(rings, float)
    n = R.shape[1]
    up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
    shift = (f.r.random(), f.r.random())
    for i in range(len(R) - 1):
        for k in range(n):
            q = (k + 1) % n
            f.face(m, [R[i, k], R[i, q], R[i + 1, q], R[i + 1, k]], shift,
                   uv=np.array([[k, up[i]], [k + 1, up[i]], [k + 1, up[i + 1]], [k, up[i + 1]]]) * (round_ / n, 1.0))
    f.face(m, [tuple(p) for p in R[0][::-1]], shift)
    f.face(m, [tuple(p) for p in R[-1]], shift)


def filled(f, m, z, r, n=14, x=0.0, y=0.0, crown=0.02):
    """What is in it: a low uneven heap closing it."""
    top = [(x + r * .55 * cos(tau * i / n), y + r * .55 * sin(tau * i / n), z + crown * (.75 + .3 * sin(3.1 * i))) for i in range(n)]
    low = ring(r, r, z - .012, n, x, y)
    f.loft(m, [low, top], cap=False)
    f.face(m, top)


def strap(f, m, pts, r, sides=6):
    from fibre_stock import strand
    if f.lod:
        sides = 3
    elif 3 < len(pts) < 9:
        pts = curve(pts, 3)
    strand(f, pts, r, mat=m, sides=sides)


def bow(x0, x1, z, rise, y=0.0, n=8):
    """A handle's line from one side to the other."""
    c, h = (x0 + x1) / 2, (x1 - x0) / 2
    return [(c - h * cos(pi * i / n), y, z + rise * sin(pi * i / n)) for i in range(n + 1)]


def basket(f, a, b, h, flare=1.16, square=.3, rim="rush", m="wicker", floor=True, z=0.0, n=20):
    """A woven body, thick at the wall, a bound rim over it."""
    t = .014
    n = max(8, n // 2) if f.lod else n
    first = len(f.faces[m])
    out = [(0, 1.0), (.33, 1 + (flare - 1) * .45), (.7, 1 + (flare - 1) * .82), (1, flare)]
    rows = [ring(a * k, b * k, z + h * u, n, square=square) for u, k in out]
    ins = [ring(a * k - t, b * k - t, z + max(h * u, .02), n, square=square) for u, k in reversed(out)]
    f.loft(m, rows + ins, (f.r.random(), f.r.random()))
    f.faces[m][first:] = [(p, q * 1.9, w) for p, q, w in f.faces[m][first:]]   # a basket's splints are finer than a hut's mat
    top = ring(a * flare - t / 2, b * flare - t / 2, z + h, n, square=square)
    strap(f, rim, [*top, top[0]], .013)
    foot = ring(a * 1.0, b * 1.0, z + .012, n, square=square)
    strap(f, rim, [*foot, foot[0]], .010, 5)


def board(f, m, x, y, z, w, d, h, **kw):
    f.box(m, x, y, z, w, d, h, min(.007, h * .3), **kw)


def frame_legs(f, m, w, d, h, s, *, foot=0.0):
    for i in (-1, 1):
        for j in (-1, 1):
            f.box(m, i * (w - s) / 2, j * (d - s) / 2, (h + foot) / 2, s, s, h - foot, .009, True)


# ---- furniture ----
@piece("a long work table, its top proud of the frame, a slatted shelf under it for crates and baskets", kind="table")
def work_table(f, w=2.3, d=.92, h=.88):
    s = .092
    with f.at():
        frame_legs(f, "oak", w - .16, d - .12, h - .052, s)
    f.hit(0, 0, h - .026, w, d, .052)
    n = 4
    for k in range(n):
        dy = d / n
        e = .012 * (f.r.random() - .5)
        board(f, "oak", e, -d / 2 + dy * (k + .5), h - .026 + .002 * (f.r.random() - .5), w + 2 * abs(e), dy - .004, .052)
    for j in (-1, 1):
        f.box("oak", 0, j * (d - .12 - s) / 2, h - .115, w - .16 - 2 * s, .034, .115, .006)
        f.box("oak", 0, j * (d - .12 - s) / 2, .17, w - .16 - 2 * s, .05, .06, .006)
    for i in (-1, 1):
        f.box("oak", i * (w - .16 - s) / 2, 0, h - .115, .034, d - .12 - 2 * s, .115, .006)
        f.box("oak", i * (w - .16 - s) / 2, 0, .17, .05, d - .12 - 2 * s, .06, .006)
    m = 9
    span = w - .16 - 2 * s
    for k in range(m):
        x = -span / 2 + span * (k + .5) / m
        f.box("oak", x, 0, .211, span / m - .02, d - .13, .022, .004)
    f.hit(0, 0, .2, w - .2, d - .16, .05)


@piece("a tall open rack of slatted shelves, made to cool bread", kind="rack")
def loaf_rack(f, w=1.5, d=.56, h=1.72, shelves=4):
    s = .062
    frame_legs(f, "oak", w, d, h, s)
    for k in range(shelves):
        z = .24 + (h - .30) * k / (shelves - 1)
        for j in (-1, 1):
            f.box("oak", 0, j * (d - s) / 2, z - .032, w - 2 * s, .03, .055, .005)
        for i in (-1, 1):
            f.box("oak", i * (w - s) / 2, 0, z - .032, .03, d - 2 * s, .055, .005)
        n = 5
        for q in range(n):
            y = -(d - .05) / 2 + (d - .05) * (q + .5) / n
            f.box("oak", .003 * sin(9 * q + k), y, z + .006, w - .02 if abs(y) < d / 2 - s else w - 2 * s - .004, (d - .05) / n - .028, .018, .004)
        f.hit(0, 0, z, w, d, .03)


@piece("a plain dining table for two, four square legs", kind="table")
def small_table(f, w=1.12, d=.82, h=.80):
    s = .07
    frame_legs(f, "oak", w - .1, d - .1, h - .04, s)
    f.hit(0, 0, h - .02, w, d, .04)
    for k in range(3):
        board(f, "oak", 0, -d / 2 + d / 3 * (k + .5), h - .02, w + .01 * f.r.random(), d / 3 - .004, .04)
    for j in (-1, 1):
        f.box("oak", 0, j * (d - .1 - s) / 2, h - .085, w - .1 - 2 * s, .028, .09, .005)
        f.box("oak", j * (w - .1 - s) / 2, 0, h - .085, .028, d - .1 - 2 * s, .09, .005)
    f.box("oak", 0, 0, .2, w - .1 - s, .045, .05, .005)
    for i in (-1, 1):
        f.box("oak", i * (w - .1 - s) / 2, 0, .2, .045, d - .1 - 2 * s, .05, .005)


@piece("a tall dresser: a cupboard below, open boards above", kind="shelf")
def dresser(f, w=1.3, d=.46, h=1.95):
    t = .036
    for i in (-1, 1):
        f.box("oak", i * (w - t) / 2, 0, h / 2, t, d, h, .005, True)
    f.box("oak", 0, d / 2 - .012, h / 2 + .03, w - 2 * t, .022, h - .08, .003, True)
    for z in (.10, .86, 1.24, 1.60):
        f.box("oak", 0, -.008, z, w - 2 * t, d - .03, .03, .004, True)
    f.box("oak", 0, -.02, h - .01, w + .09, d + .07, .042, .010, True)
    f.box("oak", 0, -.02, .885, w + .03, d + .05, .03, .008, True)
    f.box("oak", 0, -d / 2 + .03, .05, w - 2 * t, .03, .08, .004)
    for i in (-1, 1):
        x = i * (w - 2 * t) / 4
        ww = (w - 2 * t) / 2 - .008
        f.box("oak", x, -d / 2 + .012, .485, ww, .022, .71, .004)
        for j in (-1, 1):
            f.box("oak", x + j * (ww - .07) / 2, -d / 2 - .004, .485, .07, .016, .71, .004)
            f.box("oak", x, -d / 2 - .004, .485 + j * .32, ww - .14, .016, .07, .004)
        f.turn("iron", i * .05, -d / 2 - .02, [(.50, .012), (.52, .016), (.54, .008)], 8)


@piece("a clothes chest of oak boards, its lid low-domed, iron-strapped", kind="chest", store=dict(sig="CONT", copy="Skyrim.esm:09AF19", name="Chest"))
def oak_chest(f, w=1.08, d=.54, h=.44):
    t = .032
    for k in range(3):
        for j in (-1, 1):
            f.box("oak", .003 * sin(5 * k + j), j * (d - t) / 2, .035 + (h - .035) * (k + .5) / 3, w - 2 * t, t, (h - .035) / 3 - .004, .006)
        for i in (-1, 1):
            f.box("oak", i * (w - t) / 2, 0, .035 + (h - .035) * (k + .5) / 3, t, d, (h - .035) / 3 - .004, .006)
    f.box("oak", 0, 0, .06, w - .05, d - .05, .03, .004)
    for i in (-1, 1):
        f.box("oak", i * (w / 2 - .05), 0, .02, .075, d + .012, .04, .006)
    arc = [(-(d / 2 + .012) * cos(pi * k / 6), h + .012 + .135 * sin(pi * k / 6)) for k in range(7)]
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]):          # the lid's staves
        with f.at(0, (y0 + y1) / 2, (z0 + z1) / 2, 0, axes=tilt(atan2(z1 - z0, y1 - y0) * 180 / pi)):
            f.box("oak", 0, 0, 0, w + .02, hypot(y1 - y0, z1 - z0) + .010, .026, .004)
    for i in (-1, 1):
        f.loft("oak", [[(i * (w / 2 - .035) + s, y, z - .012) for y, z in arc] for s in ((-.02, .02) if i > 0 else (-.02, .02))])
    for x in (-w * .33, w * .33):                          # iron straps over the lid and down the front
        line = [(x, -d / 2 - .010, .06), (x, -d / 2 - .010, h), *[(x, y * 1.03, z + .017) for y, z in arc], (x, d / 2 + .010, h - .12)]
        for a, b in zip(line, line[1:]):
            f.beam("iron", a, b, .038, .007, 0)
    f.box("iron", 0, -d / 2 - .012, h - .035, .10, .014, .13, .004)
    f.turn("iron", 0, -d / 2 - .022, [(h - .06, .006), (h - .04, .017), (h - .02, .006)], 8)
    f.hit(0, 0, h / 2, w, d, h)
    f.hit(0, 0, h + .06, w, d * .8, .12)


@piece("a wall shelf on two cut brackets", kind="wall shelf", wall=True)
def wall_shelf(f, w=1.4, d=.27):
    z = .26
    board(f, "oak", 0, 0, z, w, d, .036)
    f.hit(0, 0, z, w, d, .036)
    for i in (-1, 1):
        x = i * (w / 2 - .19)
        f.box("oak", x, d / 2 - .02, z - .15, .05, .035, .27, .005)
        f.beam("oak", (x, d / 2 - .03, z - .23), (x, -d / 2 + .06, z - .02), .042, .042, .005)


@piece("a peg rail for a wall, with a baker's linen apron and his cap", kind="wall", wall=True)
def apron_rail(f, w=.86):
    top = 1.18
    f.box("oak", 0, .0, top, w, .028, .095, .007)
    for k in range(4):
        x = -w / 2 + .11 + k * (w - .22) / 3
        f.beam("oak", (x, -.01, top), (x, -.10, top + .02), .022, .022, 0, rounds=7)
    x0 = -w / 2 + .11
    # the apron: gathered at the peg, its bib widening to the skirt, the folds deepening as it falls
    rows = []
    for j, (z, half, fold) in enumerate(((top + .012, .02, .004), (top - .10, .085, .012), (top - .30, .14, .014),
                                         (top - .44, .22, .02), (top - .74, .25, .032), (top - 1.06, .262, .040))):
        row = []
        for k in range(13):
            u = -1 + k / 6
            x = x0 + u * half + .012 * sin(j)
            y = -.052 - fold * sin(u * 8.2 + j * .35) - .01 * j * .4
            row.append((x, y, z - .02 * (1 - u * u) * (j == 5)))
        rows.append(row)
    cloth(f, "ivory", rows)
    strap(f, "ivory", [(x0 - .22, -.07, top - .46), (x0 - .27, -.06, top - .72), (x0 - .26, -.08, top - .95)], .009, 5)
    strap(f, "ivory", [(x0 + .22, -.07, top - .46), (x0 + .26, -.055, top - .68), (x0 + .25, -.075, top - .86)], .009, 5)
    x1 = x0 + 2 * (w - .22) / 3 + .02
    with f.at(x1, -.085, top - .02, 0, axes=tilt(-72)):
        f.loft("ivory", [ring(r, r * 1.05, z, 14) for r, z in ((.082, -.03), (.085, .02), (.112, .04), (.118, .062), (.088, .085), (.03, .092))], (.3, .2))


@piece("a peg rail for a wall, with a working man's cloak, his shirt and a satchel", kind="wall", wall=True)
def cloak_rail(f, w=1.0):
    top = 1.30
    f.box("oak", 0, .0, top, w, .028, .095, .007)
    for k in range(4):
        x = -w / 2 + .11 + k * (w - .22) / 3
        f.beam("oak", (x, -.01, top), (x, -.10, top + .02), .022, .022, 0, rounds=7)
    for x0, m, shape in ((-.17, "madder", ((.015, .03, .006), (-.07, .095, .02), (-.22, .15, .03), (-.60, .20, .05), (-1.10, .245, .065))),
                         (.17, "ivory", ((.015, .03, .006), (-.06, .10, .012), (-.16, .20, .02), (-.42, .19, .03), (-.74, .20, .036)))):
        rows = [[(x0 + u * half, -.062 - fold * sin(u * 9.0 + j * .4) - .010 * j, top + dz - .02 * (1 - u * u) * (j == 4))
                 for u in (-1 + k / 7 for k in range(15))] for j, (dz, half, fold) in enumerate(shape)]
        cloth(f, m, rows, .008)
    x1 = w / 2 - .11
    strap(f, "smoked", [(x1 - .06, -.07, top - .50), (x1 - .02, -.09, top - .10), (x1, -.09, top + .02), (x1 + .02, -.09, top - .10), (x1 + .06, -.07, top - .50)], .007, 5)
    f.box("smoked", x1, -.06, top - .60, .24, .075, .20, .022)
    f.box("smoked", x1, -.101, top - .56, .245, .012, .13, .005)
    f.turn("iron", x1, -.112, [(top - .615, .004), (top - .605, .012), (top - .595, .004)], 6)


def tilt(deg):
    import numpy as np
    a = deg * pi / 180
    return np.array(((1., 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))


def cloth(f, m, rows, depth=.006):
    """A hung cloth from its rows of points: two faces and a turned hem, woven on its own length."""
    import numpy as np
    G = np.asarray(rows, float)
    uv = np.zeros((*G.shape[:2], 2))
    uv[:, 1:, 0] = np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), axis=1)
    uv[:, :, 0] -= uv[:, -1:, 0] / 2
    uv[1:, :, 1] = np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), axis=0)
    from fibre_stock import skin
    grid = [[(tuple(p), (p[0], p[1] + depth, p[2]), tuple(t)) for p, t in zip(a, b)] for a, b in zip(G[::-1], uv[::-1])]
    skin(f, grid, lambda i, j: m)


@piece("a rush mat, its ends fringed", kind="mat", flat=True)
def rush_rug(f, w=1.75, d=1.0):
    n = 8
    for k in range(n):       # woven bands side by side, each a little proud of the last
        y = -d / 2 + d * (k + .5) / n
        z = .007 + .0025 * (k % 2)
        f.loft("rush", [[(x, y - d / n / 2 - .004, .001), (x, y + d / n / 2 + .004, .001), (x, y + d / n / 2, z + .004),
                         (x, y - d / n / 2, z + .004)] for x in (-w / 2, -w / 4, 0, w / 4, w / 2)], (k * .137, .3 * k), wrap=True)
    f.faces["rush"][:] = [(p, q * 2.4, w) for p, q, w in f.faces["rush"]]
    if f.lod:
        return
    for s in (-1, 1):
        for k in range(26):
            y = -d / 2 + d * (k + .5) / 26
            e = .06 + .05 * f.r.random()
            a = .03 * (f.r.random() - .5)
            q = [(s * w / 2, y - .008, .006), (s * w / 2, y + .008, .006), (s * (w / 2 + e), y + a, .003)]
            f.face("rush", q if s > 0 else q[::-1])


# ---- wood ware ----
@piece("a dough trough, dug from one board, sloped at its sides", kind="ware")
def dough_trough(f, w=.66, d=.34, h=.13):
    t = .018
    def rect(a, b, z):
        return [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
    f.loft("cedar", [rect(w * .35, d * .30, 0), rect(w / 2 - .03, d / 2 - .004, h * .86), rect(w / 2, d / 2, h),
                     rect(w / 2 - .055, d / 2 - t, h), rect(w * .33, d * .27, .022)], (.2, .6), wrap=False)


@piece("the same trough with the morning's dough risen in it", kind="ware")
def dough_trough_full(f):
    dough_trough(f)
    lump(f, 0, 0, .03, .21, .115, .105)


def lump(f, x, y, z, a, b, h, m="ivory", n=16):
    rows = []
    for u, k in ((0, .90), (.22, 1.0), (.5, .95), (.78, .74), (.94, .42)):
        rows.append([(px * (1 + .035 * sin(3 * i + 9 * u)), py * (1 + .03 * cos(2 * i)), pz + .004 * sin(2.3 * i) * u)
                     for i, (px, py, pz) in enumerate(ring(a * k, b * k, z + h * u, n))])
    with f.at(x, y, 0):
        f.loft(m, rows, (.31, .77))


@piece("a round of dough on a floured board, a corner of cloth under it", kind="ware")
def dough_board(f):
    board(f, "cedar", 0, 0, .014, .62, .40, .028)
    f.box("cedar", .37, 0, .014, .15, .07, .026, .008)
    f.loft("ivory", [[(px, py, .0285) for px, py, _ in ring(.23 + .025 * sin(1.7), .16, 0, 14)],
                     [(px * (1 + .1 * sin(5 * i)), py * (1 + .09 * cos(4 * i)), .0305) for i, (px, py, _) in enumerate(ring(.20, .14, 0, 14))]], (.1, .1))
    lump(f, -.03, .01, .03, .135, .115, .082)


@piece("a rolling pin", kind="ware")
def rolling_pin(f, L=.46):
    r = .033
    with f.at(-L / 2, 0, r, 0, axes=lie()):
        f.turn("cedar", 0, 0, [(0, .010), (.012, .017), (.055, .016), (.075, .012), (.082, r - .002), (.095, r), (L / 2, r + .001),
                               (L - .095, r), (L - .082, r - .002), (L - .075, .012), (L - .055, .016), (L - .012, .017), (L, .010)], 12)


def lie():
    import numpy as np
    return np.array(((0., 0, 1.), (0, 1., 0), (-1., 0, 0)))


@piece("a baker's peel as long as a man, for the back of the oven; it stands on its shaft", kind="tool", tall=True)
def bread_peel(f, L=1.92):
    f.beam("cedar", (0, 0, 0), (0, 0, L - .42), .034, .034, 0, rounds=8)
    w, h, t = .30, .46, .017
    z = L - h
    out = [(-.022, z - .06), (.022, z - .06), (w / 2 - .02, z + .05), (w / 2, z + .10), (w / 2, L - .07), (w / 2 - .045, L), (-w / 2 + .045, L),
           (-w / 2, L - .07), (-w / 2, z + .10), (-w / 2 + .02, z + .05)]
    f.slab("cedar", out, 0, t)


@piece("a square slatted crate, open above", kind="crate")
def open_crate(f, w=.64, d=.44, h=.32):
    t = .018
    for i in (-1, 1):
        for j in (-1, 1):
            f.box("oak", i * (w / 2 - .035), j * (d / 2 - .035), h / 2, .036, .036, h - .01, .004)
    for k in range(3):
        z = h * (k + .5) / 3
        hh = h / 3 - .014
        e = .004 * sin(7 * k)
        for j in (-1, 1):
            f.box("oak", e, j * (d / 2 - t / 2), z, w, t, hh, .004)
        for i in (-1, 1):
            f.box("oak", i * (w / 2 - t / 2), 0, z - e, t, d - 2 * t - .002, hh, .004)
    for k in range(4):
        f.box("oak", 0, -(d - .05) / 2 + (d - .05) * (k + .5) / 4, .015, w - 2 * t, (d - .05) / 4 - .012, .018, .003)
    f.hit(0, 0, h / 2, w, d, h)


# ---- baskets ----
@piece("a round basket, wide at the mouth, two rope ears", kind="basket")
def round_basket(f):
    basket(f, .21, .21, .32, 1.22, 0)
    for s in (-1, 1):
        x = s * .25
        strap(f, "cord", [(x, -.07, .29), (x + s * .035, -.045, .355), (x + s * .04, .045, .355), (x, .07, .29)], .010, 5)


@piece("a tall deep basket for flour or grain", kind="basket")
def deep_basket(f):
    basket(f, .20, .20, .52, 1.12, 0)
    r = ring(.224, .224, .36, 20)
    strap(f, "rush", [*r, r[0]], .009, 5)


@piece("the deep basket full of flour", kind="basket")
def deep_basket_flour(f):
    deep_basket(f)
    filled(f, "ivory", .475, .212, 16, crown=.045)


@piece("a long low bread basket with a handle at each end", kind="basket")
def bread_basket(f):
    basket(f, .30, .19, .17, 1.18, .55, n=24)
    for s in (-1, 1):
        x = s * .345
        strap(f, "rush", [(x, -.075, .165), (x + s * .03, -.055, .225), (x + s * .03, .055, .225), (x, .075, .165)], .011, 6)


@piece("the bread basket with a linen cloth laid in it and over its rim", kind="basket")
def bread_basket_linen(f):
    bread_basket(f)
    n = 28
    rows = []
    for u, a, b, z in ((0, .22, .115, .030), (1, .315, .185, .135), (2, .338, .213, .19), (3, .372, .245, .178), (4, .385, .258, .115)):
        row = []
        for i, (x, y, _) in enumerate(ring(a, b, 0, n, square=.5)):
            w = .010 * sin(5 * i * tau / n + u) + .006 * sin(11 * i * tau / n)
            k = 1 + (w / hypot(x, y) if u > 1 else 0)
            row.append((x * k, y * k, z + (.055 * max(0, sin(4 * tau * i / n + .6)) * (-1) if u == 4 else .004 * sin(3 * i))))
        rows.append(row)
    f.loft("ivory", [r for r in rows], (.12, .4), cap=False)
    back = [[(x * 1.012, y * 1.012, z - .005) for x, y, z in r] for r in rows]
    f.loft("ivory", back[::-1], (.12, .4), cap=False)
    f.face("ivory", rows[0])
    f.loft("ivory", [rows[-1], back[-1]], (.12, .4), cap=False)


@piece("a lidded hamper", kind="basket")
def lidded_hamper(f):
    basket(f, .29, .20, .30, 1.06, .7, n=24)
    first = len(f.faces["wicker"])
    f.loft("wicker", [ring(.318, .223, .305, 24, square=.7), ring(.322, .227, .335, 24, square=.7), ring(.28, .19, .358, 24, square=.7)], (.6, .2))
    f.faces["wicker"][first:] = [(p, q * 1.9, w) for p, q, w in f.faces["wicker"][first:]]
    strap(f, "cord", [(-.05, -.226, .32), (-.03, -.25, .29), (.03, -.25, .29), (.05, -.226, .32)], .008, 5)


@piece("a basket hung by its bow handle", kind="hung", hung=True)
def hung_basket(f):
    H = .72
    with f.at(z=-H):
        basket(f, .15, .15, .20, 1.24, 0, n=16)
        strap(f, "rush", bow(-.185, .185, .19, .24), .011, 6)
        strap(f, "cord", [(0, 0, .425), (0, 0, H)], .006, 5)


# ---- pots ----
@piece("a bowl of red clay", kind="ware")
def clay_bowl(f, m="fired", r=.15, h=.105):
    vessel(f, m, [(0, r * .46), (.012, r * .47), (h * .45, r * .82), (h * .9, r * .985), (h, r), (h, r - .012), (h * .5, r * .78 - .008), (.022, r * .40)], 18)


@piece("a clay bowl of flour", kind="ware")
def flour_bowl(f):
    clay_bowl(f)
    filled(f, "ivory", .086, .132, 14, crown=.030)


@piece("a clay jug, its handle at one side", kind="ware")
def clay_jug(f, m="fired"):
    vessel(f, m, [(0, .062), (.015, .070), (.09, .105), (.15, .108), (.215, .078), (.25, .056), (.285, .060), (.292, .064), (.292, .052), (.25, .046), (.20, .064)], 16)
    strap(f, m, [(.058, 0, .272), (.115, 0, .262), (.145, 0, .205), (.128, 0, .150), (.098, 0, .125)], .011, 6)


@piece("a tall storage jar, wide-shouldered", kind="ware")
def clay_jar(f, m="fired"):
    vessel(f, m, [(0, .085), (.015, .094), (.14, .150), (.25, .165), (.33, .135), (.36, .098), (.385, .104), (.397, .110), (.397, .094), (.36, .084), (.30, .12)], 18)


@piece("a squat jar with a wooden lid", kind="ware")
def lidded_jar(f, m="smoked"):
    vessel(f, m, [(0, .070), (.012, .080), (.08, .112), (.135, .108), (.165, .080), (.172, .084), (.180, .084)], 16)
    f.turn("cedar", 0, 0, [(.178, .086), (.186, .090), (.198, .088), (.204, .030), (.222, .016), (.232, .020), (.238, .008)], 12)


@piece("a row of small baking tins, black iron", kind="ware")
def loaf_tin(f, w=.30, d=.14, h=.085):
    def rect(a, b, z):
        return [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
    f.loft("iron", [rect(w * .44, d * .40, 0), rect(w / 2, d / 2, h), rect(w / 2 - .005, d / 2 - .005, h), rect(w * .43, d * .38, .006)], wrap=False)


# ---- cloth stores ----
@piece("an open sack of flour, its mouth rolled down", kind="sack")
def flour_sack(f, fill="ivory"):
    n = 18
    rows = []
    for z, r, w in ((0, .205, .10), (.05, .245, .05), (.20, .262, .035), (.38, .238, .05), (.50, .196, .07), (.545, .206, .05), (.555, .222, .04), (.525, .232, .05),
                    ):
        rows.append([(x * (1 + w * sin(3 * tau * i / n + z * 7) + .4 * w * sin(7 * tau * i / n)), y * (1 + w * cos(2 * tau * i / n + z * 5)), z + .012 * sin(4 * tau * i / n) * (z > .4))
                     for i, (x, y, _) in enumerate(ring(r, r * .9, 0, n))])
    f.loft("straw", rows, (.4, .1))
    filled(f, fill, .505, .185, n, crown=.055)


@piece("an open sack of red beans", kind="sack")
def bean_sack(f):
    flour_sack(f, "madder")


# ---- hung goods ----
@piece("an iron pan hung by its handle", kind="hung", hung=True)
def hung_pan(f):
    strap(f, "iron", [(0, 0, 0), (.012, 0, -.02), (.012, 0, -.05), (0, 0, -.07), (-.012, 0, -.05), (0, .002, -.03)], .005, 5)
    f.box("iron", 0, 0, -.18, .026, .010, .25, .003)
    with f.at(0, .0, -.455, 0, axes=tilt(90)):
        vessel(f, "iron", [(-.012, .120), (.028, .152), (.030, .149), (-.005, .117)], 20)


@piece("a low three-legged stool", kind="stool")
def milking_stool(f, r=.17, h=.44):
    f.turn("oak", 0, 0, [(h - .05, r - .012), (h - .04, r), (h - .008, r), (h, r - .010)], 16)
    for k in range(3):
        a = tau * k / 3 + .5
        f.beam("oak", (.155 * cos(a), .155 * sin(a), 0), (.09 * cos(a), .09 * sin(a), h - .045), .04, .04, 0, rounds=7)
    f.hit(0, 0, h / 2, 2 * r, 2 * r, h)


@piece("a candle on a clay dish with a ring to carry it by", kind="ware")
def candle_dish(f):
    vessel(f, "fired", [(0, .050), (.008, .062), (.026, .082), (.030, .084), (.028, .078), (.010, .056)], 16)
    strap(f, "fired", [(.076, 0, .022), (.105, .018, .024), (.122, 0, .024), (.105, -.018, .024), (.076, 0, .022)], .006, 5)
    f.loft("ivory", [ring(.024, .024, z, 9) for z in (.008, .115)] + [ring(.015, .015, .122, 9)])
    f.beam("shadow", (0, 0, .120), (.003, 0, .140), .004, .004)


@piece("a patched woollen coverlet over a straw bed's mattress, its edge fallen over the side", kind="bedding")
def patched_coverlet(f, w=1.36, d=.98):
    import math
    mats = ("ochre", "ivory", "smoked", "straw", "ivory", "fired", "patina")
    nx, ny = 9, 7
    P = {}
    for i in range(2 * nx + 1):
        for j in range(2 * ny + 1):
            x, y = -w / 2 + w * i / (2 * nx), -d / 2 + d * j / (2 * ny)
            over = max(0.0, -y - .40)
            z = .030 + .010 * math.sin(4.3 * x + 2 * y) + .007 * math.sin(9 * y + 1.3 * x)
            if over:
                y, z = -.40 - .035 * min(1, over / .05), z - 1.6 * over
            P[i, j] = (x, y, z)
    for i in range(2 * nx):
        for j in range(2 * ny):
            m = mats[(3 * (i // 2) + 5 * (j // 2) + (i // 2) * (j // 2)) % len(mats)]
            f.face(m, [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]], ((i // 2) * .37 % 1, (j // 2) * .61 % 1))
    edge = [(i, 0) for i in range(2 * nx + 1)] + [(2 * nx, j) for j in range(1, 2 * ny + 1)] \
        + [(i, 2 * ny) for i in range(2 * nx - 1, -1, -1)] + [(0, j) for j in range(2 * ny - 1, -1, -1)]
    for a, b in zip(edge, edge[1:]):
        p, q = P[a], P[b]
        f.face("ivory", [(p[0], p[1], p[2] - .022), (q[0], q[1], q[2] - .022), q, p])


@piece("a full sack of grain tied at the neck, standing", kind="sack", store=dict(sig="CONT", copy="Skyrim.esm:097F54", name="Large Sack"))
def tied_sack(f):
    n = 16
    rows = []
    for z, r, w in ((0, .19, .08), (.05, .235, .05), (.20, .25, .03), (.40, .215, .05), (.52, .13, .10), (.565, .052, .14), (.60, .070, .22), (.665, .105, .26)):
        rows.append([(x * (1 + w * sin(3 * tau * i / n + z * 6) + .5 * w * sin(7 * tau * i / n)) + .02 * z, y * (1 + w * cos(4 * tau * i / n + z * 5)), z)
                     for i, (x, y, _) in enumerate(ring(r, r * .86, 0, n))])
    f.loft("straw", rows, (.2, .7))
    q = ring(.058, .052, .566, 10, .011)
    strap(f, "cord", [*q, q[0]], .009, 5)


@piece("a full sack of grain lying on its side, to be stacked", kind="sack")
def laid_sack(f, L=.74, d=.44, h=.21):
    n = 16
    rows = []
    for u, k in ((-.5, .30), (-.46, .74), (-.36, .96), (-.12, 1.0), (.16, 1.0), (.36, .93), (.45, .66), (.49, .26)):
        rows.append([(u * L + .012 * sin(5 * a), d / 2 * k * abs(cos(a)) ** .75 * (1 if cos(a) >= 0 else -1) * (1 + .03 * sin(4 * a + 9 * u)),
                      h * .46 + h * (.54 if sin(a) > 0 else .46) * k ** .7 * abs(sin(a)) ** .62 * (1 if sin(a) >= 0 else -1) + (.008 * sin(7 * a + 11 * u) if sin(a) > .3 else 0))
                     for a in (tau * i / n for i in range(n))])
    f.loft("straw", rows, (.5, .3))
    q = [(L * .485, .05 * cos(a), h * .46 + .045 * sin(a)) for a in (tau * i / 8 for i in range(9))]
    strap(f, "cord", q, .008, 4)
    f.face("straw", [(L * .49, -.05, h * .4), (L * .49 + .075, -.085, h * .33), (L * .49 + .07, .09, h * .36), (L * .49, .05, h * .4)])
    f.face("straw", [(L * .49, .05, h * .42), (L * .49 + .07, .09, h * .38), (L * .49 + .075, -.085, h * .35), (L * .49, -.05, h * .42)])


@piece("a birch broom, its handle upright", kind="tool", tall=True)
def besom(f, L=1.42):
    f.beam("cedar", (0, 0, .34), (0, 0, L), .030, .030, 0, rounds=7)
    for k in range(18):
        a = 2.4 * k
        r = .085 * ((k + 1) / 18) ** .5
        strap(f, "straw", [(.022 * cos(a), .018 * sin(a), .48), (.030 * cos(a), .024 * sin(a), .36), (r * cos(a), .7 * r * sin(a), .004 + .02 * f.r.random())], .009, 3)
    for z in (.36, .43):
        q = ring(.040, .034, z, 9)
        strap(f, "cord", [*q, q[0]], .007, 4)


@piece("a ladder-backed chair with a woven rush seat", kind="chair", sig="FURN", copy="Skyrim.esm:02EC1C", name="Chair",
       markers=[(0.0, 0.0, 34.0033, 0.0, 1, 13)])
def rush_chair(f, w=.46, d=.43, seat=.47, h=1.02):
    # its seat's height, its origin and its front are vanilla's common chair's (furniture/common/commonchair01.nif)
    for i in (-1, 1):
        x = i * (w / 2 - .02)
        f.beam("oak", (x, -d / 2 + .02, 0), (x, -d / 2 + .02, seat + .012), .040, .040, .006)
        f.beam("oak", (x, d / 2 - .03, 0), (x, d / 2 - .02, seat), .042, .040, .006)
        f.beam("oak", (x, d / 2 - .02, seat - .02), (x * 1.02, d / 2 + .075, h), .040, .036, .006)
        for z, t in ((.16, .028), (.30, .028)):
            f.beam("oak", (x, -d / 2 + .03, z), (x, d / 2 - .03, z), t, t, 0, rounds=5)
    for z in (.20, .34):
        f.beam("oak", (-w / 2 + .03, -d / 2 + .02, z), (w / 2 - .03, -d / 2 + .02, z), .028, .028, 0, rounds=5)
    f.beam("oak", (-w / 2 + .03, d / 2 - .03, .26), (w / 2 - .03, d / 2 - .03, .26), .028, .028, 0, rounds=5)
    for k, z in enumerate((.62, .77, .93)):
        y = d / 2 - .02 + .095 * (z - seat) / (h - seat)
        hh = .075 + .012 * k
        n = 5
        pts = [(-w / 2 + .03 + (w - .06) * i / n, y + .018 * sin(pi * i / n)) for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            f.beam("oak", (*a, z), (*b, z), .016, hh, 0)
    # the seat: four rush panels run to the middle, dished
    z = seat
    A = [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2 - .01, z), (-w / 2, d / 2 - .01, z)]
    c = (0, 0, z - .012)
    for a, b in zip(A, A[1:] + A[:1]):
        f.face("rush", [a, b, c])
        f.face("rush", [(a[0], a[1], z - .035), (b[0], b[1], z - .035), (b[0], b[1], z), (a[0], a[1], z)])
    f.face("rush", [(x, y, z - .035) for x, y, _ in A][::-1])
    f.hit(0, 0, seat / 2, w, d, seat)
    f.hit(0, d / 2 + .02, (seat + h) / 2, w, .06, h - seat)


def staves(f, m, rows, n, inner=.022):
    """A coopered body: flat staves with a fine joint between them, `rows` [(z, r)] up it."""
    for k in range(n):
        a0, a1 = tau * k / n, tau * (k + 1) / n
        w = 1 + .006 * sin(5.7 * k)
        prev = None
        for z, r in rows:
            row = [(w * r * cos(a0), w * r * sin(a0), z), (w * r * cos(a1), w * r * sin(a1), z)]
            if prev:
                f.face(m, [prev[0], prev[1], row[1], row[0]], (.13 * k % 1, .37 * k % 1))
            prev = row
    z1, r1 = rows[-1]
    for k in range(n):       # the staves' ends, and the inside down from them
        a0, a1 = tau * k / n, tau * (k + 1) / n
        o = [(r1 * cos(a), r1 * sin(a), z1) for a in (a0, a1)]
        i = [((r1 - inner) * cos(a), (r1 - inner) * sin(a), z1) for a in (a0, a1)]
        f.face(m, [o[0], o[1], i[1], i[0]])
        f.face(m, [i[0], i[1], (i[1][0], i[1][1], .02 if inner < .02 else z1 - .035), (i[0][0], i[0][1], .02 if inner < .02 else z1 - .035)])


def girth(f, m, z, r, n, h=.034, t=.005, lean=0.0):
    """An iron hoop driven on."""
    f.loft(m, [ring(r - .004, r - .004, z - h / 2, n), ring(r + t, r + t, z - h / 2, n), ring(r + t + lean, r + t + lean, z + h / 2, n),
               ring(r - .004, r - .004, z + h / 2, n)], cap=False)


@piece("a coopered barrel, iron hooped, its head on", kind="barrel", store=dict(sig="CONT", copy="Skyrim.esm:000845", name="Barrel"))
def oak_barrel(f, h=.98, r=.27, belly=.345):
    n = 12 if f.lod else 18
    rows = [(0, r), (h * .22, r + (belly - r) * .74), (h * .5, belly), (h * .78, r + (belly - r) * .74), (h, r)]
    staves(f, "oak", rows, n)
    for z, k, le in ((.05, .16, .006), (h * .30, .84, .004), (h * .70, .84, -.004), (h - .05, .16, -.006)):
        girth(f, "iron", z, r + (belly - r) * k + .004, n, lean=le)
    f.loft("oak", [ring(r - .02, r - .02, h - .034, n), ring(r - .022, r - .022, h - .030, n)])
    f.hit(0, 0, h / 2, 1.75 * belly, 1.75 * belly, h)


@piece("a wooden pail with two standing staves and a rope", kind="ware")
def oak_pail(f, h=.27, r=.135):
    n = 9 if f.lod else 14
    staves(f, "oak", [(0, r), (h, r + .028)], n, .016)
    f.loft("oak", [ring(r - .012, r - .012, .02, n), ring(r - .013, r - .013, .024, n)])
    for z in (.05, h - .06):
        girth(f, "iron", z, r + .028 * z / h + .003, n, h=.026, t=.004, lean=.002)
    for s in (-1, 1):
        f.box("oak", s * (r + .02), 0, h + .03, .018, .085, .10, .006)
    strap(f, "cord", bow(-r - .02, r + .02, h + .05, .15), .008, 5)


@piece("a low cupboard, two doors, a worn top to stand things on", kind="cupboard")
def low_cupboard(f, w=1.05, d=.46, h=.88):
    f.box("oak", 0, 0, h / 2 - .01, w - .05, d - .03, h - .06, .006, True)
    f.box("oak", 0, -.008, h - .02, w + .02, d + .03, .042, .010, True)
    for i in (-1, 1):
        for j in (-1, 1):
            f.box("oak", i * (w / 2 - .035), j * (d / 2 - .035), h / 2 - .02, .062, .062, h - .042, .007)
        x = i * (w - .13) / 4
        ww = (w - .13) / 2 - .012
        for j in (-1, 1):
            f.box("oak", x + j * (ww - .06) / 2, -d / 2 + .006, .44, .06, .020, .64, .004)
            f.box("oak", x, -d / 2 + .006, .44 + j * .29, ww - .12, .020, .06, .004)
        f.turn("iron", i * .045, -d / 2 - .014, [(.45, .010), (.465, .015), (.485, .007)], 8)


@piece("split logs stacked against a wall", kind="fuel")
def split_logs(f, w=1.0, d=.42, rows=5):
    n = 8
    r = w / n * .5
    for j in range(rows):
        m = n - (j % 2) - (2 if j == rows - 1 else 0)
        for k in range(m):
            q = 3.7 * k + 1.9 * j
            x = -w / 2 + r + (k + .5 * (j % 2) + (1 if j == rows - 1 else 0)) * w / n + .006 * sin(q)
            z = r * .92 + j * r * 1.62
            rr = r * (1.0 + .06 * sin(2 * q))
            sides = 5
            prof = [(rr * (1 + .10 * sin(9 * i + q)) * cos(q + tau * i / sides), rr * .98 * sin(q + tau * i / sides)) for i in range(sides)]
            L = d * (.90 + .09 * sin(5 * q))
            A = [(x + px, -L / 2 + .012 * sin(q), z + pz) for px, pz in prof]
            B = [(x + px, L / 2 + .012 * sin(q), z + pz) for px, pz in prof]
            for i in range(sides):
                f.face("cedar" if i % 3 else "greyoak", [A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]], (q % 1, .3 * k))
            f.face("endgrain", A[::-1], (q % 1, (q * .7) % 1))
            f.face("endgrain", B, (q % 1, (q * .7) % 1))
    f.hit(0, 0, rows * r * .8, w, d, rows * r * 1.6)


@piece("a candle lantern hung on its chain", kind="hung", hung=True, light=True)
def hung_lantern(f):
    from light_stock import lantern
    with f.at(z=-.76):
        lantern(f)
    strap(f, "iron", [(0, 0, 0), (0, 0, -.18)], .006, 5)
    for k in range(2):
        with f.at(0, 0, -.045 - .062 * k, 90 * (k % 2)):
            strap(f, "iron", [(.016 * cos(tau * i / 6), 0, .036 * sin(tau * i / 6)) for i in range(7)], .005, 4)


@piece("a ladle and a skimmer hung from one hook", kind="hung", hung=True)
def hung_ladles(f):
    strap(f, "iron", [(0, 0, 0), (.016, .003, -.03), (.002, .001, -.06), (-.016, .004, -.03)], .005, 5)
    for x, L in ((-.045, .44), (.05, .38)):
        f.beam("iron", (x * .3, 0, -.05), (x, .004, -L), .014, .006, 0)
        with f.at(x, -.02, -L - .03, 0, axes=tilt(70)):
            vessel(f, "iron", [(-.02, .018), (-.008, .045), (.012, .056), (.012, .050), (-.006, .036)], 12, soft=False)


@piece("flour spilt and trodden on a floor", kind="spill", flat=True)
def flour_drift(f):
    for k in range(64):
        q = f.r.random()
        a, R = tau * f.r.random(), .52 * q ** .7
        r = (.055 * (1 - q) ** 1.5 + .006) * (.5 + f.r.random())
        x, y = 1.25 * R * cos(a), .8 * R * sin(a)
        n = 7 if r > .02 else 4
        f.face("ivory", [(x + r * (1 + .3 * sin(2.3 * i + k)) * cos(tau * i / n), y + r * (1 + .3 * cos(1.9 * i + k)) * sin(tau * i / n), .0022 + .0008 * (k % 3))
                         for i in range(n)], (f.r.random(), f.r.random()))


@piece("a small clay cup", kind="ware")
def clay_cup(f, m="fired"):
    vessel(f, m, [(0, .026), (.006, .030), (.04, .038), (.075, .041), (.078, .040), (.077, .034), (.04, .031), (.012, .022)], 12)


@piece("a tall narrow bottle, glazed", kind="ware")
def glazed_bottle(f):
    vessel(f, "glaze", [(0, .046), (.010, .052), (.10, .060), (.17, .046), (.21, .020), (.27, .018), (.285, .025), (.292, .024), (.29, .015), (.26, .012)], 14)


@piece("a small pot tied down with cloth", kind="ware")
def tied_pot(f):
    vessel(f, "fired", [(0, .048), (.010, .055), (.05, .070), (.095, .066), (.115, .052), (.125, .056)], 14)
    rows = []
    for r, z in ((.070, .088), (.058, .108), (.060, .130), (.030, .139)):
        e = [r * (1 + (.12 * sin(5 * tau * i / 15) if r > .06 else 0)) for i in range(15)]
        rows.append([(e[i] * cos(tau * i / 15), e[i] * sin(tau * i / 15), z) for i in range(15)])
    f.loft("ivory", rows)
    q = ring(.0585, .0585, .110, 12)
    strap(f, "cord", [*q, q[0]], .005, 4)


@piece("a wooden scoop", kind="ware")
def scoop(f):
    with f.at(-.20, 0, .032, 0, axes=lie()):
        f.turn("cedar", 0, 0, [(0, .010), (.01, .014), (.12, .011), (.15, .013)], 8)
    rows = []
    for x, r in ((-.055, .018), (-.02, .036), (.05, .040), (.11, .036)):
        o = [(x, -r * cos(pi * i / 6), .036 - .034 * (r / .04) * sin(pi * i / 6)) for i in range(7)]
        rows.append([*o, *[(p[0], p[1] * .84, p[2] + .006) for p in reversed(o)]])
    f.loft("cedar", rows, (.2, .2))


def register(lib: dict) -> dict:
    for name, p in PIECES.items():
        lib[name] = p["make"]
    return lib


# ---- the reed lodges' own ----
@piece("a narrow bed of lashed poles, a woven deck and a rush mattress, a red cloth folded at its foot", kind="bed",
       sig="FURN", copy="Skyrim.esm:030091", name="Bed", markers=[(0.0, -11.1827, 37.0931, 0.0, 2, 12)],
       why="the held rustic Argonian bed is 1.48 m wide and stood across both sleeping places of a lodge, which are 0.84 m")
def reed_pallet(f, w=.80, d=2.0, deck=.36, top=.52, cloth="madder"):
    for i in (-1, 1):
        x = i * (w / 2 - .035)
        for y, h in ((-d / 2 + .06, deck + .14), (d / 2 - .06, deck + .52)):
            f.beam("oak", (x, y, 0), (x * .99, y, h), .064, .060, 0, rounds=7)
            if not f.lod:       # the lashing where the side pole crosses the post
                for k in range(3):
                    z = deck - .045 + .028 * k
                    strap(f, "cord", [(x + .040 * cos(a), y + .040 * sin(a), z + .004 * sin(2 * a)) for a in
                                      [tau * n / 8 for n in range(9)]], .010, 5)
        f.beam("oak", (x, -d / 2, deck - .02), (x, d / 2, deck - .01), .050, .046, 0, rounds=7)
    for y, z in ((-d / 2 + .06, deck - .06), (d / 2 - .06, deck - .06), (d / 2 - .06, deck + .30), (d / 2 - .06, deck + .47)):
        f.beam("oak", (-w / 2 + .02, y, z), (w / 2 - .02, y, z), .040, .038, 0, rounds=6)
    # the head's woven panel, and the deck
    for m, box in (("wicker", (-w / 2 + .07, d / 2 - .068, deck - .02, w - .14, .016, .31)),
                   ("wicker", (-w / 2 + .05, -d / 2 + .05, deck, w - .10, d - .10, .022))):
        x, y, z, a, b, c = box
        f.loft(m, [[(x, y, z), (x + a, y, z), (x + a, y + b, z), (x, y + b, z)],
                   [(x, y, z + c), (x + a, y, z + c), (x + a, y + b, z + c), (x, y + b, z + c)]])
    # the mattress: a stuffed mat, rounded at its edges and hollowed where a person lies
    a, b = w / 2 - .045, d / 2 - .075
    n = 9 if not f.lod else 4
    rows = []
    for k in range(n):
        y = -b + 2 * b * k / (n - 1)
        end = min(1.0, .55 + 3.2 * min(k, n - 1 - k) / (n - 1))
        crown = top - .012 * sin(pi * k / (n - 1)) if 0 < k < n - 1 else top - .035
        g = a * (.96 + .04 * end)
        rows.append([(-g, y, deck + .024), (g, y, deck + .024), (g + .006, y, deck + .08), (g - .03, y, crown - .006),
                     (g * .4, y, crown), (-g * .4, y, crown), (-g + .03, y, crown - .006), (-g - .006, y, deck + .08)])
    f.loft("rush", rows, wrap=True)
    with f.at(-.24, b - .13, top + .045, 0, axes=lie()):       # a rolled mat for the head
        thrown(f, "rush", [ring(r, r, z, 12) for z, r in ((0, .01), (.004, .055), (.03, .066), (.45, .066), (.476, .055), (.48, .01))],
               2 * pi * .066)
    # the cloth, folded twice across the foot and hanging a little over both sides
    y0, y1 = -b + .10, -b + .56
    for lift, g in ((.012, 0), (.027, .02)):
        z = top + lift
        f.loft(cloth, [[(x, y0 + g, zz - .010), (x, y1 - g, zz - .010), (x, y1 - g, zz), (x, y0 + g, zz)] for x, zz in
                          ((-a - .035, z - .13), (-a - .022, z - .035), (-a + .02, z), (0, z - .004), (a - .02, z), (a + .022, z - .035),
                           (a + .035, z - .12))], wrap=True)
    f.hit(0, 0, top / 2, w, d, top)
    f.hit(0, d / 2 - .06, (top + deck + .5) / 2, w, .07, deck + .5 - top)


@piece("the same narrow bed with a cloth never dyed, for a house with no money for red", kind="bed",
       sig="FURN", copy="Skyrim.esm:030091", name="Bed", markers=[(0.0, -11.1827, 37.0931, 0.0, 2, 12)],
       why="as the reed pallet; dyed cloth over the bed of a household that lives on coins read as wealth")
def reed_pallet_plain(f):
    reed_pallet(f, cloth="ivory")


@piece("a coil of mooring line laid down flat, its end tucked across it", kind="ware",
       why="no coil of rope is held: the search gave hanging ropes, a hangman's trigger and a grappling hook")
def rope_coil(f, r=.21):
    n = 14 if not f.lod else 8
    for layer, turns in enumerate((3, 3, 2)):
        for k in range(turns):
            rr = r - .036 * k - .010 * (layer % 2)
            z = .019 + .034 * layer
            strap(f, "cord", [(rr * cos(a) * (1 + .03 * sin(3 * a + layer)), rr * sin(a), z + .004 * sin(2 * a + k)) for a in
                              [tau * i / n + .6 * layer for i in range(n + 1)]], .018, 6)
    strap(f, "cord", curve([(r + .02, -.05, .018), (r - .01, -.02, .10), (r - .07, .02, .124), (r - .13, .05, .10), (r - .15, .06, .05)], 2), .017, 6)


def _cord(cm):
    def make(f, h=cm / 100):
        strap(f, "cord", [(0, 0, 0), (.003, .002, h * .5), (0, 0, h)], .0075, 5)
        for z in (.02, h - .02):        # tied at the thing's own eye and round the beam
            strap(f, "cord", [(.013 * cos(a), .013 * sin(a), z + .004 * sin(2 * a)) for a in [tau * i / 6 for i in range(7)]], .007, 4)
    make.__name__ = f"cord_{cm}"
    return make


CORDS = tuple(range(25, 401, 25))      # what a lantern or a bunch hangs on where the roof is high: placing/proposal.py takes one
for _cm in CORDS:
    piece(f"a plain hanging cord, {_cm} cm", kind="ware",
          why="the held lanterns hang on chains of one length each, made for one ceiling, and a high roof leaves them out of reach")(_cord(_cm))


from . import market  # noqa: E402,F401  (its pieces register themselves)
