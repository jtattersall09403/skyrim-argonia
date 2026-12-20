"""Run inside the city kit's own interpreter: one road of ours given its levels and span schedule by the kit's own
`roadway.settle`, and its spans' bays by the kit's own `roadway.spans`, on our land.

    <kit>/.venv/bin/python roadpieces_kit.py <route dir>

The route dir holds what `tools.newworld.roadpieces settle` wrote: route.json (the plan line in metres in the route's
frame, the width settle samples across, lift, limit, the stock facts of the road's wet set) and ground.npz (heights in
metres over the water on a grid in the same frame). It writes settled.json: the stations [x, y, level], the crossings
(the kit's schedule: from, to, kind, count, stretch, a, b) and each crossing's bays as `spans` puts them.
Only numpy and the kit are imported here: our tree is not on the path. No kit file is edited: the stock rows are set
on the kit's module for this run only.
"""
import json
import sys
from pathlib import Path

import numpy as np

route = Path(sys.argv[1])
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else "/home/ubuntu/codex-city-kit-builder/kits/core")
import roadway  # noqa: E402

R = json.loads((route / "route.json").read_text())
g = np.load(route / "ground.npz")
H, X0, Y0, ST = g["h"], float(g["x0"]), float(g["y0"]), float(g["step"])


def sampler(x, y):
    """Our land, bilinear on the grid (metres over the water)."""
    fx = np.clip((np.asarray(x, float) - X0) / ST, 0, H.shape[1] - 1.001)
    fy = np.clip((np.asarray(y, float) - Y0) / ST, 0, H.shape[0] - 1.001)
    i, j = fy.astype(int), fx.astype(int)
    a, b = fy - i, fx - j
    return (H[i, j] * (1 - a) * (1 - b) + H[i, j + 1] * (1 - a) * b + H[i + 1, j] * a * (1 - b)
            + H[i + 1, j + 1] * a * b)


def schedule(line, body, freeboard=0.3, seat=1.2, ends=12.0, rest=1.0, foot=12.4):
    """settle's own span finding (roadway.settle, spans='auto'), but wet wherever the land under any part of the
    body's whole width (`body` metres: the centre, the quarters and both edges) stands under the freeboard, so a
    crossing reaches the land the whole piece stands on, not only the kit's narrower carriageway; a wet reach within
    `ends` of a route end is the kit's made ground, as settle's `fill`."""
    p = np.asarray(line, float)[:, :2]
    total = float(roadway.chain(p)[-1])
    fine = np.linspace(0, total, max(3, int(total / .5) + 1))
    q, n = roadway.along(p, fine)
    across = np.array([sampler(*(q + n * o).T) for o in np.linspace(-body / 2, body / 2, 9)])
    g = across.min(axis=0)
    wet = (g < freeboard) & (fine > ends) & (fine < total - ends)
    # a landing stands where the land under the whole skirt rests within `rest` of the land at the centre: a bank's
    # wall beside the road (a gorge's edge running obliquely) is still the crossing, never under a piece's skirt
    bad = ((across[len(across) // 2] - g) > rest) | (g < freeboard)
    edges = np.flatnonzero(np.diff(np.r_[0, wet.astype(int), 0]))
    found = []
    for i, j in zip(edges[::2], edges[1::2]):
        # each landing set back until the next body's whole footprint (its length and its skirt's reach past its
        # end, across the skirt's width) lies on land: the span takes the difference in bays or stretch
        while i > 0 and fine[i] > ends and bad[(fine >= fine[i] - foot) & (fine < fine[i])].any():
            i -= 1
        while j < len(fine) - 1 and fine[j] < total - ends and bad[(fine > fine[j]) & (fine <= fine[j] + foot)].any():
            j += 1
        a, b = fine[i] - seat, fine[j - 1] + seat
        if found and a - found[-1]["to"] < 2 * seat + 3.3:
            found[-1]["to"] = float(b)
        else:
            found.append({"from": float(a), "to": float(b), "kind": "deck"})
    return found


roadway.STOCK.update({k: dict(v) for k, v in R["stock"].items()})
out = {"road_id": R["road_id"]}
try:
    st, cr = roadway.settle(R["line"], R["width"], sampler, water=0.0, lift=R["lift"], limit=R["limit"],
                            dry=R["dry"], spans=schedule(R["line"], R["body"], seat=R.get("seat", 1.2), foot=R.get("foot", 12.4)))
    bays = []

    def put(key, x, y, z, yaw, label, *scale):
        bays.append({"key": key, "x": float(x), "y": float(y), "z": float(z), "yaw": float(yaw), "label": label,
                     "stretch": float(scale[1]) if len(scale) > 1 else 1.0})
    for k in cr:
        k.setdefault("posts", [True, True])
    roadway.spans(put, "W", cr, None)
    out.update(stations=st, crossings=cr, puts=bays)
except ValueError as e:                     # the kit refuses what it cannot meet: returned, never forced
    out.update(refused=str(e))
(route / "settled.json").write_text(json.dumps(out))
