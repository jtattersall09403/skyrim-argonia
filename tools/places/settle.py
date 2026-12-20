"""Settle: finish the seat of pieces a hand placed in one room (`python -m tools.places interiors <place> settle`).

A hand chooses where each piece goes; settle only finishes its seat, from the meshes' real triangles
(tools/places/shape), never their boxes:

- DROP: the piece goes down (or up, when sunk by at most RISE) onto the surface truly under it: the highest upward
  face of another piece (a floor, a table top, a shelf board) under any column of its underside. Nothing under it
  within MAX_DROP: it is left and reported. A piece whose foot is on the floor stays on the floor unless the hand
  chose a surface (its seat's `on` or `carrier`, `place --within <id>`) or it stands in an open container (feathers in a basket): a
  barrel stood into a bench is pushed out of
  the bench, never lifted onto it; a bowl sunk into a table top, far over the floor, comes up onto the table.
- PUSH: the piece moves sideways the least distance (in STEP rings, ANGLES directions, up to MAX_PUSH) at which it
  cuts no wall and no hard neighbour by more than CLEAR, measured as the interiors check measures a bleeder
  (interiors.cut_depth, interiors.shell_cut_depth). Its heading is kept; a spot off its surface (the surface under it
  no longer at the same height) or outside the room's shell from above is never taken, so it never goes through a
  wall or off a table. No such spot: it is left exactly where the hand put it and reported with what it still
  cuts. A thing standing on the piece rides on it and is no obstacle; a pot, cauldron or spit over its fire, hearth
  or stand is borne by it and neither is an obstacle to the other (cooks_on).
- LEFT ALONE: a room's shell, walls, doors, frames and beams (let into a wall by design: interiors.in_its_frame,
  classify.FRAME_WORDS, the structural words of interiors.furnishing), a base made for a wall (on_wall: by its
  record, as the studio's wall snap reads it, never guessed from its shape), a thing that hangs by its kind with no surface under its foot (hangs), a
  piece the drafter accepted a fault of (place.json `draft.accepted_faults`), and a row the owner's hand placed
  (hands.placed, his finalised saves). Each is reported with why.

Pieces are settled lowest first, so a table is seated before the bowl on it; on one level the smaller first, so
a stool run into a bed's head leaves the bed where the hand put it.

Settle only proposes: the rooms rule (rooms_rest.judge) gives the verdict on what it proposes, and a settle the rule
rejects is refused with the rule's words (interiors settle, the stroke's seat_and_clear).
"""
from __future__ import annotations

import math
import re

RISE = 24.0       # a piece sunk this far into the surface under it comes up onto it
MAX_DROP = 256.0  # a piece this far over anything under it is left: something else should hold it (look at it)
SURF_TOL = 4.0    # a pushed piece is still on its surface when the surface under it is within this of where it was
LOOSE_KINDS = ("ingredient", "misc", "ammo", "book", "food", "potion", "ingestible", "weapon", "armor", "key", "scroll",
               "soulgem")   # a loose thing a person can take: always seated, never read as part of the room
CLEAR = 3.0       # a cut this shallow is contact (a barrel against a wall), not a bleed
STEP = 4.0        # the push's rings
MAX_PUSH = 64.0   # no clean spot within this: the piece is left and reported
ANGLES = 32
CONTACT = 8.0     # a column of a sunk piece this near the surface under it is a foot on it
UP = 0.5          # a face turned up at least this much is a surface a thing stands on


def _shift(p: dict, dx: float, dy: float, dz: float) -> dict:
    m = [list(r) for r in p["m"]]
    m[0][3], m[1][3], m[2][3] = m[0][3] + dx, m[1][3] + dy, m[2][3] + dz
    return dict(p, m=m)


def _words(p: dict) -> str:
    return f"{p.get('edid') or ''} {p.get('model') or ''}".lower()


