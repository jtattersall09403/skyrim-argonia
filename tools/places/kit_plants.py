"""A kit's plants in the game: each row of `plants` (the kit repository's docs/plant-kit.md) becomes a held plant in the
kit's pot, bed or ground. The kit models no plant that grows from earth; its climbers are its own (lite/climber.py there).

    python -m tools.places.kit_plants <place> [--draft <the kit's draft folder>] [--rooms A,B] [--write]
    python -m tools.places.kit_plants <place> --doorways       # after refs: no leaf hangs in a street door
    python -m tools.places.kit_plants <place> --off-paving     # after any planting outdoors: what grows out of paving goes

`kit_intake refs`, `room` and `rooms` run it for what they take in; by hand it plants a place again. --draft plants
the outside's (`plants.json`, world units); each room's come from its room.json (metres).

KINDS: the held plants of each kind, one chosen for each row by its id, so a rebuild keeps it. Each was looked at and
measured from its own triangles on 2026-12-23, in metres at scale 1: `tall` from its origin to its top, `across` twice the
radius that holds nine in ten of its points, `scale` the least and most it is laid at, `pot` where its foot is narrow enough
for one, `low` how far its foot stands over its origin. The two from Black Marsh.esm are there because no bush in flower was
found in the other mods. A kind or a size this table lacks stops the intake.

A plant stands only on bare earth, in a pot or a bed, or in a joint of the paving that the space's record marks as planted
(`fixture` `joint`, with `why`), never with its foot on paving or a floor: `footing`, which the draft check runs, reads
what lies under each foot from the real triangles, of our own planting at a wall's or a road's foot too.
A kit's root-tree that is a Hist is listed by its plant id in place.json's `kit.hists` and becomes the held Hist."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from tools.places.kit_intake import ROOT, UNITS, room_dir

KOTM = "King of the Murkmire.esp:"
KINDS = {
    "fern": [{"base": "Skyrim.esm:0B73B8", "tall": 1.0, "across": 1.6, "scale": (.45, 1.3), "pot": True},          # TreeSwordFern01, 256 triangles
             {"base": "Skyrim.esm:0B73BC", "tall": .77, "across": 1.58, "scale": (.6, 1.5), "pot": True},           # 03, 330
             {"base": "Skyrim.esm:0B73BE", "tall": .97, "across": 1.5, "scale": (.47, 1.34), "pot": True}],         # 04, 328
    "leafy": [{"base": KOTM + "03A57B", "tall": 1.21, "across": 1.54, "scale": (.53, 1.4), "pot": True},            # tropicalplant01, 1,152
              {"base": KOTM + "03A57C", "tall": 1.68, "across": 1.46, "scale": (.5, 1.31), "pot": True}],           # tropicalplant02, 778
    "shrub": [{"base": KOTM + "03A57D", "tall": 1.25, "across": 1.06, "scale": (.52, 1.4), "pot": True},            # tropicalshrub04, 472
              {"base": KOTM + "03A583", "tall": 1.63, "across": 1.44, "scale": (.6, 1.35)},                         # bush01, 384
              {"base": KOTM + "03A582", "tall": 1.23, "across": 1.12, "scale": (.6, 1.4)}],                         # bush04, 500
    "flowering": [{"base": "Black Marsh.esm:17BD1B", "tall": 1.19, "across": 1.68, "scale": (.54, 1.36), "pot": True},      # tropicalshrub01, 508
                  {"base": "Black Marsh.esm:1961A5", "tall": 2.64, "across": 3.52, "scale": (.6, 1.29)}],           # bigshrub2(colorful), 420
    "palm": [{"base": KOTM + "03A57A", "tall": 1.84, "across": .76, "scale": (.54, 1.42), "pot": True},             # palmplant, 320
             {"base": KOTM + "3A3F9D", "tall": 1.89, "across": 1.6, "scale": (.6, 1.38)}],                          # palmokeseedling01, 708
    "banana": [{"base": KOTM + "7FD0F4", "tall": 13.67, "across": 6.16, "scale": (.3, .74)},                        # bananapalm01, 312
               {"base": KOTM + "7FD0F5", "tall": 15.65, "across": 7.7, "scale": (.26, .64)}],                       # bananapalm02, 336
    "slim": [{"base": KOTM + "7FD0FA", "tall": 11.44, "across": 5.36, "scale": (.31, .97)}],                        # gkbjungletreenew14v3, 1,505: the narrowest
    "tree": [{"base": KOTM + "7FD0F9", "tall": 7.91, "across": 4.88, "scale": (.45, 1.2)},                          # gkbjungletreenew12v3, 1,179
             {"base": KOTM + "7FD0FA", "tall": 11.44, "across": 5.36, "scale": (.35, 1.14)},                        # gkbjungletreenew14v3, 1,505
             {"base": KOTM + "7FD0F8", "tall": 11.5, "across": 7.1, "scale": (.35, 1.14)}],                         # gkbjungletreenew11v3, 2,327
    "tallpalm": [{"base": KOTM + "0EB91B", "tall": 14.45, "across": 10.34, "scale": (.41, 1.32), "low": .27},       # datepalm1, 592
                 {"base": KOTM + "0E679F", "tall": 18.12, "across": 8.82, "scale": (.33, 1.05)}],                   # ctq_treepalm02, 1,732
}
TREES = {"banana", "slim", "tree", "tallpalm"}


LOWER = .69    # how much lower than asked a plant may stand to keep inside its `wide`: a way's room is worth more than its top


def choose(plant: dict) -> dict | None:
    """The held plant for one row, with the `size` it is laid at: of its kind, able to be that tall within its scales and
    inside `wide`; where none is, the one that comes nearest that height inside `wide`, down to LOWER of it."""
    t, w = float(plant.get("tall") or 0), plant.get("wide")
    able, near = [k for k in KINDS[plant["kind"]] if k.get("pot") or plant.get("bed") or not plant.get("fixture")], []
    for k in able:
        top = min(t / k["tall"], k["scale"][1] + .01, float(w) * 1.05 / k["across"] if w else 9e9)
        if top >= k["scale"][0] - .01 and top * k["tall"] >= LOWER * t:
            near.append({**k, "size": top})
    fit = [k for k in near if k["size"] * k["tall"] >= t - 1e-6]
    if fit:
        return fit[int(hashlib.sha1(str(plant["id"]).encode()).hexdigest(), 16) % len(fit)]
    if near:
        return max(near, key=lambda k: k["size"] * k["tall"])
    for k in able if w and plant.get("fixture") else ():       # a narrow pot: the least grown, hanging at most 1.2 of `wide`
        size = max(k["scale"][0], min(float(w) * 1.05 / k["across"], t / k["tall"]))
        if k["across"] * size <= float(w) * 1.2 and .6 * t <= k["tall"] * size <= 1.05 * t:
            near.append({**k, "size": size})
    return max(near, key=lambda k: k["size"] * k["tall"], default=None)


# how far each held Hist's crown reaches from its trunk at scale 1 (the 90th percentile of its model's points), units
HIST_REACH = {"King of the Murkmire.esp:035B34": 752, "King of the Murkmire.esp:035B35": 875, "King of the Murkmire.esp:0D72B7": 560,
              "King of the Murkmire.esp:0D72B8": 236, "King of the Murkmire.esp:0D72B9": 155}


def held_hist(tall: float, wide: float | None = None) -> dict:
    """The held Hist for a kit's root-tree (owner, 2026-12-23: every Hist tree is our owned model)."""
    import math

    from tools.places.kit_intake import HELD_HIST
    if wide:                                                      # the slimmest tree that serves where the kit left little room
        base = min(HELD_HIST, key=lambda b: abs(HIST_REACH[b] * tall * UNITS / HELD_HIST[b] - wide * UNITS / 2))
        return {"base": base, "size": tall * UNITS / HELD_HIST[base]}
    base = min(HELD_HIST, key=lambda b: abs(math.log(tall * UNITS / HELD_HIST[b])))
    return {"base": base, "size": tall * UNITS / HELD_HIST[base]}


