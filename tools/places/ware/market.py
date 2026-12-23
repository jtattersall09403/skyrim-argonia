"""What a street market is made of: roofed stalls in the city's oak and awning cloth, trays, a seller's scales.

A stall's sizes are Skyrim's own (newworld/sources/life/skyrim_markets.json): about 3 by 1.9 m, nine tenths of it under a
roof, a deep counter toward the buyer and goods hung over it. The buyer stands at -Y, the seller at +Y under the roof.
"""
from __future__ import annotations

from math import cos, pi, sin

from .pieces import basket, board, piece, ring, strap


def canopy(f, w, front, back, hem, dyes, stripes=11, sag=.07, depth=.010):
    """A striped cloth stretched from the eave `front` (y, z) up to `back` (y, z), its front end hanging `hem` in scallops."""
    import numpy as np
    from fibre_stock import skin
    k = 1 if f.lod else 3
    n = stripes * k
    run = np.hypot(back[0] - front[0], back[1] - front[1])
    line = [(front[0] - .012, front[1] - hem, -1), (front[0] - .010, front[1] - hem * .4, -.5), (*front, 0)]
    m = 2 if f.lod else 6
    line += [(front[0] + (back[0] - front[0]) * t, front[1] + (back[1] - front[1]) * t - sag * sin(pi * t), 0) for t in (i / m for i in range(1, m + 1))]
    rows, v = [], 0.0
    for i, (y, z, low) in enumerate(line):
        if i:
            v += np.hypot(y - line[i - 1][0], z - line[i - 1][1])
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        d = np.array([b[0] - a[0], b[1] - a[1]]) / np.hypot(b[0] - a[0], b[1] - a[1])
        row = []
        for j in range(n + 1):
            x = -w / 2 + w * j / n
            u = (j % k) / k
            dz = -.055 * sin(pi * u) * (low == -1) + (.012 * cos(2 * pi * j / k + i) if low == 0 and 2 < i < len(line) - 1 else 0)
            p = (x, y, z + dz)
            row.append((p, (x, y + d[1] * depth, z + dz - d[0] * depth), (x, v * 1.297 / max(run, .1))))
        rows.append(row)
    skin(f, rows, lambda i, j: dyes[(j // k) % len(dyes)])


def stall(f, dyes, w=2.36):
    front, back = -.62, .86           # the posts: before the counter, and behind the seller
    top, step = .82, 1.04             # the counter's board, and the raised one behind it
    s = .088
    x = w / 2 - s / 2
    for i in (-1, 1):
        f.box("oak", i * x, front, 1.10, s, s, 2.20, .010, True)
        f.box("oak", i * x, back, 1.31, s, s, 2.62, .010, True)
        f.beam("oak", (i * x, front - .30, 2.105), (i * x, back + .10, 2.715), .062, .070, .006)              # the rafter
        f.beam("oak", (i * x, front, 1.72), (i * x, front + .40, 2.21), .050, .050, .005)                     # its brace
        f.box("oak", i * x, .03, .47, .05, .09 + back - front - .32, .07, .006)                               # the side rail
        f.box("oak", i * (x - .006), .30, .41, .066, .066, .82, .008, True)
        f.box("oak", i * (x - .006), .30, .92, .055, .055, .20, .006)
    for y, z in ((front - .30, 2.13), (back + .10, 2.735)):
        f.beam("oak", (-w / 2 - .10, y, z), (w / 2 + .10, y, z), .058, .058, 0, rounds=8)
    f.box("oak", 0, back, 2.50, w - 2 * s, .05, .09, .006)
    # the counter: three boards, a lip that keeps the goods on it, and the step behind
    span = w - .02
    for k in range(3):
        board(f, "oak", .008 * (f.r.random() - .5), -.50 + .215 * (k + .5) - .045, top - .023, span, .211, .046)
    board(f, "oak", 0, front - .058, top - .008, span + .06, .030, .105)
    f.hit(0, -.22, top - .03, span, .70, .06)
    board(f, "oak", 0, .235, step - .019, span, .24, .038)
    board(f, "oak", 0, .118, (top + step) / 2 - .01, span - .04, .022, step - top - .035)
    f.hit(0, .235, step - .10, span, .26, .20)
    # the front, boarded to the knee, and the shelf the seller keeps his empties on
    n = 9
    for k in range(n):
        g = (w - 2 * s) / n
        f.box("oak", -(w - 2 * s) / 2 + g * (k + .5), front + .01, .45 + .008 * (f.r.random() - .5), g - .012, .022, .60, .004)
    f.box("oak", 0, front + .034, .22, w - 2 * s, .040, .07, .005)
    f.box("oak", 0, front + .034, .70, w - 2 * s, .040, .07, .005)
    f.hit(0, front, .44, w - 2 * s, .06, .66)
    board(f, "oak", 0, -.02, .24, w - 2 * s, .50, .026)
    f.hit(0, -.02, .24, w - 2 * s, .50, .03)
    # the rail over the counter, with its hooks
    f.box("oak", 0, -.10, 2.10, w - .10, .050, .070, .006)
    for i in (-1, 1):
        f.box("oak", i * x, -.10, 2.17, .055, .055, .24, .005)
    if not f.lod:
        for k in range(8):
            q = -(w - .5) / 2 + (w - .5) * k / 7
            strap(f, "iron", [(q, -.128, 2.10), (q, -.150, 2.085), (q, -.150, 2.05), (q, -.128, 2.035), (q, -.112, 2.048)], .006, 4)
    canopy(f, w + .26, (front - .335, 2.165), (back + .13, 2.775), .20, dyes)


WHY = "the kit's bare counter (RimStall) stood on both pitches of the fish court and read as two boards adrift: no roof, no cloth. " \
      "The held stalls are Nordic, or another mod's, where the owner asks for the kit's own timber"


@piece("a market stall: a deep counter with a raised step, a rail of hooks, a roof of red and straw striped cloth", kind="stall", why=WHY)
def market_stall_red(f):
    stall(f, ("madder", "straw"))


@piece("the same stall under ochre and pale cloth", kind="stall", why=WHY)
def market_stall_ochre(f):
    stall(f, ("ochre", "ivory"))


@piece("a shallow woven tray bedded with green leaves, for fish", kind="basket",
       why="the held trays are silver, or a baker's; a fish seller's is shallow and lined with leaves to keep the catch wet")
def leaf_tray(f, a=.30, b=.21, h=.075):
    basket(f, a, b, h, 1.10, .75, n=20)
    for k in range(4 if f.lod else 26):
        t = f.r.random() * 2 * pi
        q = f.r.random() ** .5
        x, y, g, c = a * .82 * q * cos(t), b * .82 * q * sin(t), f.r.random() * 2 * pi, .10 + .05 * f.r.random()
        z = .030 + .0006 * k
        L, W = (cos(g), sin(g)), (-sin(g) * .32, cos(g) * .32)
        pts = [(x + c * (L[0] * u + W[0] * v), y + c * (L[1] * u + W[1] * v), z + .006 * abs(v)) for u, v in
               ((-1, 0), (-.4, -.9), (.4, -.8), (1, 0), (.4, .8), (-.4, .9))]
        pts = [(max(-a * .97, min(a * .97, px)), max(-b * .97, min(b * .97, py)), pz) for px, py, pz in pts]
        f.face("leaf", pts)
        f.face("leaf", pts[::-1])


@piece("a seller's scales: an iron beam and two bronze pans on cords, hung by its hook", kind="hung", hung=True,
       why="no hanging scales are held: the search gave dragon scales and a dwarven scale")
def hung_scales(f, w=.44, drop=.40):
    strap(f, "iron", [(0, 0, 0), (0, .004, -.03), (0, 0, -.07)], .006, 5)
    f.beam("iron", (-w / 2, 0, -.075), (w / 2, 0, -.075), .013, .020, 0)
    strap(f, "iron", [(0, 0, -.075), (0, 0, -.16)], .004, 4)
    for s, low in ((-1, .0), (1, .035)):
        x, z = s * (w / 2 - .008), -.075 - drop - low
        for k in range(3):
            t = 2 * pi * k / 3 + .4
            strap(f, "cord", [(x, 0, -.075), (x + .098 * cos(t), .098 * sin(t), z + .024)], .0028, 3)
        f.loft("bronze", [ring(r, r, z + q, 14, x) for q, r in ((0, .03), (.006, .07), (.024, .105), (.026, .100), (.010, .066), (.006, .02))])