def fixed_why(p: dict) -> str | None:
    """Why a piece is never settled: part of the room, let into a wall by design, or hung."""
    from tools.places import classify, interiors
    from tools.places.look import capture
    w = _words(p)
    if p.get("kind") in ("building", "door", "rock", "light", "marker", "actor", "other") or not p.get("model"):
        return f"a {p.get('kind') or 'piece'}: part of the room, not furnishing"
    if capture.shell(p):
        return "the room's shell"
    if any(f in w for f in classify.FRAME_WORDS) or interiors.FRAME.search(w):
        return "a frame: let into its wall by design"
    if p.get("kind") in LOOSE_KINDS:
        return None
    if not interiors.furnishing([p]):
        return "a wall, beam, post or other part of the room: let in by design"
    return None


FIRE = re.compile(r"fire|hearth|brazier|firepit|fire_?pit|tripod|spit|cookstand|potstand|stand", re.I)
COOK = re.compile(r"pot\b|pot\d|cookingpot|cooking|cauldron|kettle|spit|pan\b|skillet", re.I)


def cooks_on(p: dict, q: dict) -> bool:
    """p cooks on q: a pot, cauldron, kettle or spit (COOK) whose middle stands over a fire, hearth, tripod, spit or
    stand (FIRE) in plan. The fire bears it and is never an obstacle to it, nor it to the fire."""
    if not (COOK.search(_words(p)) and FIRE.search(_words(q)) and not COOK.search(_words(q))):
        return False
    from tools.places import shape
    S, Q = shape.posed(p), shape.posed(q)
    cx, cy = (S.lo[0] + S.hi[0]) / 2, (S.lo[1] + S.hi[1]) / 2
    return bool(Q.lo[0] <= cx <= Q.hi[0] and Q.lo[1] <= cy <= Q.hi[1])


WALL_NAME = re.compile(r"sconce|torchholder|torch_?holder|wallmount|wall_?shelf|shelf|sign|banner|plaque|tapestry|"
                       r"trophy|wallhang|wall_?torch|walllantern|lanternhook", re.I)
BACK = 0.25   # a wall thing's origin lies within this share of its depth from the back of its bounds


def on_wall(p: dict) -> bool:
    """A base made to hang on a wall, by its record, never guessed from where it stands: its editor id or model names
    a wall thing (WALL_NAME: a sconce, a torch holder, a wall shelf, a sign, a banner, a plaque, a tapestry, a trophy)
    and its bounds run from about its origin out along one level axis, as the Creation Kit's own placements of these
    bases stand with the origin on the wall's face. The studio's wall snap reads bases by the same test
    (studio/web/js/wallsnap.js, wallMount)."""
    if not WALL_NAME.search(f"{p.get('edid') or ''} {p.get('model') or ''} {p.get('name') or ''}"):
        return False
    lo, hi = p.get("lo"), p.get("hi")
    if not lo or not hi:
        return False
    for k in (0, 1):
        depth = float(hi[k]) - float(lo[k])
        if depth <= 0:
            continue
        for back, far in ((float(lo[k]), float(hi[k])), (-float(hi[k]), -float(lo[k]))):
            if abs(back) <= BACK * depth and far > 0:
                return True
    return False


def hangs(p: dict, pieces: list[dict], stands: list[dict]) -> str | None:
    """Why a piece hangs and is never dropped, or None when it stands: a base made for a wall (on_wall, by its
    record), or a thing that hangs by its kind (classify.HANG_WORDS: a lantern, a rope, hung game) with no surface
    within RISE under its foot. A candle lantern on a table stands; the same lantern on its hook hangs."""
    from tools.places import classify
    if on_wall(p):
        return "a wall thing by its base (on_wall): never dropped"
    if classify.hanging(p):
        r = rest(p, stands)
        if r is None or r[0] < -RISE:
            return "hangs (a hook, chain or beam holds it, nothing stands under it): never dropped"
    return None


_UP: dict = {}