def rows(plants: list[dict], place: str, space: str, hists: set[str] | frozenset = frozenset()) -> list[dict]:
    """A held plant for each row, as a row of ours; the held Hist nearest the height for an id in `hists`. The outside's `at` is in world units, a room's in metres."""
    from tools.places.draft.io import mint
    unit, bad, out = 1.0 if space == "exterior" else UNITS, [], []
    for p in plants:
        who = f"{space}: plant {p.get('id')}"
        if p.get("kind") not in KINDS:
            bad.append(f"{who}: no held plant is known for the kind {p.get('kind')!r} ({', '.join(KINDS)})")
            continue
        if p.get("fixture") == "joint" and not p.get("why"):
            bad.append(f"{who}: planted in a joint of the paving, and does not say where the space's record marks it (`why`)")
            continue
        k = held_hist(float(p["tall"]), p.get("wide")) if p["id"] in hists else choose(p)
        if k is None:
            bad.append(f"{who}: no held {p['kind']} is {p.get('tall')} m tall" + (f" within {p['wide']} m" if p.get("wide") else "")
                       + (" in a pot" if p.get("fixture") else ""))
            continue
        size = k["size"]
        turn = p.get("turn")
        spin = -float(turn) if turn is not None else int(hashlib.sha1(f"{p['id']}/turn".encode()).hexdigest(), 16) % 6283 / 1000
        x, y, z = (float(v) * unit for v in p["at"])
        out.append({"id": mint(place, "kit-plant", space, str(p["id"])), "edid": None, "base": k["base"],
                    "kind": "tree" if p["kind"] in TREES else "plant",
                    "pos": [round(x, 2), round(y, 2), round(z - k.get("low", 0) * size * UNITS, 2)], "rot": [0, 0, round(spin, 5)],
                    "scale": round(size, 3), "layer": "place", "flags": [], "seat": {"mode": "free"},
                    "kit": {"plant": p["id"], "grows": p["kind"], "in": p.get("fixture") or "earth"}})
    if bad:
        raise SystemExit("\n".join(bad))
    return out


