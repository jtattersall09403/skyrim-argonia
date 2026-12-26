"""A piece modelled hanging stands only on what it hangs from (hung.json): a cooking pot on its spit or its stand, the frame's
feet on the hearth's own floor and the bowl over the flame, with a side open for its cook. Where the room has no such place
for it the pot is not placed, and its builder is told; it is never stood on a floor.

    python -m tools.places.placing hangs <place> [--take-up]      every piece made to hang in the place's files with nothing it hangs
                                          from, and every pot's frame with no pot; --take-up takes out the small ones nobody is promised
                                          (as `borne --take-up`) and hangs the pot
    python -m tools.places.placing hangs <place> --pots <room,room> [--write]
                                          a pot over the hearth of each of these placed rooms, nothing else of it moved

The kit's put.py gives the pot's asked place; the fire it means, the frame and the side are worked out here on the drawn triangles.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

FIRES = ("hearth", "cook", "fire", "brazier")      # an open fire a pot can hang over: a forge or a shut stove has none
LEVEL = 0.07        # m: a frame's feet stand on the hearth's stones no more uneven than this
FLAME = (0.05, 0.75)     # m: the bowl's foot this far over the flame's own foot
OFF = [(0.0, 0.0), (0.0, -0.1), (0.1, 0.0), (-0.1, 0.0), (0.1, -0.1), (-0.1, -0.1), (0.0, -0.2), (0.1, -0.2), (-0.1, -0.2)]
#                     m: the bowl's middle off the flame's, sideways and toward its cook: Skyrim's lie within 0.28 of theirs
COOK = 0.62         # m: where its cook stands, before the bowl
TALL = 1.7          # m: over the cook's feet
OVER = 0.606        # m: the bowl's foot over the floor its cook stands on, in the pot's own model
GIVE = (-0.11, 0.04)     # m: Skyrim's pots off that height: 134 of them over the floor walked there, all but the outer 5 in 100 each way
SUNK = 0.2          # m: how deep a frame's legs may be set in a hearth's stones; never off them
LOGS = 0.2          # m: a hearth built with its own logs: a frame's legs stand on its stones among them, this far up at most
SKIN = 0.03         # m: a leg meets the floor it stands on this far from its foot


@lru_cache(maxsize=1)
def frames() -> dict:
    return {k: v for k, v in json.loads((Path(__file__).parent / "hung.json").read_text()).items() if k != "about"}


@lru_cache(maxsize=None)
def _edges(base: str) -> tuple:
    """A piece's own edges (each once) and the points its feet stand on."""
    from .furnish import _body
    b = _body(base, lies=False)
    e = np.round(np.concatenate([b.tris[:, [0, 1]], b.tris[:, [1, 2]], b.tris[:, [2, 0]]]), 4)
    e = np.unique(np.where((e[:, :1] > e[:, 1:]).any(-1).any(-1)[:, None, None], e, e[:, ::-1]), axis=0)
    p = b.tris.reshape(-1, 3)
    return e, np.unique(np.round(p[p[:, 2] < b.lo[2] + 0.03][:, :2], 2), axis=0), float(b.lo[2])


def _world(p: np.ndarray, at, yaw: float) -> np.ndarray:
    c, s = np.cos(yaw), np.sin(yaw)
    p = np.asarray(p, float)
    return np.stack([p[..., 0] * c - p[..., 1] * s + at[0], p[..., 0] * s + p[..., 1] * c + at[1], p[..., 2] + at[2]], -1)


def _crosses(cast, base: str, at, yaw: float, stone: float = -np.inf) -> bool:
    w = _world(_edges(base)[0], at, yaw)
    w = w[(w[:, :, 2] > stone + SKIN).all(1)]        # a leg's own meeting with the stones it stands on is no crossing
    d = w[:, 1] - w[:, 0]
    n = np.linalg.norm(d, axis=1)
    w, d, n = w[n > 0.005], d[n > 0.005], n[n > 0.005]
    return any(float(cast(a[None], v / k, k)[0]) < k - 1e-4 for a, v, k in zip(w[:, 0], d, n))


def fire_of(fires: list, x: float, y: float) -> dict | None:
    """The open fire a pot is meant for: the nearest of the room's to where its builder asked for it."""
    return min((f for f in fires if f["kind"] in FIRES), key=lambda f: np.hypot(f["at"][0] - x, f["at"][1] - y), default=None)