BEAR = re.compile(r"table|shelf|shelves|counter|desk|bar(?:counter)?\b|cupboard|dresser|cabinet|wardrobe|sideboard|"
                  r"nightstand|chest|crate|barrel|trunk|bench|stand|basket|bowl|tub|trough|nest|bucket|pail|tray|platter|plate|"
                  r"box\b", re.I)
NEVER_BEAR = re.compile(r"bed|chair|stool|throne|seat|rug|pelt|mat\b|bedroll", re.I)


def riders(p: dict, near: list[dict]) -> set[str]:
    """The ids of what rests on p: a thing p is made to bear whose underside stands on p's upward faces (shape.rests_on,
    from the meshes' real triangles), never one merely beside it, under it or hung over it."""
    from tools.places import shape
    me = shape.posed(p)
    from tools.places.look import capture
    return {q["id"] for q in near if q["id"] != p["id"] and q.get("model") and q.get("kind") in ("clutter", "container")
            and not capture.shell(q) and bears(p, q) and _above(shape.posed(q), me) and shape.rests_on(shape.posed(q), me)}


def _above(q, p) -> bool:
    """q's underside stands in p's upper half: on its top or a high board, never beside it on the same floor."""
    return q.low() > p.low() + (float(p.hi[2]) - p.low()) / 2


def bears(q: dict, p: dict) -> bool:
    if cooks_on(p, q):
        return True
    return _bears(q, p)


def floor_like(q: dict) -> bool:
    """The room itself: its shell, its building and rock pieces, a static that is no furnishing (a floor, a step)."""
    from tools.places import interiors
    from tools.places.look import capture
    return (q.get("kind") in ("building", "rock") or capture.shell(q)
            or (q.get("kind") == "static" and not interiors.furnishing([q])))


HOLDS_IN = re.compile(r"basket|bowl|tub\b|trough|nest|bucket|pail|tray", re.I)


def _holds_in(p: dict, q: dict) -> bool:
    """q is an open container (HOLDS_IN: a basket, bowl, tub, trough, nest, bucket, tray) with p's middle inside it in
    plan: feathers in their basket rest in it, though their foot is near the floor."""
    if not HOLDS_IN.search(_words(q)):
        return False
    from tools.places import shape
    S, Q = shape.posed(p), shape.posed(q)
    cx, cy = (S.lo[0] + S.hi[0]) / 2, (S.lo[1] + S.hi[1]) / 2
    return bool(Q.lo[0] <= cx <= Q.hi[0] and Q.lo[1] <= cy <= Q.hi[1])


def chosen(p: dict) -> str | None:
    """The surface the hand chose for p (its seat's `on` or `carrier`: `place --within <id>`), or None: the floor."""
    seat = p.get("seat") or {}
    return seat.get("carrier") or seat.get("on")


def _bears(q: dict, p: dict) -> bool:
    """Whether q is a surface meant to bear p. The room itself bears anything: its shell, its building and rock
    pieces and a static that is no furnishing (a floor, a platform, a step). A piece of furnishing bears only small
    things (clutter and containers, never furniture: no chair on a table, no bed on a bed), and only when it is made
    to hold things (BEAR: a table, shelf, counter, desk, cupboard, chest, crate, barrel, bench, or an open container
    holding them inside it: a basket, bowl, tub, trough, nest, bucket, tray) and is not a thing
    to sit or lie on (NEVER_BEAR). A thing merely underneath, a bed under a bed, bears nothing."""
    if floor_like(q):
        return True
    if q.get("kind") not in ("furniture", "container", "clutter", "static"):
        return False
    if p.get("kind") == "furniture":
        return False
    w = _words(q)
    return bool(BEAR.search(w)) and not NEVER_BEAR.search(w)


def _up_faces(S):
    """The upward faces of a posed shape (kept per shape for the run: a room's floor is asked at every try)."""
    got = _UP.get(id(S))
    if got is None or got[0] is not S:
        P = S.P
        got = _UP[id(S)] = (S, P[S.N[:, 2] > UP] if len(P) else P)
    return got[1]


