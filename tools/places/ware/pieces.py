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
    pegs = (-.255, .135, w / 2 - .11)       # a peg to each thing, as far apart as the things are wide: none hangs through its neighbour
    for x in pegs:
        f.beam("oak", (x, -.01, top), (x, -.10, top + .02), .022, .022, 0, rounds=7)
    for x0, m, shape in ((pegs[0], "madder", ((.015, .03, .006), (-.07, .095, .02), (-.22, .15, .03), (-.60, .20, .05), (-1.10, .245, .065))),
                         (pegs[1], "ivory", ((.015, .03, .006), (-.06, .085, .012), (-.16, .135, .03), (-.42, .125, .042), (-.74, .13, .048)))):
        rows = [[(x0 + u * half, -.062 - fold * sin(u * 9.0 + j * .4) - .010 * j, top + dz - .02 * (1 - u * u) * (j == 4))
                 for u in (-1 + k / 7 for k in range(15))] for j, (dz, half, fold) in enumerate(shape)]
        cloth(f, m, rows, .008)
    x1 = pegs[2]
    strap(f, "smoked", [(x1 - .06, -.07, top - .50), (x1 - .02, -.09, top - .10), (x1, -.09, top + .02), (x1 + .02, -.09, top - .10), (x1 + .06, -.07, top - .50)], .007, 5)
    f.box("smoked", x1, -.06, top - .60, .20, .075, .20, .022)
    f.box("smoked", x1, -.101, top - .56, .205, .012, .13, .005)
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
       markers=[(0.0, 0.0, 34.0033, pi, 1, 13)])      # its back is at +y: whoever sits in it looks along -y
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
                f.face("cedar" if i % 3 else "greyoak", [A[i], B[i], B[(i + 1) % sides], A[(i + 1) % sides]], (q % 1, .3 * k))
            f.face("endgrain", A, (q % 1, (q * .7) % 1))
            f.face("endgrain", B[::-1], (q % 1, (q * .7) % 1))
    f.hit(0, 0, rows * r * .8, w, d, rows * r * 1.6)


def _tied_mouth(f, z, r, cloth_="rush", n=16):
    """A jar's mouth closed: a cloth drawn over it and tied under its lip."""
    f.loft(cloth_, [ring(r * 1.10, r * 1.10, z - .055, n), ring(r * 1.05, r * 1.05, z - .012, n), ring(r * .96, r * .96, z + .010, n), ring(r * .4, r * .4, z + .020, n)], cap=False)
    f.face(cloth_, ring(r * .4, r * .4, z + .020, n))
    strap(f, "cord", [(r * 1.09 * cos(tau * i / 12), r * 1.09 * sin(tau * i / 12), z - .034) for i in range(13)], .008, 5)


@piece("a tall clay jar for oil, sap or water, its mouth tied shut", kind="store",
       why="the held tall jars are polished pale stone and read as steel in stills")
def oil_jar(f):
    vessel(f, "fired", [(0, .115), (.02, .128), (.25, .200), (.52, .248), (.74, .236), (.90, .172), (.97, .128), (1.0, .136), (1.02, .146), (1.02, .124), (.96, .110), (.88, .150)], 24)
    for z, r in ((.60, .252), (.80, .222)):
        f.loft("smoked", [ring(r - .004, r - .004, z - .020, 24), ring(r + .006, r + .006, z, 24), ring(r - .008, r - .008, z + .020, 24)], cap=False)
    _tied_mouth(f, 1.02, .140)
    f.hit(0, 0, .51, .40, .40, 1.02)


@piece("a tall dark jar with two small ears, open at the mouth", kind="store", why="no two jars of a row are one shape")
def oil_jar_dark(f):
    vessel(f, "smoked", [(0, .125), (.02, .136), (.20, .190), (.44, .236), (.62, .232), (.76, .170), (.83, .112), (.88, .108), (.92, .128), (.92, .108), (.88, .092), (.78, .140)], 24)
    for s in (-1, 1):
        strap(f, "smoked", [(s * .104, 0, .865), (s * .165, 0, .850), (s * .190, 0, .790), (s * .176, 0, .735)], .014, 6)
    f.hit(0, 0, .46, .40, .40, .92)


