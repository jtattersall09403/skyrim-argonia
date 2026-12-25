"""A stall is someone's (place-design, "Stalls"; place-npcs, "A shop that works"; place-stock, goods on a stall): every
market stall or counter we lay or keep has a service-giver whose day stands at it in trading hours, and a kept stall
has goods on it (an item, or a clutter piece shown as one: a prop book, a jar). Skyrim's market stalls are each a trader's (Whiterun's Carlotta, Anoriath, Fralia; Riften's Brand-Shei,
Marise, Grelka): the stall, its goods and its keeper by day are one thing.

`faults(spaces, bases, folk)`: for each stall (a market stand, a market stall, a counter set piece) in any space, the
service-givers (a person with a service: a trader, an innkeeper) whose work stop of the day stands within KEEP of the
stall in the same space; a stall with none fails ("no one keeps it"), and a kept stall with no item (a food, a potion,
an ingredient, a weapon, armour, a book, a misc item) within its footprint fails ("bare"), and so does a kept stall
of ours in the open with no trade sign (a row named SIGN) within SIGN; and a keeper whose day takes them from the
stall inside its trading hours (`away`). `post_faults`: the seller behind the counter, the buyers' side open.
"""
from __future__ import annotations

import math
import re

STALL = re.compile(r"market ?stand|marketstall|/counterset/", re.I)
ITEM = {"ALCH", "INGR", "MISC", "WEAP", "ARMO", "BOOK", "AMMO", "SLGM", "SCRL", "KEYM",       # the catalogue's types
        "Ingestible", "Ingredient", "MiscItem", "Weapon", "Armor", "Book", "Ammunition", "SoulGem", "Scroll", "Key"}  # a source's
KEEP = 400.0      # a keeper's work stop this near the stall's origin
REACH = 160.0     # an item this near the stall's origin, across, lies on it
SIGN = 700.0      # a kept stall's trade sign this near it (10 m: the streets check's A6 reach)
HIGH = 260.0      # and no higher over its origin than this


def _ours(r: dict) -> bool:
    return not any(t in r["id"] for t in (".esp:", ".esm:", ".esl:"))


def stalls(rows: list[dict], bases: dict) -> list[dict]:
    return [r for r in rows if r.get("pos") and not r.get("removed")
            and STALL.search(f"{(bases.get(r.get('base')) or {}).get('edid') or ''} "
                             f"{(bases.get(r.get('base')) or {}).get('model') or ''}")]


def keepers(stall: dict, space: str, folk: list[dict], at_pos) -> list[str]:
    """The people with a service whose work stop stands at the stall."""
    out = []
    for p in folk:
        if not p.get("services"):
            continue
        for s in p.get("routine") or []:
            at = s.get("at") or {}
            if s.get("kind") != "work" or at.get("space", "exterior") != space:
                continue
            pos = at_pos(at)
            if pos is not None and math.dist(pos[:2], stall["pos"][:2]) <= KEEP:
                out.append(p.get("name") or p["id"])
                break
    return out


def away(stall: dict, space: str, folk: list[dict], at_pos) -> list[str]:
    """A keeper's day that takes them from the stall inside its trading hours (from their first hour at it to their
    last): a scene's spot, a walk or a meal between two shifts leaves the stall unkept and the buyer without a seller."""
    out = []
    for p in folk:
        if not p.get("services"):
            continue
        stops = p.get("routine") or []
        at = [s for s in stops if s.get("kind") == "work" and (s.get("at") or {}).get("space", "exterior") == space
              and (pos := at_pos(s["at"])) is not None and math.dist(pos[:2], stall["pos"][:2]) <= KEEP]
        if not at:
            continue
        first, last = min(s["start"] for s in at), max(s["start"] + s["hours"] for s in at)
        for s in stops:
            if s in at or not (first <= s["start"] < last):
                continue
            pos = at_pos(s.get("at") or {}) if (s.get("at") or {}).get("space", "exterior") == space else None
            if pos is not None and math.dist(pos[:2], stall["pos"][:2]) <= KEEP:
                continue                                                          # a meal eaten at the stall leaves it kept
            out.append(f"{p.get('name') or p['id']} leaves it at {s['start']}:00 for {s.get('kind')} "
                       f"({(s.get('why') or (s.get('at') or {}).get('space') or '')[:60]}) inside its hours {first} to "
                       f"{last}: a keeper keeps the stall all its trading hours (a scene meets them after closing)")
    return out