def rest(p: dict, others: list[dict], centred: bool = False) -> tuple[float, str] | None:
    """How far p must move in z to stand on the surface truly under it (+ up, - down), and the piece it stands on:
    each column of p's underside against the highest upward face of the others in that column, no higher than RISE
    over it. Floating, it drops until the first leg lands. Sunk, it comes up by the middle sink of its feet (the
    columns within CONTACT of the surface): an uneven floor's bump under one corner leaves that corner in it, as the
    game's own rooms stand. None when nothing
    is under it within MAX_DROP, or, when `centred`, when its middle is not over the surface it lands on (it would hang
    off an edge)."""
    import numpy as np
    from tools.places import shape
    S = shape.posed(p)
    cells = S.cells("under")
    if not len(cells):
        return None
    ci = np.floor(cells[:, :2] / shape.CELL).astype(np.int64)
    code = ci[:, 0] * 1_000_003 + ci[:, 1]
    order = np.argsort(code)
    code, zu = code[order], cells[order, 2]
    best = np.full(len(code), -np.inf)
    who = np.full(len(code), -1)
    ups = []
    for n, q in enumerate(others):
        Q = shape.posed(q)
        if (Q.hi[2] < S.lo[2] - MAX_DROP or Q.lo[2] > S.lo[2] + RISE or Q.hi[0] < S.lo[0] or Q.lo[0] > S.hi[0]
                or Q.hi[1] < S.lo[1] or Q.lo[1] > S.hi[1]):
            continue
        U = _up_faces(Q)
        if not len(U):
            continue
        U = U[(U[:, 0] >= S.lo[0] - shape.CELL) & (U[:, 0] <= S.hi[0] + shape.CELL)
              & (U[:, 1] >= S.lo[1] - shape.CELL) & (U[:, 1] <= S.hi[1] + shape.CELL)]
        if not len(U):
            continue
        ups.append(U)
        ui = np.floor(U[:, :2] / shape.CELL).astype(np.int64)
        uc = ui[:, 0] * 1_000_003 + ui[:, 1]
        k = np.clip(np.searchsorted(code, uc), 0, len(code) - 1)
        ok = (code[k] == uc) & (U[:, 2] <= zu[k] + RISE) & (U[:, 2] >= zu[k] - MAX_DROP)
        for kk, z in zip(k[ok].tolist(), U[ok, 2].tolist()):
            if z > best[kk]:
                best[kk], who[kk] = z, n
    has = who >= 0
    if not has.any():
        return None
    gap = np.where(has, zu - best, np.inf)
    i = int(np.argmin(gap))
    g = float(gap[i])
    if g < 0:   # sunk: up by the middle sink of what it stands on (its feet), not by one bump under a corner
        feet = has & (gap < CONTACT)
        g = float(np.median(gap[feet]))
        i = int(np.argmin(np.abs(np.where(feet, gap, np.inf) - g)))
    qid = others[int(who[i])]["id"]
    if centred and not _over(S.P[:, :2].mean(0) if len(S.P) else cells[:, :2].mean(0), ups, float(best[i]),
                             float(max(S.hi - S.lo)) / 2 + shape.CELL):
        return None
    return -g, qid


def _over(xy, ups, z: float, reach: float) -> bool:
    """Whether the plan point xy is held by the upward faces at height z (a table's top) on every side, not hung past
    an edge: some face within reach of it at that height in each of the four quarters round it."""
    import numpy as np
    pts = np.concatenate(ups) if ups else np.zeros((0, 3))
    if not len(pts):
        return False
    d = pts[:, :2] - np.asarray(xy, float)
    near = (np.abs(pts[:, 2] - z) <= SURF_TOL) & (np.abs(d[:, 0]) <= reach) & (np.abs(d[:, 1]) <= reach)
    d = d[near]
    return all(bool(((sx * d[:, 0] >= 0) & (sy * d[:, 1] >= 0)).any()) for sx in (1, -1) for sy in (1, -1))