def stood(room, bases: dict) -> list:
    """The fires that are furniture (fires.json): a clay burner its builder stood in the room."""
    burns = json.loads((Path(__file__).parent / "fires.json").read_text())
    out = []
    for t in room.things.values():
        if f := burns.get(bases.get(t.row.get("piece"))):
            out.append(dict(kind="fire", at=_world([f["at"]], t.pose[:3], t.pose[3])[0].tolist()))
    return out


def stands(cast, base: str, pose: list) -> bool:
    """Whether a frame made for this fire stands in it clear of the hearth's stones."""
    from tools.places.ware import key_of
    return not _crosses(cast, key_of(base[5:]) if base.startswith("ware:") else base, pose[:3], pose[3], float(pose[2]) + 0.12)


def over(cast, base: str, fire: dict, yaw: float) -> dict | None:
    """{"pose", "or", "frame"} of a pot over a fire: the first frame, in Skyrim's own forms, whose feet stand level on the real
    floor about the flame, that crosses nothing, with the bowl over the flame and floor and head room for its cook; the asked
    side first, then the others by how far round they are. yaw in radians. None where no frame stands there."""
    fz = float(fire["at"][2])
    for f in (f for f in frames()[base] if not f.get("built") and not f.get("nordic")):
        got = []
        for a, off in ((yaw + k * np.pi / 6, o) for k in sorted(range(-5, 7), key=abs) for o in OFF):
            if any(abs(np.degrees(a) - q[3]) < 1 for q in got):
                continue
            fx, fy, _z = _world([[*off, 0.0]], (*map(float, fire["at"][:2]), 0.0), a)[0]
            _e, feet, lo = _edges(f["base"])
            spot = _world([[*f["at"][:2], 0.0]], (fx, fy, 0.0), a)[0]
            q = _world(np.column_stack([feet, np.zeros(len(feet))]), (spot[0], spot[1], fz + 0.45), a)
            z = q[:, 2] - cast(q, [0.0, 0.0, -1.0], 2.0)
            among = LOGS if fire.get("own_logs") and (z < z.min() + LEVEL).mean() >= 0.5 else 0.0
            if z.max() - z.min() > max(LEVEL, among):
                continue
            cook = _world([[0.0, -COOK, 0.0]], (fx, fy, fz + 0.6), a)
            down = float(cast(cook, [0.0, 0.0, -1.0], 3.0)[0])
            floor = float(cook[0, 2]) - down
            if down < 0.2 or float(cast(cook, [0.0, 0.0, 1.0], 3.0)[0]) + down < TALL:
                continue
            stone = float(z.min())
            foot = float(np.clip(stone, *(floor + OVER + f["at"][2] + v for v in GIVE)))      # on the stones, as near as its cook's floor lets it
            up = foot - f["at"][2]
            if not -SUNK <= foot - stone <= 0.02 or not FLAME[0] <= up - fz <= FLAME[1]:
                continue
            if _crosses(cast, f["base"], (spot[0], spot[1], foot - lo), a, stone + among) or _crosses(cast, base, (fx, fy, up), a):
                continue
            got.append([float(fx), float(fy), up, float(np.degrees(a))])
        if got:
            return {"pose": got[0], "or": got[1:], "frame": f}
    return None


def faults(rows: list, fires: list) -> list:
    """Every pot of these placed rows ({id, base, pos, rot}, in the game's units and frame) with no frame of its own in the
    place it hangs by, nor any other bar at its handle (a kit's hearth has its own), or no flame under its bowl: [(id, why)]. fires: the flames' places, in the same units."""
    out = []
    for r in rows:
        if r["base"] not in frames():
            continue
        m = _middle(r["base"])
        a = -float((r.get("rot") or [0, 0, 0])[2])
        bowl = _world([m], r["pos"], a)[0]
        held = False
        for f in frames()[r["base"]]:
            for q in rows:
                if q["base"] != f["base"]:
                    continue
                g = _world([_middle(q["base"])], q["pos"], -float((q.get("rot") or [0, 0, 0])[2]))[0]
                want = _world([np.asarray(f["at"]) * 70], bowl, a)[0]
                held = held or float(np.abs(g - want).max()) < 5
        if not held and untied([r, *(q for q in rows if q is not r)], {r["base"]: "pot"}):
            out.append((r["id"], "it is made to hang and nothing it hangs from is over it"))
        elif not any(np.hypot(*(np.asarray(p[:2]) - bowl[:2])) < 20 and p[2] < bowl[2] for p in fires):
            out.append((r["id"], "no flame is under its bowl"))
    return out