RING, RIM, SIDES = (.4, .8, 1.2, 1.6, 2.4), .04 * UNITS, 4     # how far out a bed's rim is looked for (m), how high it is, on how many sides of 8


def paved(live: list[dict], bases: dict) -> list[tuple[dict, str]]:
    """(plant, paving piece) for each tree, bush, fern or tuft of ours whose foot is under a road's, lane's or yard's own
    paving or within a hand over it: it would stand in the unbroken stone. By the paving's real triangles."""
    from tools.places.draft.fires import _world
    from tools.places.kit_land import is_paving
    from tools.places.own_bases import KIT_STATICS
    plants = [r for r in live if r.get("kind") == "tree" and not (r.get("kit") or {}).get("plant") and r.get("base") not in KIT_STATICS and not r.get("removed")]
    if not plants:
        return []
    F, on = np.array([r["pos"] for r in plants], float), {}
    for q in live:
        t = KIT_STATICS.get(q.get("base"))
        if not t or q.get("removed") or not is_paving(t):
            continue
        reach = float(q.get("scale") or 1) * float(np.hypot(*np.abs(np.array(t["bounds"], float)[:, :2]).max(0)))
        near = [i for i in np.flatnonzero(np.hypot(*(F[:, :2] - q["pos"][:2]).T) < reach) if i not in on]
        W = _world(q, bases) if near else None
        if W is None:
            continue
        n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])
        W = W[n[:, 2] > .7 * np.linalg.norm(n, axis=1).clip(1e-9)]
        lo, hi = W.min(1), W.max(1)
        for i in near:
            x, y, z = F[i]
            a, b, c = W[(lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= y) & (hi[:, 1] >= y)].transpose(1, 0, 2)
            d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
            u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
            v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
            top = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[(u >= 0) & (v >= 0) & (u + v <= 1)]
            if ((top > z - 14) & (top < z + 45)).any():
                on[i] = t["kit"]
    return [(plants[i], k) for i, k in sorted(on.items())]