@piece("a slim clay jar banded with white slip, stoppered", kind="store", why="no two jars of a row are one shape")
def oil_jar_banded(f):
    vessel(f, "fired", [(0, .100), (.02, .112), (.22, .168), (.48, .206), (.66, .188), (.80, .122), (.86, .092), (.89, .104), (.89, .086), (.84, .080)], 22)
    for z, r in ((.44, .204), (.50, .206), (.62, .196)):
        f.loft("plaster", [ring(r - .006, r - .006, z - .014, 22), ring(r + .003, r + .003, z, 22), ring(r - .008, r - .008, z + .014, 22)], cap=False)
    f.turn("cedar", 0, 0, [(.870, .084), (.900, .092), (.925, .086), (.930, .010)], 12)
    f.hit(0, 0, .46, .36, .36, .92)


@piece("a broad clay jar for dry stores, a wooden lid on it", kind="store", store=dict(sig="CONT", copy="Skyrim.esm:0BF144", name="Jar"),
       why="the held wide jars are polished pale stone and read as steel in stills")
def store_jar(f):
    vessel(f, "fired", [(0, .150), (.02, .165), (.18, .232), (.34, .246), (.46, .206), (.51, .168), (.535, .178), (.55, .182), (.55, .160), (.50, .150)], 22)
    f.turn("cedar", 0, 0, [(.546, .184), (.560, .190), (.576, .186), (.582, .050), (.600, .030), (.618, .036), (.626, .014)], 14)
    f.hit(0, 0, .30, .40, .40, .60)


@piece("a round-bellied dark jar, a clay dish turned over its mouth", kind="store", store=dict(sig="CONT", copy="Skyrim.esm:0BF144", name="Jar"), why="no two jars of a row are one shape")
def store_jar_dark(f):
    vessel(f, "smoked", [(0, .130), (.02, .142), (.14, .214), (.27, .238), (.38, .200), (.43, .150), (.45, .158), (.46, .160), (.46, .140), (.42, .134)], 22)
    vessel(f, "fired", [(.455, .172), (.462, .176), (.492, .110), (.505, .052), (.516, .050)], 18, soft=False)
    f.hit(0, 0, .26, .40, .40, .51)


@piece("beads of tree resin strung on a cord to dry, three strings from one loop", kind="hung", hung=True,
       why="nothing held is resin or amber on a string; a sap seller's drying stock")
def resin_string(f):
    for j, (x, y, L) in enumerate(((-.075, .0, .62), (.0, -.03, .74), (.075, .01, .55))):
        strap(f, "cord", [(0, 0, 0), (x * .7, y * .7, -.10), (x, y, -.22), (x, y, -L)], .005, 4)
        k, z = 0, -.20
        while z > -L:
            r = .017 + .012 * f.r.random()
            n = 5 if f.lod else 7
            a = f.r.random() * tau
            rings_ = [[(x + q * r * cos(a + tau * i / n), y + q * r * sin(a + tau * i / n), z + h * r) for i in range(n)] for h, q in ((-1.1, .35), (-.3, 1.0), (.5, .9), (1.2, .3))]
            f.loft("amber", rings_)
            z -= r * 2.5 + .010
            k += 1


@piece("split firewood, a short stack for a small hearth", kind="store")
def split_logs_short(f):
    split_logs(f, .62, .36, 4)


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


def stuffed(f, m, a, b, deck, top):
    """A stuffed mattress 2a wide and 2b long: rounded at its edges and hollowed where a person lies."""
    n = 9 if not f.lod else 4
    rows = []
    for k in range(n):
        y = -b + 2 * b * k / (n - 1)
        end = min(1.0, .55 + 3.2 * min(k, n - 1 - k) / (n - 1))
        crown = top - .012 * sin(pi * k / (n - 1)) if 0 < k < n - 1 else top - .035
        g = a * (.96 + .04 * end)
        rows.append([(-g, y, deck + .024), (g, y, deck + .024), (g + .006, y, deck + .08), (g - .03, y, crown - .006),
                     (g * .4, y, crown), (-g * .4, y, crown), (-g + .03, y, crown - .006), (-g - .006, y, deck + .08)])
    f.loft(m, rows, wrap=True)


# ---- the reed lodges' own ----
def pole(f, m, pts, r, sides=7, end=.03):
    """A peeled pole a little crooked, its two ends cut and eased: rings about a soft line, one chart round it."""
    import numpy as np
    P = np.asarray(curve(pts, 2 if len(pts) > 3 and not f.lod else 1), float)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.cross(d, (0, 0, 1.0) if abs(d[:, 2]).mean() < .8 else (1.0, 0, 0))
    side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, d)
    n = max(5, sides - 3) if f.lod else sides
    turn = [tau * i / n for i in range(n)]
    rings = [[p + (cos(t) * u + sin(t) * v) * r * k * (1 + .06 * sin(2 * t + 9 * i)) for t in turn]
             for i, (p, u, v, k) in enumerate(zip(P, side, up, [.80, *[1.0] * (len(P) - 2), .80]))]
    if not f.lod:      # the cut's eased edge
        for i, j in ((0, 1), (-1, -2)):
            q = P[i] + (P[j] - P[i]) * min(.012 / np.linalg.norm(P[j] - P[i]), .3)
            rings.insert(1 if i == 0 else len(rings) - 1, [q + (cos(t) * side[i] + sin(t) * up[i]) * r for t in turn])
    thrown(f, m, rings, tau * r)