def empty(rows: list) -> list:
    """The frames of these placed rows, made for a pot alone, that no pot of theirs hangs from: [row]."""
    made = {f["base"] for v in frames().values() for f in v if f.get("built")}
    pots = [r for r in rows if r["base"] in frames()]
    return [r for r in rows if r["base"] in made and not any(np.hypot(*(np.asarray(q["pos"][:2], float) - r["pos"][:2])) < 90 for q in pots)]


def pot_of(frame: dict, room: str) -> list:
    """The pot such a frame is made for, hung in its place by the frame's own measure, and the light it carries: the rows."""
    from tools.places import layout, light_pairs
    base, f = next((b, f) for b, v in frames().items() for f in v if f["base"] == frame["base"])
    a = -float(frame["rot"][2])
    bowl = 2 * np.asarray(_world([_middle(frame["base"])], frame["pos"], a)[0]) - _world([np.asarray(f["at"]) * 70], _world([_middle(frame["base"])], frame["pos"], a)[0], a)[0]
    pos = 2 * bowl - _world([_middle(base)], bowl, a)[0]
    row = dict(id=layout.ref_id(room, "fire-iron-cooking-pot"), base=base, kind="furniture", pos=[round(float(v), 2) for v in pos], rot=[0.0, 0.0, frame["rot"][2]],
               scale=1.0, layer="place", flags=[], layout=room, seat=dict(mode="free", dz=0.0), why="hot water, over its own fire", tier="AGENT_INVENTED")
    light = light_pairs.light_row(row, row["id"] + "L", exterior=False)
    return [row, *([dict(light, layout=room)] if light else [])]


def open_side(cast, at) -> float:
    """The turn of a pot whose cook stands at a hearth's open side: the middle of the ways a level look out of the flame meets no stone within a step."""
    a = np.radians(np.arange(0, 360, 5))
    look = cast(np.tile([at[0], at[1], at[2] + 0.35], (len(a), 1)), np.stack([np.sin(a), -np.cos(a), 0 * a], 1), 0.8) >= 0.8
    return float(np.arctan2((np.sin(a) * look).sum(), (np.cos(a) * look).sum()))


def _reached(cast, pose) -> bool:
    """Whether a cook has open air from where they stand, a full step before the bowl, to the bowl: at the knee, the hip and the chest."""
    a = np.radians(pose[3])
    out = np.array([np.sin(a), -np.cos(a), 0.0])
    o = np.array([[pose[0], pose[1], pose[2] + h] for h in (0.0, 0.35, 0.7)]) + out * 0.3
    return bool((cast(o, out, 1.2) >= 0.8).all())


def set_up(rows: list, room: str) -> list:
    """A pot on the frame it hangs from, over an open fire of a room already placed: the rows, or none where
    a pot hangs there already or no fire of it takes one. Nothing else of the room moves."""
    from tools.places import layout, light_pairs
    from tools.places.draft import fires
    from tools.places.draft_bundle import catalogue

    from .geom import Rays
    from .walled import world
    if any(r["base"] in frames() for r in rows):
        return []
    tris = [t for r in rows if (r.get("kind") not in ("light", "sound")) and not fires.is_flame(r, catalogue()) and (t := world(r)) is not None]
    solid = Rays(np.concatenate(tris))
    cast = lambda o, d, most=30.0: solid.far(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)      # noqa: E731
    for flame, base in ((r, b) for b in frames() for r in rows if fires.is_flame(r, catalogue())):
        fire = dict(at=[v / 70 for v in flame["pos"]], own_logs=True)
        side = open_side(cast, fire["at"])
        got = over(cast, base, fire, side)
        pose = next((p for p in [got["pose"], *got["or"]] if np.cos(np.radians(p[3]) - side) >= 0.5 and _reached(cast, p)), None) if got else None
        if not pose:
            continue
        x, y, z, deg = pose
        a, f, out = np.radians(deg), got["frame"], []
        for word, b, foot, why in (("pot-frame", f["base"], _world([f["at"]], (x, y, z), a)[0], "the pot hangs from it"), ("iron-cooking-pot", base, np.array([x, y, z]), "supper, over its own fire")):
            m = np.asarray(_middle(b)) / 70
            at = foot - (_world([m], (0, 0, 0), a)[0])
            out.append(dict(id=layout.ref_id(room, f"fire-{word}"), base=b, kind=(catalogue().get(b) or {}).get("kind") or "static", pos=[round(float(v) * 70, 2) for v in at],
                            rot=[0.0, 0.0, round(float(-a % (2 * np.pi)), 5)], scale=1.0, layer="place", flags=[], layout=room, seat=dict(mode="free", dz=0.0), why=why, tier="AGENT_INVENTED"))
        light = light_pairs.light_row(out[1], out[1]["id"] + "L", exterior=False)
        return [*out, *([dict(light, layout=room)] if light else [])]
    return []