def footing(live: list[dict], bases: dict, where: str = "") -> list[str]:
    """Each kit plant whose foot is on paving or a floor, by the first real triangle under it: one in a pot has that pot
    under it, one in open earth has nothing the kit built but its own soil, and one in a bed that is `built in` has a rim round it."""
    from tools.places import xform
    from tools.places.draft.fires import _world
    from tools.places.look.outline import earth_tris
    from tools.places.own_bases import KIT_STATICS
    from tools.places.signhang import _ray_mesh
    out, down, world = [], np.array([0.0, 0.0, -1.0]), {}
    plants = [r for r in live if (r.get("kit") or {}).get("plant") and not r.get("removed")]
    held = [r for r in live if r.get("base") in KIT_STATICS and not r.get("removed")] if plants else []
    for r in plants:
        inn, who = r["kit"].get("in") or "earth", f"plant {r['id']}{where}"
        if inn == "joint":
            continue
        low = next((k.get("low", 0) for ks in KINDS.values() for k in ks if k["base"] == r["base"]), 0)
        foot = np.asarray(r["pos"], float) + [0, 0, low * float(r.get("scale") or 1) * UNITS]
        near, span = [], RING[-1] * UNITS + 1
        for q in held:
            b = KIT_STATICS[q["base"]]["bounds"]
            if math.dist(q["pos"][:2], foot[:2]) > float(q.get("scale") or 1) * max(math.hypot(x, y) for x in (b[0][0], b[1][0]) for y in (b[0][1], b[1][1])) + span:
                continue
            if q["id"] not in world:
                world[q["id"]] = _world(q, bases)
            W = world[q["id"]]
            if W is not None:
                lo, hi = W.min(1), W.max(1)
                W = W[((lo[:, :2] <= foot[:2] + span) & (hi[:, :2] >= foot[:2] - span)).all(1)]
                if len(W):
                    near.append((KIT_STATICS[q["base"]]["kit"], W))

        def soils(at, wide: float):
            """The bare earth of the kit's own ground about a foot: a bed's or a terrace's soil is a shape of the piece itself."""
            for q in held:
                T = earth_tris(str((bases.get(q["base"]) or {}).get("model"))) if q["id"] in world and math.dist(q["pos"][:2], at[:2]) < 3000 else None
                if T is not None:
                    m = np.asarray(xform.matrix(q["pos"], q.get("rot") or [0, 0, 0], q.get("scale", 1.0)), float)
                    W = (T.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3, 3)
                    yield W[((W.min(1)[:, :2] <= at[:2] + wide) & (W.max(1)[:, :2] >= at[:2] - wide)).all(1)]

        def under(x: float, y: float, up: float) -> tuple[float, str] | None:
            hits = [(d, key) for key, W in near if (d := _ray_mesh(np.array([x, y, foot[2] + up]), down, W)) is not None]
            return (foot[2] + up - min(hits)[0], min(hits)[1]) if hits else None
        at = under(foot[0], foot[1], 14.0)
        on = at if at and at[0] >= foot[2] - 14.0 else None       # what it stands on, within a hand of its foot
        if inn == "earth":
            if on and not any(abs(foot[2] + 14.0 - d - on[0]) < 1.0 for W in soils(foot, span) if (d := _ray_mesh(np.array([*foot[:2], foot[2] + 14.0]), down, W)) is not None):
                out.append(f"{who}: its foot is on {on[1]}, which the kit built: a plant stands on bare earth, in a pot or a bed, "
                           f"never on paving or a floor")
        elif not on:
            out.append(f"{who}: nothing within a hand under its foot; `at` in the kit's `plants` is the soil in {inn}")
        elif inn != "built in":
            beside = {key for key, W in near if key == inn and (d := _ray_mesh(np.array([*foot[:2], foot[2] + 14.0]), down, W)) is not None and d <= 28.0}
            if on[1] != inn and not beside:                       # a gutter or a slab's lip that runs on over its bed's soil is the kit's
                out.append(f"{who}: its foot is on {on[1]}, not in its {inn}")
        else:
            ways = [(math.cos(a), math.sin(a)) for a in np.arange(8) * math.pi / 4]
            rims = sum(any((h := under(foot[0] + c * d * UNITS, foot[1] + s * d * UNITS, 60.0)) is None or abs(h[0] - on[0]) > RIM
                           for d in RING) for c, s in ways)
            if rims < SIDES:
                out.append(f"{who}: its foot is on the open floor of {on[1]}, with no bed's rim round it")
    return out + [f"plant {r['id']}{where}: it grows out of the paving of {k}: a plant at a road's foot stands on the earth beside it "
                  f"(python -m tools.places.kit_plants <place> --off-paving)" for r, k in paved(live, bases)]


def outside(draft: Path, place: str, prefixes: list[str] | None = None, exclude: list[str] | None = None) -> list[dict]:
    """The outdoor plants of a kit's draft; those with a `section` only where the place's sections take it."""
    from tools.places.kit_intake import in_sections
    f = draft / "plants.json"
    got = json.loads(f.read_text()) if f.exists() else []
    meta = ROOT / "newworld" / "places" / place / "place.json"
    kit = (json.loads(meta.read_text()).get("kit") or {}) if meta.exists() else {}
    hists = set(kit.get("hists") or [])
    got = [x for x in got if x["id"] not in set(kit.get("plants_out") or [])]          # taken out here for good (`doorways`)
    if lost := hists - {x["id"] for x in got}:
        raise SystemExit(f"{place}: place.json's kit.hists lists plants the kit no longer has: {sorted(lost)}")
    return rows([x for x in got if not (prefixes and x.get("section")) or in_sections(x["section"], prefixes, exclude or [])],
                place, "exterior", hists)