def lashed(f, at, r, along, turns=4, m="cord", t=.0055):
    """Split cane wound round a joint, crossing over itself once."""
    import numpy as np
    if f.lod:
        return
    a = np.asarray(along, float) / np.linalg.norm(along)
    u = np.cross(a, (0, 0, 1.0) if abs(a[2]) < .8 else (1.0, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    c = np.asarray(at, float)
    k = 6 * turns
    strap(f, m, [tuple(c + (cos(tau * i / 6) * u + sin(tau * i / 6) * v) * (r + t * .6) + a * (i / k - .5) * t * 2.2 * turns) for i in range(k + 1)], t, 3)


class Tick:
    """A stuffed sack: a coarse tick filled with rushes, tied through in a few places and sunk where people lie."""

    def __init__(self, a, b, z0, z1, y=0.0, ties=(), sag=.034):
        self.a, self.b, self.z0, self.z1, self.y, self.ties, self.sag = a, b, z0, z1, y, ties, sag

    def top(self, x, y):
        u, v = min(1.0, abs(x) / self.a), min(1.0, abs(y - self.y) / self.b)
        z = self.z1 - .030 * u ** 3 - .022 * u ** 9 - .040 * v ** 12
        z -= self.sag * max(0.0, 1 - (x / (self.a * .8)) ** 2) * max(0.0, 1 - (v * .95) ** 4)
        z += .005 * sin(9 * x + 2.2 * y) * sin(6.3 * y + 1.0)
        for tx, ty in self.ties:
            z -= .036 * 2.718 ** (-((x - tx) ** 2 + (y - ty) ** 2) / .0042)
            z -= .012 * 2.718 ** (-((y - ty) / .030) ** 2) * max(0.0, 1 - abs(x - tx) / .16)      # the crease the tie pulls
        return z

    def make(self, f, m, nx=10, ny=19):
        if f.lod:
            nx, ny = 4, 6
        a, b, y0 = self.a, self.b, self.y
        xs = [-a + 2 * a * i / nx for i in range(nx + 1)]
        ys = [y0 - b + 2 * b * j / ny for j in range(ny + 1)]
        def round_(x, y):       # the corners are not square
            c = .05
            dx, dy = max(0.0, abs(x) - (a - c)), max(0.0, abs(y - y0) - (b - c))
            h = hypot(dx, dy)
            if dx and dy and h > 0:
                k = max(dx, dy) / h
                return (x - (1 - k) * dx * (1 if x > 0 else -1), y - (1 - k) * dy * (1 if y > y0 else -1))
            return x, y
        P = [[(*round_(x, y), self.top(x, y)) for y in ys] for x in xs]
        for i in range(nx):
            for j in range(ny):
                f.face(m, [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]], uv=[(xs[a_], ys[b_]) for a_, b_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
        rim = [P[i][0] for i in range(nx)] + [P[nx][j] for j in range(ny)] + [P[i][ny] for i in range(nx, 0, -1)] + [P[0][j] for j in range(ny, 0, -1)]
        def out(p, by, z):
            x, y, _ = p
            dx, dy = x / a, (y - y0) / b
            w = max(abs(dx), abs(dy))
            return (x + by * (dx if abs(dx) > .9 * w else 0), y + by * (dy if abs(dy) > .9 * w else 0), z)
        wave = [.004 * sin(1.7 * k) + .003 * sin(.6 * k) for k in range(len(rim))]
        # its side is a bag's: it leaves the top in a round shoulder, swells between the ties and draws in to the cords it lies on
        belt = [rim, [out(p, .013 + w, p[2] - .012) for p, w in zip(rim, wave)], [out(p, .022 + 1.5 * w, p[2] - .036) for p, w in zip(rim, wave)],
                [out(p, .024 + 2 * w, p[2] * .42 + self.z0 * .58) for p, w in zip(rim, wave)], [out(p, .002, self.z0 + .008) for p in rim]] if not f.lod else [rim, [out(p, .018, (p[2] + self.z0) / 2) for p in rim], [out(p, .004, self.z0 + .012) for p in rim]]
        n = len(rim)
        for r0, r1 in zip(belt[1:], belt):
            for k in range(n):
                q = (k + 1) % n
                f.face(m, [r0[k], r0[q], r1[q], r1[k]], uv=[(k * .07, r0[k][2]), (k * .07 + .07, r0[k][2]), (k * .07 + .07, r1[k][2]), (k * .07, r1[k][2])])
        f.face(m, belt[-1][::-1])
        if not f.lod:           # the knots of the ties
            for x, y in self.ties:
                z = self.top(x, y)
                q = [(x + .011 * cos(tau * k / 5), y + .011 * sin(tau * k / 5), z - .002) for k in range(5)]
                for k in range(5):
                    f.face("cord", [q[k], q[(k + 1) % 5], (x, y, z + .007)])


def stuffed_pillow(f, m, w, d, h, at, turn=.05):
    """A stuffed bag of two sheets sewn at the edge, its corners drawn out, dented where a head has lain."""
    nx, ny = (10, 6) if not f.lod else (4, 3)
    c, s = cos(turn), sin(turn)
    def put(i, j, face):
        u, v = 2 * i / nx - 1, 2 * j / ny - 1
        pin = 1 - .085 * (1 - (u * u if abs(v) > abs(u) else v * v))      # the sides draw in between the corners
        full = (max(0.0, 1 - u ** 4) * max(0.0, 1 - v ** 4)) ** .5
        z = h * .62 * full - .034 * 2.718 ** (-(((u - .1) / .42) ** 2 + ((v + .05) / .55) ** 2)) + .005 * sin(7 * u + 3 * v) * full if face else -h * .26 * full
        x, y = u * w / 2 * pin, v * d / 2 * pin
        return at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + h * .28 + z - .030 * (1 - (1 - u ** 4) * (1 - v ** 4)) + .02 * max(0, v)
    for face in (1, 0):
        for i in range(nx):
            for j in range(ny):
                q = [put(i, j, face), put(i + 1, j, face), put(i + 1, j + 1, face), put(i, j + 1, face)]
                uv = [(a_ * w / nx, b_ * d / ny) for a_, b_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                f.face(m, q if face else q[::-1], uv=uv if face else uv[::-1])
    if not f.lod:
        rim = [put(i, 0, 1) for i in range(0, nx, 2)] + [put(nx, j, 1) for j in range(0, ny, 2)] + [put(i, ny, 1) for i in range(nx, 0, -2)] + [put(0, j, 1) for j in range(ny, 0, -2)]
        strap(f, m, [*rim, rim[0]], .0045, 3)


def thrown_blanket(f, m, mark, bed, y0, y1, rail, falls=(.20, .30), lift=.019):
    """A woven blanket thrown across the bed: it lies on the mattress as that lies, breaks over its two edges and hangs in
    uneven folds; a double line and steps of a second yarn run round it, and its upper edge is turned back once."""
    import numpy as np
    a = bed.a
    over = [-1.0, -.82, -.6, -.38, -.13, .12, .36, .6, .82, 1.0] if not f.lod else [-1.0, -.4, .4, 1.0]
    drop = [1.0, .93, .86, .60, .32, .10] if not f.lod else [1.0, .3]
    rows = [0, .035, .07, .13, .20, .28, .36, .44, .52, .60, .68, .76, .84, .92, 1.0] if not f.lod else [0, .5, 1.0]
    def line(v, up=0.0):
        y = y0 + (y1 - y0) * v
        out = []
        for i in (-1, 1):
            fall = falls[(i + 1) // 2] * (1 + .13 * sin(4.2 * v + 1.3 * i) + .05 * sin(13 * v))
            side = []
            for q in drop:
                fold = (.020 * sin(19 * v + 2 * i) + .008 * sin(33 * v + i)) * q ** .7
                side.append((i * (rail + .010 + up * .3 + max(fold, -.004 * q) + .006 * (1 - q)), y + .016 * sin(5 * v + i) * q, bed.top(i * a, y) + lift + up - .012 - fall * q))
            out.append(side)
        mid = []
        for u in over:
            x = u * (a + .004)
            crease = .021 * max(0.0, sin(8 * v + 3.4 * u + 1.3 * sin(4 * u))) ** 3 + .014 * max(0.0, sin(12 * v - 4.4 * u + 2)) ** 4
            crease *= max(.2, min(1.0, (.80 - v) / .12))         # under the turned back edge, and on it, the cloth is pressed flat
            mid.append((x, y + .02 * sin(2.4 * u + 1) * (v - .5), bed.top(max(-a * .97, min(a * .97, x)), y) + lift + up + crease))
        return np.array(out[0] + mid + out[1][::-1])
    G = [line(v) for v in rows]
    w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[len(G) // 2], axis=0), axis=1))]
    n = len(w)
    def dye(i, j):
        return mark if not f.lod and (i in (1, n - 3) and j > 0 or j == 1 and 0 < i < n - 2) else m
    for j in range(len(rows) - 1):
        for i in range(n - 1):
            uv = np.array([[w[i], rows[j]], [w[i + 1], rows[j]], [w[i + 1], rows[j + 1]], [w[i], rows[j + 1]]]) * (1, y1 - y0)
            q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]
            f.face(dye(i, j), q, uv=uv)
            hung = i < len(drop) or i >= n - 1 - len(drop)
            if hung and not f.lod:                 # its other side is seen where it hangs
                back = [p - np.array([.007 * (1 if p[0] > 0 else -1), 0, 0]) for p in q]
                f.face(m, back[::-1], uv=uv[::-1])
    # the upper edge turned back on itself: a soft roll, then the fold's own flap
    roll = [line(v, z) for v, z in ((.97, .004), (1.02, .012), (1.045, .026), (1.02, .040), (.95, .040), (.84, .037), (.78, .034), (.765, .014))] if not f.lod else [line(1.0, 0), line(1.02, .03), line(.76, .02)]
    for j, (p, q) in enumerate(zip(roll, roll[1:])):
        for i in range(n - 1):
            uv = np.array([[w[i], j * .06], [w[i + 1], j * .06], [w[i + 1], j * .06 + .06], [w[i], j * .06 + .06]])
            f.face(mark if j == 5 and not f.lod else m, [p[i], p[i + 1], q[i + 1], q[i]], uv=uv)


@piece("a narrow bed of peeled swamp poles lashed with cane, its head woven, a tied rush mattress in a linen tick, a dented pillow and a red blanket thrown over its foot", kind="bed",
       sig="FURN", copy="Skyrim.esm:030091", name="Bed", markers=[(0.0, 0.35, 37.0931, pi, 2, 12)],
       why="the held Argonian bed with its pillow and furs is 1.36 m wide and 2.64 long; a lodge's sleeping places are 0.84 by 2.05")
def reed_pallet(f, d=2.0, rail=.335, top=.515, cloth="madder", mark="ivory", tick="linen", wood="drift"):
    from fibre_stock import strand
    X, Y, r = .355, d / 2 - .043, .034
    for i in (-1, 1):
        for y, h in ((-Y, .52), (Y, .93)):
            pole(f, wood, [(i * X, y, 0), (i * (X + .006), y - .004, h * .35), (i * (X - .005), y + .005, h * .7), (i * X, y, h)], r)
            lashed(f, (i * X, y, rail - .002), r + .002, (0, 0, 1), 4)
            lashed(f, (i * X, y, rail - .002), r + .003, (0, .55, 1), 2)
        pole(f, wood, [(i * (X + .004), -d / 2 + .004, rail), (i * (X - .002), -.45, rail - .012), (i * (X + .005), .2, rail + .004), (i * X, d / 2 - .004, rail - .004)], .029)
    for y, z, s in ((-Y, rail - .052, 1), (Y, rail - .052, -1)):
        pole(f, wood, [(-X - .036, y, z), (-.12, y + .008 * s, z - .014), (.15, y - .006, z + .006), (X + .036, y, z - .004)], .024)
    if not f.lod:                                   # cane drawn side to side under the mattress
        for k in range(9):
            y = -.80 + .2 * k
            strap(f, "cord", [(-X, y, rail + .026), (0, y + .02, rail + .008), (X, y, rail + .026)], .008, 4)
    # the head: a pole bent to a low bow, canes bent over under it, reed woven through them
    pole(f, wood, [(-X, Y, .79), (-.19, Y, .845), (0, Y, .862), (.2, Y, .845), (X, Y, .79)], .021)
    n, low = 12, rail + .06
    canes = [-.30 + .60 * k / (n - 1) for k in range(n)]
    crest = lambda x: .855 - .055 * (abs(x) / X) ** 2          # noqa: E731
    for x0, x1 in zip(canes[::2], canes[1::2]):
        if f.lod:
            continue
        x = (x0 + x1) / 2
        z = crest(x) - .024
        strand(f, [(x0, Y, low - .05), (x0, Y, z - .09), (x0 + .012, Y, z - .03), (x, Y, z), (x1 - .012, Y, z - .03), (x1, Y, z - .09), (x1, Y, low - .05)], .0075, mat="cord", sides=5)
        lashed(f, (x, Y, crest(x)), .021, (1, 0, 0), 2)
    if f.lod:
        f.box("wicker", 0, Y, low + .13, .66, .02, .27, 0)
    else:
        for k in range(9):
            z, ph = low - .012 + .0325 * k, k % 2
            edge = X - .004
            pts = [(-edge, Y + (.012 if ph else -.012), z)] + [(x, Y + (.0125 if (j + ph) % 2 else -.0125), z + .002 * sin(3 * j + k)) for j, x in enumerate(canes)] + [(edge, Y + (.012 if (n + ph) % 2 else -.012), z)]
            for i in range(len(pts) - 1):           # a flat split reed, over one cane and under the next
                (xa, ya, za), (xb, yb, zb) = pts[i], pts[i + 1]
                for s in (-1, 1):
                    q = [(xa, ya + s * .003, za - .0115), (xb, yb + s * .003, zb - .0115), (xb, yb + s * .003, zb + .0115), (xa, ya + s * .003, za + .0115)]
                    f.face("rush", q if s < 0 else q[::-1], uv=[(-.0115 + .1 * k, xa), (-.0115 + .1 * k, xb), (.0115 + .1 * k, xb), (.0115 + .1 * k, xa)])
    ties = [(x, y) for y in (-.62, -.31, 0, .31) for x in ((-.17, .17) if round(y * 100) % 2 else (-.24, 0, .24))]
    bed = Tick(.335, .905, rail + .024, top, y=-.012, ties=ties)
    bed.make(f, tick)
    stuffed_pillow(f, tick, .56, .34, .15, (.015, .735, bed.top(.12, .735) - .004))
    thrown_blanket(f, cloth, mark, bed, -.80, -.22, .376)
    f.hit(0, 0, top / 2, .80, d, top)
    f.hit(0, Y, (top + .86) / 2, .80, .06, .86 - top)


@piece("the same bed under a blue blanket", kind="bed", sig="FURN", copy="Skyrim.esm:030091", name="Bed",
       markers=[(0.0, 0.35, 37.0931, pi, 2, 12)], why="as the reed pallet; a lodge of four beds under one cloth reads as copies")
def reed_pallet_blue(f):
    reed_pallet(f, cloth="indigo")


@piece("the same bed under a blanket of brown wool never dyed, its border pale, for a house with no money for red", kind="bed",
       sig="FURN", copy="Skyrim.esm:030091", name="Bed", markers=[(0.0, 0.35, 37.0931, pi, 2, 12)],
       why="as the reed pallet; dyed cloth over the bed of a household that lives on coins read as wealth")
def reed_pallet_plain(f):
    reed_pallet(f, cloth="fleece", mark="linen")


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


# ---- narrow beds and a small chest: what a berth under a metre wide takes ----
# the marker is 0.73 m from the pillow's middle and looks to the feet, as the game's beds have it (use.py)
BED = dict(kind="bed", sig="FURN", copy="Skyrim.esm:030091", name="Bed", markers=[(0.0, 0.49, 37.0931, pi, 2, 12)])
NARROW = "every held bed but the camp cot is 1.48 m wide and 2.54 long; the berths of the Imperial houses are 0.86 by 2.05 and the cot is 2.18 long"


@piece("a narrow bed of oak boards on four posts, a straw mattress, a pillow and a grey wool blanket", why=NARROW, **BED)
def narrow_bed(f, w=.82, d=2.0, rail=.27, deck=.34, top=.50, head=.80, foot=.56, wool="patina", tick="ivory", fine=0):
    p = .066
    for e, h in ((-1, foot), (1, head)):
        y = e * (d / 2 - p / 2)
        for i in (-1, 1):
            x = i * (w - p) / 2
            f.box("oak", x, y, h / 2, p, p, h, .008)
            if fine:                               # a turned knob on a neck
                f.turn("oak", x, y, [(h - .002, .020), (h + .012, .018), (h + .026, .030), (h + .046, .036), (h + .066, .028), (h + .078, .010)], 10 if not f.lod else 6)
            else:                                  # the post's head cut to a blunt point
                f.loft("oak", [[(x + a * r, y + b * r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, r in ((h - .002, p / 2 - .004), (h + .022, .012))])
        rows = [z for z in (rail + .10 + .145 * k for k in range(5)) if z + .06 < h]
        for k, z in enumerate(rows):               # the end's boards, each a little out of line with the next
            f.box("oak", .002 * sin(3 * k + e), y + .004 * sin(5 * k + e), z, w - 2 * p + .02, .024, .136, .005)
        f.box("oak", 0, y, h - .035, w - 2 * p + .02, .040, .052, .010)
        if fine and e > 0:                         # a raised panel framed on the head's inner face
            f.box("oak", 0, y - .020, (rail + h) / 2 + .10, w - .30, .014, h - rail - .30, .006)
    for i in (-1, 1):
        x = i * (w - .036) / 2
        f.box("oak", x, 0, rail + .055, .034, d - 2 * p + .01, .15, .007)
        for y in (-d / 2 + p + .05, d / 2 - p - .05):  # the pegs that draw the joint tight
            f.turn("smoked", i * (w / 2 + .001) - .006, y, [(rail + .048, .001), (rail + .050, .010), (rail + .066, .010), (rail + .068, .001)], 6)
    n = 9 if not f.lod else 3
    for k in range(n):                             # slats across, gaps between them
        f.box("oak", 0, -d / 2 + .13 + (d - .26) * k / (n - 1), deck - .012, w - .08, .11, .020, .003)
    a, b = w / 2 - .042, d / 2 - .078
    stuffed(f, tick, a, b, deck - .02, top)
    # the pillow, dented where a head lies
    q = 10 if not f.lod else 5
    rows = []
    for k in range(q):
        u = k / (q - 1)
        g = (sin(pi * min(max(u, .04), .96))) ** .5
        z = top + .010
        dent = .022 * sin(pi * u) ** 4
        rows.append([(-(a - .07) + 2 * (a - .07) * u, b - .185 + y * g, z + h * g - (dent if h > .06 else 0)) for y, h in
                     ((-.135, .018), (-.10, .066), (0, .086), (.10, .070), (.135, .020), (.09, -.012), (-.09, -.012))])
    f.loft("ivory", rows, wrap=True)
    # the blanket: drawn up to the chest, turned back once, falling over both rails in uneven folds
    y0, y1 = -b + .015, b - .56
    m = 11 if not f.lod else 5
    side = lambda i, v: .15 + .035 * sin(6.1 * v + i) + .02 * sin(17 * v - i)          # noqa: E731
    for lift, u0, u1, mat, short in ((.012, y0, y1, wool, 0), (.030, y1 - .20, y1 + .015, "ivory" if fine else wool, .035)):
        rows = []
        for k in range(m if lift < .02 else 3):
            v = k / ((m if lift < .02 else 3) - 1)
            y = u0 + (u1 - u0) * v
            z = top + lift - .012 * sin(pi * (y + b) / (2 * b))
            up = [(i * x, z + dz + (.006 * sin(9 * y + 4 * x) if dz == 0 else 0)) for i, x, dz in
                  ((-1, w / 2 + .012, -side(-1, y) + short), (-1, w / 2 + .010, -.05), (-1, a - .015, 0), (-1, .17, .002), (1, .0, -.004),
                   (1, .17, .002), (1, a - .015, 0), (1, w / 2 + .010, -.05), (1, w / 2 + .012, -side(1, y) + short))]
            rows.append([(x, y, zz) for x, zz in up] + [(x * (1 - .012 / max(abs(x), .2)), y, zz - .009) for x, zz in reversed(up)])
        f.loft(mat, rows, wrap=True)
    f.hit(0, 0, top / 2, w, d, top)
    f.hit(0, d / 2 - .035, (top + head) / 2, w, .07, head - top)
    f.hit(0, -d / 2 + .035, (top + foot) / 2, w, .07, foot - top + .02)


@piece("a narrow bed of a house with money: turned knobs, a framed headboard, a red blanket with its sheet turned back", why=NARROW, **BED)
def fine_narrow_bed(f):
    narrow_bed(f, head=.98, foot=.60, wool="madder", fine=1)


@piece("a small oak chest, its lid low-domed, iron-strapped", kind="chest", store=dict(sig="CONT", copy="Skyrim.esm:09AF19", name="Chest"),
       why="the held chests are 1.4 m wide or more, but for a strongbox of 0.41; a sleeper's own chest at a bed's foot is 0.7")
def oak_chest_small(f):
    oak_chest(f, w=.70, d=.42, h=.34)


@piece("a woven wool cloth hung from an oak rod on two pegs, a border and lozenges in a second dye, a knotted fringe", kind="wall", wall=True,
       why="no held hanging under two metres high is Imperial: the small ones are the Argonian baskets, the rest are Nordic banners or temple cloths")
def wall_cloth(f, w=.62, h=.98, ground="madder", mark="ivory", other="smoked"):
    top = h + .09
    f.beam("oak", (-w / 2 - .07, 0, top), (w / 2 + .07, 0, top), .026, .026, 0, rounds=8 if not f.lod else 5)
    for i in (-1, 1):
        x = i * (w / 2 + .035)
        f.beam("oak", (x, .055, top - .02), (x, -.012, top - .012), .024, .022, 0, rounds=6)       # the peg the rod lies on
        f.box("oak", i * (w / 2 + .076), 0, top, .012, .040, .040, .006)                          # the rod's end
    nx, nz = (18, 26) if not f.lod else (6, 8)
    def at(u, v):        # the cloth falls in shallow folds that open toward its foot
        sag = .010 * sin(pi * u) * v
        return (-w / 2 + w * u + .006 * sin(5 * v + 2) * v, -.016 - .014 * v * sin(3.2 * tau * u + .8 * v) - .006 * v, top - h * v - sag)
    def dye(i, j):
        u, v = (i + .5) / nx, (j + .5) / nz
        if min(u, 1 - u) < 1.6 / nx or v < 2.1 / nz or v > 1 - 2.1 / nz:
            return other
        c = ((v - .5) * 3) % 1 - .5
        d = abs(u - .5) * 1.7 + abs(c)
        return mark if .30 < d < .44 else other if d < .15 else ground
    P = {(i, j): at(i / nx, j / nz) for i in range(nx + 1) for j in range(nz + 1)}
    back = {k: (x, y + .007, z) for k, (x, y, z) in P.items()}
    for i in range(nx):
        for j in range(nz):
            uv = (i / nx * w, j / nz * h)
            f.face(dye(i, j), [P[i, j + 1], P[i + 1, j + 1], P[i + 1, j], P[i, j]], uv)
            if not f.lod:
                f.face(ground, [back[i, j], back[i + 1, j], back[i + 1, j + 1], back[i, j + 1]], uv)
    for j in range(nz):                                # the selvedges
        for i, n in ((0, 1), (nx, 0)):
            q = [P[i, j], back[i, j], back[i, j + 1], P[i, j + 1]]
            f.face(other, q if n == 0 else q[::-1], (0, j / nz))
    strap(f, other, [(-w / 2, -.004, top + .015), (0, -.004, top + .017), (w / 2, -.004, top + .015)], .020, 4)   # the sleeve over the rod
    if not f.lod:                                      # knotted ends of the warp, in small bunches of uneven length
        for k in range(15):
            x, y, z = at((k + .5) / 15, 1)
            n = .055 + .02 * sin(7.3 * k)
            f.beam(mark if k % 3 else other, (x, y + .004, z + .004), (x + .006 * sin(5 * k), y + .002, z - n), .014, .008, 0)
    f.hit(0, -.01, h / 2 + .05, w, .03, h)


@piece("the same small wall cloth undyed, its lozenges red", kind="wall", wall=True, why="as the wall cloth; two in one street should not be one")
def wall_cloth_pale(f):
    wall_cloth(f, ground="ivory", mark="madder", other="smoked")


@piece("a red scarf wound twice round a neck the size of a child's and knotted at the front (y), its ends hanging", kind="wear",
       why="no mod or game file we hold has a scarf by itself: tried Rag01, a hanging rag, and the pirate bandanas, which are caps")
def neck_scarf(f, a=.118, b=.112):
    n = 14 if not f.lod else 8
    for k, (z, r, g) in enumerate(((-.012, .030, 1.0), (.026, .026, .95))):
        at = [(a * g * cos(tau * i / n), b * g * sin(tau * i / n), z + .010 * sin(tau * i / n + 2.1 * k)) for i in range(n + 1)]
        strap(f, "madder", at, r, 6)
    strap(f, "madder", [(-.030, b + .012, .006), (0, b + .030, -.004), (.030, b + .012, -.012)], .026, 6)
    for x, drop, w, lean in ((-.030, .215, .062, -.020), (.034, .165, .058, .026)):
        cloth(f, "madder", [[(x + lean * t + (i / 3 - .5) * w * (.72 + .28 * t), b + .022 + .010 * sin(4 * t + i) - .012 * t, -.015 - drop * t)
                             for i in range(4)] for t in (0, .33, .66, 1)])