def faults(spaces: dict[str, list[dict]], bases: dict, folk: list[dict]) -> list[str]:
    out = []
    for space, rows in spaces.items():
        by_id = {r["id"]: r for r in rows}

        def at_pos(at, by_id=by_id):
            if at.get("pos"):
                return at["pos"]
            r = by_id.get(at.get("ref"))
            return r["pos"] if r and r.get("pos") else None
        items = [r for r in rows if r.get("pos") and not r.get("removed")
                 and ((bases.get(r.get("base")) or {}).get("type") in ITEM
                      or (bases.get(r.get("base")) or {}).get("kind") == "clutter")]   # a thing on show, a prop book among them
        for st in stalls(rows, bases):
            who = keepers(st, space, folk, at_pos)
            out += [f"stall {st['id']}: {x}" for x in away(st, space, folk, at_pos)]
            if not who:
                if _ours(st) or space == "exterior":
                    out.append(f"stall {st['id']} in {space}: no one keeps it (no service-giver's work stop within "
                               f"{KEEP:.0f}): give it a seller by the design table, or take it away")
                continue
            on = [i for i in items if math.dist(i["pos"][:2], st["pos"][:2]) <= REACH
                  and -10 <= i["pos"][2] - st["pos"][2] <= HIGH]
            if not on:
                out.append(f"stall {st['id']} in {space}: kept by {', '.join(who)} but bare (no goods within "
                           f"{REACH:.0f}): lay the seller's goods on it (place-stock)")
            kit_city = any((r.get("kit") or {}).get("section") for r in rows)     # its signs are its kit's: none of ours is
            if space == "exterior" and _ours(st) and not kit_city and not any("SIGN" in r["id"] and r.get("pos")
                                                             and math.dist(r["pos"][:2], st["pos"][:2]) <= SIGN for r in rows):
                out.append(f"stall {st['id']}: kept by {', '.join(who)} with no trade sign within {SIGN:.0f}: hang the "
                           f"trade's mark from the palette by it (place-signs)")
    return out


RING = 100.0      # a stall seller's ring: Skyrim's sit at their stall's marker (0) or keep within 100 of it
OURS = re.compile(r"marketstall|rimstall", re.I)    # our own stalls: the front is -y, the seller's side +y; a RimStall is sold across either way
FRONT = 140.0     # the least open ground before a stall (2 m), read at CHEST so that the wares set out before it do not count
CHEST = 100.0


def post_faults(spaces: dict[str, list[dict]], bases: dict, folk: list[dict]) -> list[str]:
    """A stall's seller stands behind its counter and its buyers before it: every work stop of a seller at one of our
    stalls outdoors is on the seller's side, within the stall's breadth and an arm of its back; its ring is no wider
    than RING; and the stall's front has open ground, not a wall (Gideon F023: a ring of 256 set the fish seller in the
    street, at a stall whose front looked into a house)."""
    from tools.places.signhang import _mesh, _ray_mesh
    out = []
    rows = [r for r in spaces.get("exterior") or [] if r.get("pos") and not r.get("removed")]
    def model(r): return str((bases.get(r.get("base")) or {}).get("model") or "")
    pitched = [r for r in rows if "ArgoniaOwn.esp" in str(r.get("base")) and OURS.search(model(r).replace("\\", "/").rsplit("/", 1)[-1])]
    kept: dict = {}
    for p in folk if pitched else ():
        for s in p.get("routine") or [] if p.get("services") else ():
            at = s.get("at") or {}
            if s.get("kind") != "work" or at.get("space", "exterior") != "exterior" or not at.get("pos"):
                continue
            st = min(pitched, key=lambda r: math.dist(r["pos"][:2], at["pos"][:2]))
            if math.dist(st["pos"][:2], at["pos"][:2]) <= KEEP and (p["id"], tuple(at["pos"])) not in kept:
                kept[p["id"], tuple(at["pos"])] = (p, at, st)
    for p, at, st in kept.values():
        who, h, b = p.get("name") or p["id"], (st.get("rot") or [0, 0, 0])[2], (bases.get(st["base"]) or {}).get("bounds")
        back, side = (math.sin(h), math.cos(h)), (math.cos(h), -math.sin(h))
        d = [at["pos"][k] - st["pos"][k] for k in (0, 1)]
        x, y = d[0] * side[0] + d[1] * side[1], d[0] * back[0] + d[1] * back[1]
        half, deep = (max(abs(b[0][0]), abs(b[1][0])), max(abs(b[0][1]), abs(b[1][1]))) if b else (100.0, 70.0)
        either = "rimstall" in model(st).lower()
        fix = "set it by `python -m tools.places.placing streets <place> <space> --people`, or by hand on the seller's side"
        if float(at.get("radius") or 0) > RING:
            out.append(f"seller {who}: their work stop at stall {st['id']} has a ring of {at['radius']}: over {RING:.0f} the "
                       f"game stands them in the street before it; 48")
        if abs(x) > half or abs(y) > deep + 60 or (y <= 0 and not either):
            out.append(f"seller {who}: stands {abs(y):.0f} {'behind' if y > 0 else 'before'} and {abs(x):.0f} along stall "
                       f"{st['id']}, not behind its counter: {fix}")
            continue
        if either and abs(y) < deep:
            out.append(f"seller {who}: stands in the counter of stall {st['id']}: {fix}")
        way = -1.0 if y > 0 else 1.0        # the buyers' side
        f = (back[0] * way, back[1] * way, 0.0)
        near = [r for r in rows if r is not st and not r.get("layout") and math.dist(r["pos"][:2], st["pos"][:2]) < 4000]
        open_ = {1.0: [math.inf] * 3, -1.0: [math.inf] * 3}
        import numpy as np
        for r in near:
            if (bases.get(r.get("base")) or {}).get("type") in ITEM or (W := _mesh(r, bases)) is None:
                continue
            for sgn in open_:
                n = np.array([f[0] * sgn, f[1] * sgn, 0.0])
                for i, k in enumerate((-0.6, 0.0, 0.6)):
                    o = np.array([st["pos"][0] + n[0] * deep + side[0] * half * k, st["pos"][1] + n[1] * deep + side[1] * half * k, st["pos"][2] + CHEST])
                    if (W[..., :2].max((0, 1)) < np.minimum(o, o + n * FRONT * 3)[:2]).any() or (W[..., :2].min((0, 1)) > np.maximum(o, o + n * FRONT * 3)[:2]).any():
                        continue
                    t = _ray_mesh(o, n, W)
                    open_[sgn][i] = min(open_[sgn][i], t if t is not None else math.inf)
        before, behind = (sorted(open_[k])[1] for k in (1.0, -1.0))      # over most of its breadth
        if before < FRONT < behind:
            out.append(f"stall {st['id']} of {who} looks into a wall {before:.0f} units before it, its open side at the "
                       f"seller's back: turn it (`python -m tools.places.placing streets <place> <space>` turns it)")
    return out