def eased(p: dict, within) -> dict | None:
    """The plant `p` turned, or else smaller by up to three tenths and turned, so that `within(row)` counts no more leaves
    in the doorway than a stray one; None when none of these serves."""
    for size in (1.0, .85, .7):
        for k in range(12):
            q = {**p, "rot": [0, 0, round((float(p["rot"][2]) + k * math.pi / 6) % (2 * math.pi), 5)], "scale": round(p["scale"] * size, 3)}
            if not within(q):
                return q
    return None


def doorways(place: str) -> tuple[int, list[str]]:
    """Every kit plant whose leaves hang in a street door, or stand before the face of a player who has just stepped out of a room
    (`doors.arrivals_outside`), turned or made smaller where it stands until they do not (its
    pot is the kit's and stays); one that cannot be is taken out, and stays out at the next taking-in (place.json `kit.plants_out`). (how many were eased, the ids taken out)"""
    from tools.places.draft import doorplants, doors
    from tools.places.hands import write_rows
    refs, bases, _ = doors.place_inputs(place)
    leaves, by_id = doors.load_doors(refs), {r["id"]: r for r in refs}
    frames = [(np.array(d["pos"][:2], float), fr) for d in leaves if (fr := doorplants._frame(d, bases)) is not None]

    pdir = ROOT / "newworld" / "places" / place / "spaces"
    ways = [(g.parent.name, {"id": r["id"], "door": r["door"]}) for g in sorted(pdir.glob("*/refs.jsonl")) if g.parent.name != "exterior"
            for r in map(json.loads, filter(str.strip, g.read_text().splitlines())) if (r.get("door") or {}).get("to_space") == "exterior" and r["door"].get("to_pos")]

    def faces(r) -> bool:
        return r.get("kind") == "tree" and bool(doors._faced([w for w in ways if math.dist(w[1]["door"]["to_pos"][:2], r["pos"][:2]) < 800], [r], bases, None))

    def within(r):
        if faces(r):
            return True
        near = [fr for at, fr in frames if np.hypot(*(at - r["pos"][:2])) < doorplants.REACH]
        P = doorplants.cloud(r, bases) if near else None
        return P is not None and any(doorplants.in_doorway(P, fr) >= doorplants.POINTS for fr in near)
    new, out = {}, []
    for i in {x["plant"] for x in doorplants.found(refs, [], set(), bases)} | {r["id"] for r in refs if (r.get("kit") or {}).get("plant") and faces(r)}:
        if (by_id[i].get("kit") or {}).get("plant"):
            new[i] = eased(by_id[i], within)
            out += [i] if new[i] is None else []
    f = ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    there = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    write_rows(f, [new.get(r["id"], r) for r in there if new.get(r["id"], r) is not None])
    _stay_out(place, [by_id[i] for i in out])
    return len(new) - len(out), sorted(out)


HAND = 10.0      # units: a foot this near the ground stands on it


def on_ground(place: str) -> tuple[int, list[str]]:
    """Every kit plant that grows from open earth stood on OUR ground: the kit stands it on the ground it drew, and beyond the
    kit's own patch ours is another (a hill, a hollow). One the kit's own piece bears (a raised bed, a terrace's soil) stays where it is. One whose spot on our ground is on or under a piece of the kit, or on a
    way in, is taken out and stays out (place.json `kit.plants_out`). (how many were moved, the ids taken out)"""
    from tools.places.draft import doors, roadway
    from tools.places.hands import write_rows
    from tools.places.own_bases import KIT_STATICS
    from tools.places.signhang import _ray_mesh
    from tools.places.draft.fires import _world
    refs, bases, land = doors.place_inputs(place)
    low = {k["base"]: k.get("low", 0) for ks in KINDS.values() for k in ks}
    roads = {tuple(at) for w in roadway.approach(place)["ways"] for at in w.get("own_plants_at") or []}
    held = [r for r in refs if r.get("base") in KIT_STATICS and not r.get("removed")]
    world: dict = {}

    def met(foot, way: float) -> float:
        """How far the nearest piece of the kit is, straight up (`way` 1) or down (-1) from a foot."""
        far = math.inf
        for q in held:
            b = KIT_STATICS[q["base"]]["bounds"]
            if math.dist(q["pos"][:2], foot[:2]) > float(q.get("scale") or 1) * max(math.hypot(x, y) for x in (b[0][0], b[1][0]) for y in (b[0][1], b[1][1])):
                continue
            if q["id"] not in world:
                world[q["id"]] = _world(q, bases)
            W = world[q["id"]]
            if W is not None and (d := _ray_mesh(np.array([foot[0], foot[1], foot[2] - way]), np.array([0.0, 0.0, way]), W)) is not None:
                far = min(far, d)
        return far
    moved, out = {}, set()
    for r in refs:
        k = r.get("kit") or {}
        if not k.get("plant") or r.get("removed") or (k.get("in") or "earth") != "earth":
            continue
        dip = low.get(r["base"], 0) * float(r.get("scale") or 1) * UNITS
        z = float(land.height(*r["pos"][:2]))
        if tuple(round(v) for v in r["pos"][:2]) in roads:
            out.add(r["id"])
        elif abs(r["pos"][2] + dip - z) > HAND and met((*r["pos"][:2], r["pos"][2] + dip), -1.0) > HAND:
            if met((*r["pos"][:2], z), 1.0) < math.inf:
                out.add(r["id"])
            else:
                moved[r["id"]] = {**r, "pos": [*r["pos"][:2], round(z - dip, 2)]}
    stood = [moved.get(r["id"], r) for r in refs if r["id"] not in out]
    out |= {line.split()[1].rstrip(":") for line in footing(stood, bases) if "which the kit built" in line}
    by_id = {r["id"]: r for r in refs}
    f = ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    write_rows(f, [moved.get(r["id"], r) for r in map(json.loads, filter(str.strip, f.read_text().splitlines())) if r["id"] not in out])
    _stay_out(place, [by_id[i] for i in out])
    return len(set(moved) - out), sorted(out)