GROWN = ("tree", "plant")
_SOLID: dict[str, str | None] = {}


def solid_of(q: dict) -> dict | None:
    """A grown thing as the game makes it solid: its collision mesh, never its drawn leaves (2026-12-20: Jal-Veesa's
    banner, 455 from a jungle tree, read 914 deep in its canopy's cards; against the tree's collision it cuts 0).
    None when it has no solid collision: nothing of it stands in the way."""
    if q.get("kind") not in GROWN or not q.get("model"):
        return q
    m = str(q["model"]).lower()
    if m not in _SOLID:
        from tools.places import shape
        from tools.places.seat import _collision_tris
        try:   # a registered collision (a test's made-up tree) first, else the model's own
            t = shape._REG.get(f"solid/{m}")
            t = t if t is not None else _collision_tris(q["model"]) if shape.REAL else None
        except Exception:  # noqa: BLE001 - an unreadable model has no collision to judge
            t = None
        if t is None or not len(t):
            _SOLID[m] = None
        else:
            import numpy as np
            t = np.asarray(t, float)
            shape.register(f"solid/{m}", t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
            _SOLID[m] = f"solid/{m}"
    return None if _SOLID[m] is None else {**q, "model": _SOLID[m]}


GROUND_TOL = 2.0   # a mesh point this little over the ground still counts as under it (the seam itself)


class Above:
    """A posed shape seen only above the ground: its surface points (and their normals) over the land there, within
    the box [lo, hi] in plan; everything else (its columns, outline, box) as the whole shape. Outdoors a kit slab's or
    a stair's skirt runs on under the ground past its seam, and a plant's roots in it harm nobody."""
    def __init__(self, S, ground, lo, hi):
        import numpy as np
        self._S = S
        P, N = S.P, S.N
        m = (P[:, 0] >= lo[0]) & (P[:, 0] <= hi[0]) & (P[:, 1] >= lo[1]) & (P[:, 1] <= hi[1])
        idx = np.nonzero(m)[0]
        g = np.array([ground(float(P[i, 0]), float(P[i, 1])) for i in idx], dtype=object)
        keep = np.array([gi is None or P[i, 2] > float(gi) + GROUND_TOL for i, gi in zip(idx, g)], bool)
        sel = idx[keep] if len(idx) else idx
        self.P, self.N = P[sel], (N[sel] if N is not None and len(N) == len(P) else N)

    def __getattr__(self, k):
        return getattr(self._S, k)


def cut(p: dict, others: list[dict], ground=None) -> tuple[float, str | None]:
    """The deepest cut between p and a wall or hard neighbour, as the interiors check measures a bleeder. With
    `ground` (x, y -> height or None), outdoors, only what of each stands above the ground there is counted."""
    from tools.places import interiors, shape
    from tools.places.look import capture
    if ground is not None and not callable(ground):   # a scene's Ground: its height at x, y
        ground = ground.height
    S0 = shape.posed(p)
    worst, by = 0.0, None
    for q in filter(None, map(solid_of, others)):
        Q = shape.posed(q)
        S = S0
        if ground is not None and not shape.boxes_apart(S0, Q):
            lo, hi = S0.lo - 8.0, S0.hi + 8.0
            S, Q = Above(S0, ground, Q.lo - 8.0, Q.hi + 8.0), Above(Q, ground, lo, hi)
        if shape.boxes_apart(S, Q) or interiors.in_its_frame(p, q) or cooks_on(p, q) or cooks_on(q, p):
            continue
        if Q.lo[2] >= max(S.hi[2] - RISE, (S.lo[2] + S.hi[2]) / 2) and not capture.shell(q) and q.get("kind") not in ("building", "rock"):
            continue   # a thing standing on p (a lantern on a table) rides on it: no obstacle
        if capture.shell(q):
            d = interiors.shell_cut_depth(Q, S, CLEAR)
        else:
            d = max(interiors.cut_depth(Q, S, CLEAR), interiors.cut_depth(S, Q, CLEAR))
        if d > worst:
            worst, by = d, q["id"]
    return worst, by


def _inside_room(p: dict, plan) -> bool:
    if plan is None:
        return True
    return plan.find_simplex([[p["m"][0][3], p["m"][1][3]]])[0] >= 0


def settle(pieces: list[dict], ids: list[str], held: dict[str, str] | None = None) -> list[dict]:
    """Settle the pieces named by ids among the room's pieces. Returns one row per id: {id, edid, dx, dy, dz, on, did}
    where `did` is what was done or why it was left; `left` true when it could not be settled or was left alone.
    `held`: {id: why} of pieces a hand or the drafter holds (never moved)."""
    from tools.places import interiors
    held = held or {}
    now = {p["id"]: p for p in pieces}
    plan = interiors.shell_plan(pieces)
    from tools.places import shape
    def size(i):
        S = shape.posed(now[i])
        return float((S.hi - S.lo).prod())
    # lowest first (a table before the bowl on it); on one level the smaller first (the stool leaves the bed's head)
    order = sorted((i for i in ids if i in now), key=lambda i: (round(shape.posed(now[i]).low() / RISE), size(i)))
    out = [{"id": i, "edid": None, "left": True, "did": "no such piece in this room"} for i in ids if i not in now]
    for i in order:
        p = now[i]
        row = {"id": i, "edid": p.get("edid"), "dx": 0.0, "dy": 0.0, "dz": 0.0}
        why = held.get(i) or fixed_why(p)
        if why:
            out.append(row | {"left": True, "did": f"left alone: {why}"})
            continue
        stands = [q for q in now.values() if q["id"] != i and q.get("model") and q.get("kind") not in ("light", "marker")
                  and bears(q, p)]
        fire = next((q for q in now.values() if q["id"] != i and cooks_on(p, q)), None)
        if fire is not None:
            out.append(row | {"left": True, "did": f"left alone: cooks over {fire['id']} as the hand set it on its fire"})
            continue
        hung = hangs(p, list(now.values()), stands)
        if hung:
            out.append(row | {"left": True, "did": f"left alone: {hung}"})
            continue
        r = rest(p, stands)
        named = chosen(p)
        if r is not None and r[1] != named and not floor_like(now[r[1]]) and not _holds_in(p, now[r[1]]):
            # its foot on the floor and its body in a bench: the hand chose the floor, never the bench it cuts
            # (`place --within <id>` names a surface); a bowl sunk into a table top, far over the floor, comes up
            f = rest(p, [q for q in stands if floor_like(q) or q["id"] == named])
            if f is not None and f[0] >= -CONTACT:
                r = f
        if r is None:
            out.append(row | {"left": True, "did": f"could not settle: nothing under it within {MAX_DROP:.0f}"})
            continue
        dz, on = r
        q = _shift(p, 0, 0, dz)
        said = [f"{'dropped' if dz < 0 else 'raised'} {abs(dz):.1f} onto {on}"] if abs(dz) > 0.5 else [f"on {on}"]
        if abs(dz) <= 0.5:
            dz, q = 0.0, p
        near = [q for q in now.values() if q["id"] != i and q.get("model") and q.get("kind") not in ("light", "marker")]
        from tools.places.look import capture
        rides = riders(p, near)   # what rests on it is carried by it, never what it is pushed out of
        blockers = [b for b in near if not interiors.soft(b) and (b.get("kind") in interiors.HARD_KINDS
                    or b.get("kind") in ("building", "door", "rock")) and b["id"] not in rides and not interiors.tucks(p, b)
                    and not (b["id"] == on and not capture.shell(b) and b.get("kind") not in ("building", "rock"))]
        # the table it stands on is what bears it, never what it is pushed out of
        depth, by = (0.0, None) if interiors.soft(p) else cut(q, blockers)
        dx = dy = 0.0
        if depth > CLEAR:
            got = None
            for k in range(1, int(MAX_PUSH / STEP) + 1):
                rad = k * STEP
                for a in range(ANGLES):
                    t = 2 * math.pi * a / ANGLES
                    cx, cy = rad * math.cos(t), rad * math.sin(t)
                    c = _shift(q, cx, cy, 0)
                    if not _inside_room(c, plan):
                        continue
                    rr = rest(c, stands, centred=True)
                    if rr is None or abs(rr[0]) > SURF_TOL:
                        continue                        # off its surface
                    if cut(c, blockers)[0] <= CLEAR:
                        got = (cx, cy, rr[0])
                        break
                if got:
                    break
            if got is None:
                out.append(row | {"on": on, "left": True,   # left exactly where the hand put it
                                  "did": f"could not settle: {'dropping' if dz < 0 else 'raising'} it {abs(dz):.1f} onto "
                                         f"{on} still leaves it cutting {by} by {depth:.1f}, and no spot on its surface "
                                         f"within {MAX_PUSH:.0f} clears it; left where the hand put it"})
                continue
                continue
            dx, dy = got[0], got[1]
            dz += got[2]
            q = _shift(q, dx, dy, got[2])
            said.append(f"moved {math.hypot(dx, dy):.1f} out of {by} (cut {depth:.1f})")
        now[i] = q
        moved = abs(dx) + abs(dy) + abs(dz) > 0
        from tools.places import use_space
        use = use_space.faults(q, list(now.values()))   # furniture a person uses: its use space, a way in, its feet
        out.append(row | {"dx": round(dx, 2), "dy": round(dy, 2), "dz": round(dz, 2), "on": on, "left": bool(use),
                          "did": "; ".join(said + [f"cannot be used: {u}" for u in use]) if moved or use
                          else f"already seated on {on}"})
    rank = {i: n for n, i in enumerate(ids)}
    return sorted(out, key=lambda r: rank.get(r["id"], 0))


def held_rows(sc, pdir) -> dict[str, str]:
    """{id: why} of the rows of sc's space settle never moves: a fault the drafter accepted, a row the owner placed."""
    from tools.places import hands
    out = {}
    for a in ((sc.files.get("place") or {}).get("draft") or {}).get("accepted_faults") or []:
        if a.get("id"):
            out[str(a["id"])] = f"its {a.get('fault') or 'fault'} is accepted ({a.get('why') or 'no reason given'})"
    rel = f"spaces/{sc.space}/refs.jsonl"
    for (f, key), v in hands.placed(pdir).items():
        if f == rel and v["order"] == 0:
            out[key] = f"held by a hand: {v['by']} placed it"
    return out


def ops(sc, got: list[dict]) -> list[dict]:
    """The look session's ref.move ops for the settled rows (the hands' own op, as `move` makes it)."""
    from tools.places.look import verbs
    out = []
    for g in got:
        if g.get("left") or not (g["dx"] or g["dy"] or g["dz"]):
            continue
        for rid in (g["id"], f"{g['id']}L"):   # a fixture's light (`look place` names it <id>L) moves with it
            r = sc.refs.get(rid)
            if r is None or (rid != g["id"] and r.get("kind") != "light"):
                continue
            op = verbs._move_op(r, verbs._shift(r, g["dx"], g["dy"], g["dz"]))
            op["space"] = sc.space
            out.append(op)
    return out


def default_ids(sc, touched: set) -> list[str]:
    """The hand's own furnishing in the room (interiors.hand_made), when no ids are named."""
    from tools.places import interiors
    mine = interiors.hand_made(sc, touched)
    return [p["id"] for p in interiors.furnishing(sc.pieces) if p["id"] in mine]