@lru_cache(maxsize=None)
def _middle(base: str) -> tuple:
    """The middle of a model's foot in the model's own units."""
    p = np.asarray(measured(base)["tris"], float).reshape(-1, 3)
    lo, hi = p.min(0), p.max(0)
    return float((lo[0] + hi[0]) / 2), float((lo[1] + hi[1]) / 2), float(lo[2])


TIED = 0.12         # m: what a thing hangs from is this near its highest point, over it or about it
STANDS = {"Skyrim.esm:02D847"}   # hung or stood: of the candle lantern's 1,173 placements in Skyrim.esm's rooms 347 hang and 818 stand on a table or a floor
LOOP = 0.35         # of the thing's own height: how far under its top the beam its loop goes over may lie
FAN = np.array([[0, 0, 1.0]] + [[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)] for e in np.radians([0, 15, 35, 55, 75]) for a in np.radians(range(0, 360, 20))])
NEAR = 700.0        # units: another piece whose origin is farther off than its own reach and this cannot hold it


def hanging() -> dict:
    """{base: word} of the words' pieces that are hung from over them."""
    from tools.places.ware import key_of

    from .table import words
    here = Path(__file__).parent
    said = {b: w for w, r in words().items() if r["kind"] == "over" for b in (r["base"], *r.get("makes", {}).values())}
    said.update({v["hung"]: v["word"] for v in json.loads((here / "goods.json").read_text())["frames"].values() if isinstance(v, dict)})
    return {(key_of(b[5:]) if b.startswith("ware:") else b): w for b, w in said.items()}


def untied(rows: list, over: dict | None = None) -> list:
    """Every thing of these placed rows made to hang with nothing over or about its highest point, by the real triangles; one
    Skyrim also stands down (STANDS) is held by what is under it too."""
    from scipy.spatial import cKDTree

    from tools.places import layout

    from .geom import Rays
    over = hanging() if over is None else over
    mine = [r for r in rows if r["base"] in over and not r.get("src")]       # a carried thing hangs where its maker hung it
    if not mine:
        return []
    out, at = [], np.array([r["pos"] for r in rows], float)

    @lru_cache(maxsize=None)
    def tris(i):
        try:
            return layout.world_tris(dict(rows[i], rot=rows[i].get("rot") or [0, 0, 0], scale=rows[i].get("scale") or 1.0), measured(rows[i]["base"]))
        except (SystemExit, KeyError, ValueError):       # a light, a marker, a sound: no shape
            return None

    tree = cKDTree(at)
    big = [i for i, r in enumerate(rows) if _reach(r["base"]) > NEAR / 2]
    for r in mine:
        k = next(i for i, q in enumerate(rows) if q is r)
        T = tris(k)
        if T is None:
            continue
        p = T.reshape(-1, 3)
        tip = p[p[:, 2] > p[:, 2].max() - 0.02].mean(0)
        low, high = p.min(0), p.max(0)
        foot = np.array([[x, y, low[2]] for x in np.linspace(low[0], high[0], 5)[1:4] for y in np.linspace(low[1], high[1], 5)[1:4]]) if r["base"] in STANDS else None
        held, tall = False, tip[2] - low[2]
        for i in sorted({*tree.query_ball_point(at[k], NEAR), *big}, key=lambda i: float(np.linalg.norm(at[i] - at[k]))):
            q = tris(i) if i != k and np.abs(at[i] - at[k]).max() < _reach(rows[i]["base"]) * (rows[i].get("scale") or 1.0) * 1.8 + 250 else None
            if q is None:
                continue
            lo, hi = q.min(1), q.max(1)
            if foot is not None and len(u := q[((lo < foot.max(0) + 0.15) & (hi > foot.min(0) - 0.15)).all(1)]) and float(
                    Rays(u).cast(foot + [0, 0, 0.14], np.repeat([[0, 0, -1.0]], len(foot), 0), 0.22)[0].min()) <= 0.22:
                held = True
                break
            q = q[((lo < tip + 0.5) & (hi > tip - 0.5)).all(1)]
            if not len(q):
                continue
            if float(Rays(q).cast(np.repeat(tip[None] - [0, 0, 0.03], len(FAN), 0), FAN, TIED + 0.03)[0].min()) <= TIED + 0.03:
                held = True
                break
            # a loop put over a beam: the beam is under the loop's top, in the upper part of the thing itself
            if float(Rays(q).cast(tip[None] - [0, 0, 0.01], np.array([[0, 0, -1.0]]), LOOP * tall)[0].min()) <= LOOP * tall:
                held = True
                break
        if not held:
            out.append((r["id"], f"{over[r['base']]}: it is made to hang and nothing is over it within {TIED * 100:.0f} cm"))
    return out