def _stay_out(place: str, rows: list[dict]) -> None:
    """The kit's own plants among these are not taken in again; what we planted in a street (`layout`) is its street's to grow again."""
    plants = [r["kit"]["plant"] for r in rows if not r.get("layout")]
    if plants:
        pf = ROOT / "newworld" / "places" / place / "place.json"
        d = json.loads(pf.read_text())
        d["kit"]["plants_out"] = sorted({*(d["kit"].get("plants_out") or []), *plants})
        pf.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    from tools.places.hands import write_rows
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_plants", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("place")
    a.add_argument("--draft", type=Path)
    a.add_argument("--rooms")
    a.add_argument("--write", action="store_true")
    a.add_argument("--off-paving", action="store_true", help="take out each tree, bush, fern or tuft of ours that grows out of paving")
    a.add_argument("--doorways", action="store_true", help="turn, shrink or take out each outside plant whose leaves hang in a door")
    a.add_argument("--ground", action="store_true", help="stand each outside plant that grows from open earth on our ground, after every change of it")
    q = a.parse_args(argv)
    if q.off_paving:
        from tools.places.draft import doors
        refs, bases, _ = doors.place_inputs(q.place)
        out = {r["id"]: k for r, k in paved(refs, bases)}
        f = ROOT / "newworld" / "places" / q.place / "spaces" / "exterior" / "refs.jsonl"
        write_rows(f, [r for r in (json.loads(line) for line in f.read_text().splitlines() if line.strip()) if r["id"] not in out])
        print(f"{q.place}: {len(out)} plants that grew out of paving taken out: {' '.join(sorted(out))}")
        return 0
    if q.ground:
        n, gone = on_ground(q.place)
        print(f"{q.place}: {n} plants stood on our ground, {len(gone)} taken out (on or under the kit's pieces, or on a way in): {' '.join(gone)}")
        return 0
    if q.doorways:
        n, gone = doorways(q.place)
        print(f"{q.place}: {n} plants turned or made smaller clear of the doors, {len(gone)} taken out: {' '.join(gone)}")
        return 0
    total = 0
    for d in sorted((ROOT / "newworld" / "places" / q.place / "spaces").iterdir()):
        if d.name == "exterior":
            if not q.draft:
                continue
            new = outside(q.draft, q.place)
        else:
            room = room_dir(q.place, d.name) if not q.rooms or d.name in q.rooms.split(",") else None
            if room is None:
                continue
            new = rows(json.loads((room / "room.json").read_text()).get("plants") or [], q.place, d.name)
        there = [json.loads(line) for line in (d / "refs.jsonl").read_text().splitlines() if line.strip()]
        rest = [r for r in there if r.get("layout") or not (r.get("kit") or {}).get("plant")]
        total += len(new)
        print(f"{d.name:28} plants {len(new):4}")
        if q.write:
            write_rows(d / "refs.jsonl", rest + new)
    print(f"{total} rows" + ("" if q.write else " (nothing written)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