FACE = 40.0       # a body's length: what stands nearer than this in front of a keeper's marker is a wall in their face
EYE = 100.0       # the height over the marker the look is taken at (a body's chest)
WAIST = 50.0      # a counter's height band: a counter lean marker leans on a counter this high in front of it, within
                  # FACE (Skyrim's lean spots stand 21 to 24 from their counter's near edge, the counter 63 deep, so a
                  # buyer talks from about 105 away; one leaning on nothing leans into a buyer's face, F115)


def facing_faults(spaces: dict[str, list[dict]], bases: dict, folk: list[dict]) -> list[str]:
    """A service-giver's post that is a marker of ours (a counter or idle marker their work stop names) looks out over
    the room a buyer comes in from: nothing solid within FACE in front of it at chest height, read along the marker's
    facing against the real triangles of what stands in the room (a seller nose to a wall or a post, back to the
    buyer, is the fault); a counter lean marker has its counter within FACE in front at waist height. A post that is
    a point or a wide sandbox has no facing and is not read."""
    import numpy as np

    from tools.places.signhang import _mesh, _ray_mesh
    out = []
    for p in folk:
        if not p.get("services"):
            continue
        refs = {(s.get("at") or {}).get("ref") for s in p.get("routine") or [] if s.get("kind") == "work"} - {None}
        for space, rows in spaces.items():
            by = {r["id"]: r for r in rows}
            for ref in refs:
                m = by.get(ref)
                if m is None or not _ours(m) or "marker" not in ((bases.get(m.get("base")) or {}).get("edid") or "").lower():
                    continue
                h = (m.get("rot") or [0, 0, 0])[2]
                o = np.array([m["pos"][0], m["pos"][1], m["pos"][2] + EYE])
                w = np.array([m["pos"][0], m["pos"][1], m["pos"][2] + WAIST])
                d = np.array([math.sin(h), math.cos(h), 0.0])
                leans = "lean" in ((bases.get(m.get("base")) or {}).get("edid") or "").lower()
                counter = False
                for r in rows:
                    if r is m or not r.get("pos") or r.get("removed") or math.dist(r["pos"][:2], m["pos"][:2]) > 3000:
                        continue
                    if (bases.get(r.get("base")) or {}).get("type") in ITEM:
                        continue
                    W = _mesh(r, bases)
                    if W is None:
                        continue
                    t = _ray_mesh(o, d, W)
                    if t is not None and t <= FACE:
                        out.append(f"keeper {p.get('name') or p['id']}: their post {ref} in {space} faces {r['id']} "
                                   f"{t:.0f} units in front, at chest height: turn or move the marker to face the room")
                        counter = True
                        break
                    t = _ray_mesh(w, d, W) if leans and not counter else None
                    counter = counter or (t is not None and t <= FACE)
                if leans and not counter:
                    out.append(f"keeper {p.get('name') or p['id']}: their counter lean marker {ref} in {space} has no "
                               f"counter within {FACE:.0f} in front of it at waist height: it leans them over nothing "
                               f"into a buyer's face; a plain spot where there is no counter")
    return out
