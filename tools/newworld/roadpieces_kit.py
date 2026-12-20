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
    # a crossing is where the road's own line is wet; the body's whole width only sets its landings back
    wet = (across[len(across) // 2] < freeboard) & (fine > ends) & (fine < total - ends)
    # a landing stands where the land under the whole skirt rests within `rest` of the land at the centre: a bank's
    # wall beside the road (a gorge's edge running obliquely) is still the crossing, never under a piece's skirt
    # a hillside the road climbs out of the water is cut to the road (the bed), so a side fall counts only on the low
    # bank, where the centre land stands within 2 `rest` of the water
    mid = across[len(across) // 2]
    bad = (((mid - g) > rest) & (mid < freeboard + 2 * rest)) | (g < freeboard)
    edges = np.flatnonzero(np.diff(np.r_[0, wet.astype(int), 0]))
    found = []
    for i, j in zip(edges[::2], edges[1::2]):
        # each landing set back until the next body's whole footprint (its length and its skirt's reach past its
        # end, across the skirt's width) lies on land: the span takes the difference in bays or stretch
        i0, j0 = fine[i], fine[j - 1]          # set back by at most a body's footprint past the water's edge
        while i > 0 and fine[i] > ends and i0 - fine[i] < foot and bad[(fine >= fine[i] - foot) & (fine < fine[i])].any():
            i -= 1
        while j < len(fine) - 1 and fine[j] < total - ends and fine[j] - j0 < foot and bad[(fine > fine[j]) & (fine <= fine[j] + foot)].any():
            j += 1
        a, b = fine[i] - seat, fine[j - 1] + seat
        if found and a - found[-1]["to"] < 2 * seat + 3.3:
            found[-1]["to"] = float(b)
        else:
            found.append({"from": float(a), "to": float(b), "kind": "deck"})
    return found


def lower_decks(st, cr, lift, limit, clear):
    """Each crossing's deck at its lower bank's land (the firm centre land 3 m past each landing, settle's own bank
    sample) plus the lift, not the higher: the lower bank's approach then meets its land with no fill beside a landing,
    and the higher bank's approach comes down to the deck in a cutting, its skirt in the land. The stations either
    side are graded to it at the kit's limit, as settle grades to a held deck."""
    st = np.asarray(st, float)
    c = roadway.chain(st)
    z = st[:, 2].copy()
    for k in cr:
        q, _ = roadway.along(st[:, :2], np.array([k["from"] - 3.0, k["to"] + 3.0]))
        banks = sampler(*q.T)
        deck = max(float(banks.min()) + lift, clear)
        # never under the land it crosses: a reach along a shore whose outer edge is wet but whose centre climbs the
        # bank holds its deck over the highest centre land inside its landings
        p_ = roadway.STOCK[k["kind"]]["pitch"] + roadway.LANDING    # the end bays rest on the banks: not counted
        inner = np.linspace(k["from"] + p_, k["to"] - p_, max(2, int((k["to"] - k["from"]) / 0.5) + 1))
        qi, _ = roadway.along(st[:, :2], inner)
        deck = max(deck, float(sampler(*qi.T).max()) + lift)
        # each landing moved out along the road to the bank's lip, where the land comes up to the deck less the lift:
        # the span takes the difference in bays, so no approach is carried on fill beside a landing
        for end, sgn in (("from", -1.0), ("to", 1.0)):
            v = k[end]
            while 0.0 < v + sgn * 0.25 < c[-1] and v - k[end] * 1.0 < 15.0 and abs(v - k[end]) < 15.0:
                qv, _ = roadway.along(st[:, :2], np.array([v]))
                if float(sampler(*qv.T)[0]) >= deck - lift:
                    break
                v += sgn * 0.25
            # and one bay further: a boardwalk's end module sits on the bank
            k[end] = float(np.clip(v + sgn * roadway.STOCK[k["kind"]]["pitch"], 0.0, c[-1]))
        (qa, qb), _ = roadway.along(st[:, :2], np.array([k["from"], k["to"]]))
        pitch = roadway.STOCK[k["kind"]]["pitch"]
        k["count"] = max(1, round((k["to"] - k["from"]) / pitch))
        k["stretch"] = (k["to"] - k["from"]) / (k["count"] * pitch)
        k["a"], k["b"] = [float(qa[0]), float(qa[1]), 0.0], [float(qb[0]), float(qb[1]), 0.0]
        held = (c >= k["from"] - roadway.LANDING - 1e-6) & (c <= k["to"] + roadway.LANDING + 1e-6)
        z[held] = deck
        d = np.where(c < k["from"], k["from"] - roadway.LANDING - c, c - k["to"] - roadway.LANDING).clip(0)
        z = np.where(held, deck, np.clip(z, deck - limit * d, deck + limit * d))
        k["a"][2] = k["b"][2] = deck
    # the finished line kept to the limit station to station, the decks held: first cut down (a cutting into the
    # higher land), then made up where a held deck still stands over its approach by more than the limit allows
    fixed = np.zeros(len(c), bool)
    for k in cr:
        fixed |= (c >= k["from"] - roadway.LANDING - 1e-6) & (c <= k["to"] + roadway.LANDING + 1e-6)
    dc = np.diff(c)
    for op, sgn in ((np.minimum, 1.0), (np.maximum, -1.0)):
        for _ in range(2):
            for i in range(1, len(z)):
                if not fixed[i]:
                    z[i] = op(z[i], z[i - 1] + sgn * limit * dc[i - 1])
            for i in range(len(z) - 2, -1, -1):
                if not fixed[i]:
                    z[i] = op(z[i], z[i + 1] + sgn * limit * dc[i])
    st[:, 2] = z
    return st.round(4).tolist(), cr


roadway.STOCK.update({k: dict(v) for k, v in R["stock"].items()})
out = {"road_id": R["road_id"]}
try:
    st, cr = roadway.settle(R["line"], R["width"], sampler, water=0.0, lift=R["lift"], limit=R["limit"],
                            dry=R["dry"], spans=schedule(R["line"], R["body"], seat=R.get("seat", 1.2), foot=R.get("foot", 12.4)))
    st, cr = lower_decks(st, cr, R["lift"], R["limit"], R["stock"]["deck"]["clear"])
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