def let_down(refs: dict, stand: list, over: dict | None = None) -> dict:
    """{id: why} of the things of a run ({id: ref}) made to hang that hang from nothing among what stands: the shelf's hook or the
    cord they were given to is no longer there."""
    rows = [*(dict(r, id=f"new:{k}") for k, r in refs.items()), *(r for r in stand if r.get("pos") and r.get("base") and not r.get("removed"))]
    return {i[4:]: w for i, w in untied(rows, over) if i.startswith("new:")}


@lru_cache(maxsize=None)
def measured(base: str) -> dict:
    from tools.places import layout
    return layout.measure(base)


@lru_cache(maxsize=None)
def _reach(base: str) -> float:
    """How far a base reaches from its origin, by its record's bounds: what is read at all, never what is judged."""
    from tools.places.draft_bundle import catalogue
    b = (catalogue().get(base) or {}).get("bounds")
    return float(np.abs(b).max()) if b else 0.0


def main(argv: list[str]) -> int:
    """Every space of a place read; the hits said by room and row."""
    from tools.places.draft import fires
    from tools.places.draft_bundle import catalogue

    from .borne import spoken_of, stood, take_up
    root, bases, hits = Path(__file__).resolve().parents[3] / "newworld/places" / argv[0] / "spaces", catalogue(), 0
    if "--pots" in argv:       # a pot over the hearth of each of these rooms
        got = 0
        for n in argv[argv.index("--pots") + 1].split(","):
            f = root / n / "refs.jsonl"
            new = set_up(stood(f), n)
            got += bool(new)
            print(f"{n}: " + (f"a pot at {[round(v / 70, 2) for v in new[1]['pos']]} on {new[0]['base']}" if new else "no pot: one hangs there, or no fire of it takes one"), flush=True)
            if new and "--write" in argv:
                f.write_text(f.read_text().rstrip("\n") + "\n" + "".join(json.dumps(q, ensure_ascii=False, separators=(",", ":")) + "\n" for q in new))
        print(f"{argv[0]}: {got} pots hung" + ("" if "--write" in argv else "; nothing written (--write)"))
        return 0
    said = spoken_of(root.parent, root.parents[2] / "sources/stock/places" / f"{argv[0]}.json") if "--take-up" in argv else ""
    rooms = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    for f in sorted(root.glob("*/refs.jsonl")):
        if rooms and f.parent.name not in rooms:
            continue
        rows, ours = stood(f), {json.loads(x)["id"] for x in f.read_text().splitlines() if x.strip()}
        flames = [r["pos"] for r in rows if fires.is_flame(r, bases)]
        loose = [q for q in untied(rows) if q[0] in ours]
        if "--take-up" in argv and (gone := {i for i, _ in loose if i.split(".")[-1] not in said}):
            take_up(f, gone)
            print(f"{f.parent.name}: {len(gone)} taken up: {', '.join(sorted(gone))}", flush=True)
            loose = [q for q in loose if q[0] not in gone]
        bare = [r for r in empty(rows) if r["id"] in ours]
        if "--take-up" in argv and bare:
            new = [q for r in bare for q in pot_of(r, f.parent.name)]
            f.write_text(f.read_text().rstrip("\n") + "\n" + "".join(json.dumps(q, ensure_ascii=False, separators=(",", ":")) + "\n" for q in new))
            print(f"{f.parent.name}: a pot hung on its empty frame: {', '.join(r['id'] for r in bare)}", flush=True)
            rows, bare, ours = [*rows, *new], [], ours | {q["id"] for q in new}
        loose += [(r["id"], "a pot's frame with no pot on it") for r in bare]
        for i, why in [*(q for q in faults(rows, flames) if q[0] in ours), *loose]:
            hits += 1
            print(f"{f.parent.name} {i}: {why}", flush=True)
    print(f"{argv[0]}: {hits} made to hang with nothing it hangs from")
    return 1 if hits else 0
