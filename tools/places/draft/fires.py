"""A camp fire, as one recipe (place-interiors, "A camp fire"), laid by the stations stage for a cook fire and checked
on every place by the draft check.

A fire is a base that reads as a hearth (a ring of stones, the burner ALPAFurnWoodBurner01, or Bethesda's
Campfire01LandBurning, which carries its own rocks, logs and flame); on a base with no flame of its own, the flame
effect FXfireWithEmbersLogs01 FLAME_UP above the base; the light at the measured pair offset from the flame
(light_pairs.json); the embers' sound at the flame. What cooks is laid the Skyrim way (`cook_fire`): the pot on its
spit, the cooking stand, with Skyrim's flat cooking stone between its legs and a small flame on it under the
bowl (Skyrim's own: CookingSpitSm01 over CookingStone01 with FXfireWithEmbersLight at 0.6, 24 over the stones, under
the bowl of 37 of its pots), indoors and out, the cook at the pot's own furniture marker on its origin. Aboard a ship
or a barge nothing burns, so nothing cooks there: no pot or spit of ours aboard (no ship of Skyrim's cooks below deck;
a ship's cook works at a table, by a browse marker); a brazier on an open deck for warmth is a standing lamp, not a
cook fire (owner, #128, 2026-12-15).

The check (`faults`), on every flame but a lamp's own (a lamp, lantern, sconce or torch within LAMP_REACH): a flame
with no hearth base within REACH; a camp fire's light or embers with no flame, lamp, forge or hearth that burns by itself within REACH; a standing lamp (a brazier) with a foot on
nothing, by its real triangles; a flame on planks with no hearth under it; a pot not hung over its own flame under its bowl, a fire
spit with no fire in it, any fire, pot or spit of ours aboard a ship, and a flame's ember bed past its hearth's rim or floating over
it (`cook_faults`); a fire with nothing under it (its base more than AIR over the ground or
any deck under it).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np

HEARTH = re.compile(r"burner|campfire01land|campfire01burning|firepit|fire ?pit|hearth|stone ?ring|firering|brazier|firepot|fireplace", re.I)
BURNING = re.compile(r"campfire01(land)?burning", re.I)       # a hearth that carries its own flame
FLAME = re.compile(r"^fxfire", re.I)
CAMP_LIGHT = re.compile(r"^lightcampfire", re.I)
FORGE = re.compile(r"forge|smelter|(?<![a-z])oven|kiln", re.I)     # a fire of its own, a light or embers by it is its
SPIT = re.compile(r"cookingstand|cookingspit", re.I)
POT = re.compile(r"cookingpot|cookpot", re.I)
LAMP = re.compile(r"lamp|lantern|sconce|torch|candle|chandelier", re.I)   # a flame in its fixture is a lamp's
STANDING = re.compile(r"brazier|cavelamp|firepot|firebowl", re.I)   # a lamp that stands on its feet
FOOT = 8.0            # a standing lamp's foot this far over what is under it stands in the air
LAMP_REACH = 16.0     # a flame this near a lamp's origin is that lamp's own, not a camp fire
REACH = 64.0          # a flame's hearth base within this (its mesh's middle, across)
AIR = 24.0            # a fire's base this far over whatever is under it stands in the air
FLAME_UP = 46.0       # the flame effect over a base with none (measured on the held cook fires: burner 58, flame 104)
# the pot's bowl in its own frame: small cooking pots hang their bowl 46 ahead of the origin, where the cook's furniture
# marker stands (smallcookingpot.nif, smallcookingpotnohandle.nif, largecookingpot.nif); Skyrim's cooking stones lie
# under it (pot frame (5, 44), median of 96); neither KotM stand has any stone of its own, whatever its editor id says
BOWL = (5.0, 46.0)
BOWL_FIRE = 20.0      # a pot's flame within this of its bowl, in plan
BOWL_UP = (5.0, 45.0) # and this far over the pot's origin (Skyrim's: 23 over it)
KIT_UNDER = 12.0      # a fire the kit built has its bed sunk in its hearth: its flame starts up to this far under the feet of the stand on the rim
SPIT_FIRE = 60.0      # a fire spit's fire within this of its origin (Skyrim's: 12 to 39)
ABOARD_REACH = 150.0  # aboard, no flame or hearth of ours this near a pot
SHIP = re.compile(r"ship|barge|boat(?!man|wright|[ -]?build|[ -]?house)|galley", re.I)   # a room whose name or source says it is aboard
# a cook fire's burner and flame at the maker's scales and height (King of the Murkmire's own, measured on the burners
# of Helstrom's carried houses: burner 1.1 with FXfireWithEmbersLogs01 at 0.49, its origin 45 over the burner's, in six
# houses; 1.2 with 0.58 at 49, 1.3 with 0.6 at 51): at scale 1 the flame's ember disc is 184 across and hangs past
# the bowl's 125-unit rim
BURNER_SCALE, FIRE_SCALE, FIRE_UP = 1.1, 0.49, 45.0
BED = 40.0            # a flame model's ember bed: its triangles within this of its lowest point, in its own units
BED_RADIUS = 38.0     # the coals of Skyrim's flames at scale 1, half across (a hearth's logs flame 48, its outer 10 sparks)
BED_GAP = 6.0         # a bed's middle gap over the hearth's triangles under it, at most: the maker's beds lie 0.4 to 3.7
                      # over their burner's bowl or oven's floor (seven fires measured), a floating one 8 to 20
BED_PAST = 0.085      # the share of a bed's points past its hearth's outline, at most: a few spark quads of the maker's
                      # own lie past it (1 to 5 in a hundred over nine of his burners and ovens), a disc too big for its
                      # bowl puts 12 to 20 in a hundred past the rim
STOREY = 200.0         # a stand this far above or below a hearth is on another floor
STAND_CLEAR = 56.0    # a person's stand (a marker, a patrol point, a work or quest spot) this far from a fire's stones
                      # at least (0.8 m): nearer, the game stands them in the logs (a cook in the spit, a watch at the fire)

# the cook fire's pieces (the Argonian set the held camps use)
BURNER = "King of the Murkmire.esp:1AD5CF"      # ALPAFurnWoodBurner01: argonia/clutter/burner01.nif
FIRE = "Skyrim.esm:04318B"                      # FXfireWithEmbersLogs01
COOK_FLAME = "Skyrim.esm:033DA9"                # FXfireWithEmbersLight: the small flame Skyrim sets in a cooking ring
STONES_SCALE = 0.68                             # the stone between the legs of our stand, which stand 21 and 15 out
COOK_FLAME_SCALE = 0.41                         # Skyrim's 0.6 (37 of 43 cooking stones), as much smaller as the stone
COOK_FLAME_UP = 16.5                            # over the stones' origin: Skyrim's 24, by the same
EMBERS = "Skyrim.esm:0355A4"                    # FXFireEmbers02LP (sound)
STAND = "King of the Murkmire.esp:1AD604"       # CookingStand01WithStoneArgonian (cookingstand02.nif): the narrow one, iron alone
STONES = "Skyrim.esm:1018E2"                    # CookingStone01: a flat round stone, 53 across and 24 high
POTS = {"King of the Murkmire.esp:1AD601", "King of the Murkmire.esp:1AD602"}   # the hung pots of ours: small, without and with its chain
RING = re.compile(r"cookingstone", re.I)
OPEN = re.compile(r"campfire|burner|firepit|fire ?pit", re.I)   # an open fire: never aboard
PAIRS = Path(__file__).resolve().parents[1] / "light_pairs.json"


def _edid(r: dict, bases: dict) -> str:
    b = bases.get(r.get("base")) or {}
    return f"{b.get('edid') or ''} {(b.get('model') or '').split('/')[-1]}"


def is_flame(r: dict, bases: dict) -> bool:
    """A flame effect (never the embers' sound, which shares the FXFire name)."""
    e = _edid(r, bases).strip()
    return bool(FLAME.search(e)) and r.get("kind") != "sound" \
        and not re.match(r"fxfireembers", e, re.I)


def middle(r: dict, bases: dict) -> np.ndarray:
    """The middle of a row's model (its bounds' middle in its pose), else its origin."""
    from tools.places import xform
    b = (bases.get(r.get("base")) or {}).get("bounds")
    if b and any(any(v) for v in b):
        c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]
        return np.asarray(xform.apply(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0)), c), float)
    return np.asarray(r["pos"], float)


def light_pair(fire_base: str) -> tuple[str, list[float]] | None:
    p = (json.loads(PAIRS.read_text()).get("pairs") or {}).get(fire_base)
    return (p["light"], p["offset"]) if p else None


def _deck_top(x: float, y: float, z: float, decks: list, below: float) -> float | None:
    """The highest top of a deck piece straight under (x, y) between z - below and z + 8."""
    from tools.places.signhang import _ray_mesh
    best = None
    o = np.array([x, y, z + 8.0])
    for W in decks:
        lo, hi = W.reshape(-1, 3).min(0), W.reshape(-1, 3).max(0)
        if not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]):
            continue
        t = _ray_mesh(o, np.array([0.0, 0.0, -1.0]), W)
        if t is not None and t <= below + 8.0:
            best = max(best if best is not None else -math.inf, z + 8.0 - t)
    return best


def _world(r: dict, bases: dict):
    from tools.places import xform
    from tools.places.look.outline import model_tris
    T = model_tris((bases.get(r.get("base")) or {}).get("model"))
    if T is None or not len(T):
        return None
    m = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0)), float)
    return (T.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3, 3)


def faults(refs: list[dict], bases: dict, G, room: str | None = None, on_ship: bool = False) -> list[str]:
    """The fire faults of one space: the exterior on its ground G, or a room (`room`: its id, G None), where the floor
    is the room's own and only what cooks, smiths and burns is read; `on_ship`, a room aboard a ship or barge."""
    from tools.places.draft import bare
    if room is not None:
        return cook_faults([r for r in refs if r.get("pos") and r.get("base") and not r.get("removed")], bases,
                           f" in {room}", on_ship)
    live = [r for r in refs if r.get("pos") and r.get("base") and not r.get("removed")]
    lamps = [r for r in live if r.get("kind") != "light" and LAMP.search(_edid(r, bases))]   # a fixture, never the light it carries
    flames = [r for r in live if is_flame(r, bases)
              and not any(math.dist(r["pos"][:2], q["pos"][:2]) <= LAMP_REACH for q in lamps)]
    hearths = [r for r in live if HEARTH.search(_edid(r, bases)) or RING.search(_edid(r, bases))]
    fires = flames + [r for r in hearths if BURNING.search(_edid(r, bases))]
    decks = None
    out = []
    for f in flames:
        if (f.get("kit") or {}).get("fire"):      # on the kit's own fixture: judged below, by what lies under it
            continue
        p = np.asarray(f["pos"], float)
        h = min(hearths, key=lambda r: math.dist(middle(r, bases)[:2], p[:2]), default=None)
        if h is not None and math.dist(middle(h, bases)[:2], p[:2]) > REACH:
            h = None
        base_z = h["pos"][2] if h is not None else p[2] - FLAME_UP
        if h is None:
            out.append(f"fire {f['id']}: a flame with no hearth base (a ring of stones, a burner, a camp fire) within "
                       f"{REACH:.0f}")
        if decks is None:
            decks = [W for r in live if bare.what(r, bases.get(r["base"]) or {}) == "deck"
                     for W in [_world(r, bases)] if W is not None]
        g = G.height(p[0], p[1])
        top = _deck_top(p[0], p[1], base_z, decks, 64.0)
        if top is not None and h is None:
            out.append(f"fire {f['id']}: laid on deck planks with no hearth piece under it")
        under = max(v for v in (g, top) if v is not None) if (g is not None or top is not None) else None
        if under is None or base_z - under > AIR:
            what = "nothing" if under is None else f"{base_z - under:.0f} units of air"
            out.append(f"fire {f['id']}: nothing under it ({what} under its base at z {base_z:.0f})")
    for q in lamps:  # a standing lamp's own feet on a bearing surface, by its real triangles
        if not STANDING.search(_edid(q, bases)):
            continue
        W = _world(q, bases)
        if W is None:
            continue
        P = W.reshape(-1, 3)
        feet = P[P[:, 2] <= P[:, 2].min() + 2.0]
        feet = feet[np.unique(np.round(feet[:, :2] / 4.0), axis=0, return_index=True)[1]]   # each foot spot once
        feet = feet[np.linspace(0, len(feet) - 1, min(len(feet), 16)).astype(int)]
        if decks is None:
            decks = [W2 for r in live if bare.what(r, bases.get(r["base"]) or {}) == "deck" or r.get("kind") == "building"
                     for W2 in [_world(r, bases)] if W2 is not None]
        off = 0
        for x, y, z in feet:
            g = G.height(x, y)
            top = _deck_top(x, y, z, decks, 64.0)
            under = max(v for v in (g, top) if v is not None) if (g is not None or top is not None) else None
            off += under is None or z - under > FOOT
        if off:
            out.append(f"fire {q['id']}: a standing lamp with {off} of its {len(feet)} feet on nothing (in the air)")
    for r in live:   # a camp fire's light or its embers' sound with no flame to belong to: a fire pit with no fire
        e = _edid(r, bases)
        if not (CAMP_LIGHT.search(e) or re.match(r"fxfireembers", e.strip(), re.I)):
            continue
        # a hearth whose model Skyrim gives a light of its own burns by itself (the iron brazier ImpBrazier01)
        owners = fires + lamps + [q for q in hearths if light_pair(q["base"])] + [q for q in live if FORGE.search(_edid(q, bases))]
        if not any(math.dist(r["pos"][:2], f["pos"][:2]) <= REACH for f in owners):
            out.append(f"fire {r['id']}: a camp fire's {'light' if CAMP_LIGHT.search(e) else 'embers'} with no flame "
                       f"within {REACH:.0f}")
    return out + cook_faults(live, bases)


OWED = "cooks_owed.jsonl"   # a place's cook findings owed to its own agent when the Skyrim way became the rule


def ratchet(found: list[str], pdir: Path) -> list[str]:
    """The findings left once those owed in the place's OWED file are set aside: one row a pot or fire
    ({"key": <its row id>, "why": ...}), each struck when the place's agent relays it; a finding of a row not owed
    fails, and an owed key with no finding left is said, so the file is emptied as the pots are relaid."""
    f = pdir / OWED
    if not f.exists():
        return found
    keys = {json.loads(ln)["key"] for ln in f.read_text().splitlines() if ln.strip()}
    held = [x for x in found if any(f" {k} " in f" {x.split(':')[0]} " or f" {k} in " in f" {x}" for k in keys)]
    left = [k for k in keys if not any(k in x for x in held)]
    print(f"  fires (15): {len(held)} owed finding(s) left in {OWED}" + (f"; relaid, strike: {', '.join(sorted(left))}" if left else ""))
    return [x for x in found if x not in held]


def bowl(r: dict) -> tuple[float, float]:
    """Where a pot's bowl hangs in plan: BOWL ahead of its origin, in its own frame (the game's Z angle, +Y ahead)."""
    h = float((r.get("rot") or [0, 0, 0])[2])
    x, y = BOWL
    return (r["pos"][0] + x * math.cos(h) + y * math.sin(h), r["pos"][1] - x * math.sin(h) + y * math.cos(h))


def aboard(space: dict | None) -> bool:
    """A room aboard a ship or a barge, by its name or the source room it copies."""
    return bool(space) and bool(SHIP.search(f"{space.get('name') or ''} {space.get('copy_of') or ''}"))


def cook_faults(live: list[dict], bases: dict, where: str = "", on_ship: bool = False) -> list[str]:
    """What cooks, laid the Skyrim way, read on what we lay (a row whose id is the place's own; a carried room's pieces
    hang as their maker hung them). A pot hangs over its own flame: a flame within BOWL_FIRE of its bowl in plan and
    BOWL_UP over its origin, never a pot stood beside a burner, an oven or a camp fire. A fire spit has its fire within
    SPIT_FIRE. Aboard a ship (`on_ship`) nothing of ours burns or cooks: no flame, pot or spit. A flame of ours by a
    hearth lays its ember bed in it (bed_faults), never past the rim nor floating."""
    ours = [r for r in live if not any(t in r["id"] for t in (".esp:", ".esm:", ".esl:"))]
    hearths = [r for r in live if HEARTH.search(_edid(r, bases)) or RING.search(_edid(r, bases))]
    flames = [r for r in live if is_flame(r, bases) or BURNING.search(_edid(r, bases))]
    out = []
    for r in ours:
        e = _edid(r, bases)
        if on_ship and (is_flame(r, bases) or OPEN.search(e)):
            out.append(f"fire {r['id']}{where}: a fire aboard a ship (no ship of Skyrim's burns below deck)")
            continue
        if is_flame(r, bases) and (r.get("kit") or {}).get("fire"):
            out += kit_fire_faults(r, live, bases, where)
            continue
        if is_flame(r, bases):
            hb = min(hearths, key=lambda h: math.dist(h["pos"][:2], r["pos"][:2]), default=None)
            if hb is not None and math.dist(hb["pos"][:2], r["pos"][:2]) <= 130:
                out += bed_faults(r, hb, bases, where)
            continue
        if on_ship:
            if re.search(r"firespit", e, re.I) or POT.search(e):
                out.append(f"pot {r['id']}{where}: a cooking pot or spit aboard a ship, where nothing burns: no pot stands "
                           f"with no fire under it (owner, #128); take it out, the cook works at a table by a browse marker")
            continue
        if re.search(r"firespit", e, re.I):
            d = min((math.dist(f["pos"][:2], r["pos"][:2]) for f in flames), default=math.inf)
            if d > SPIT_FIRE:
                out.append(f"spit {r['id']}{where}: no fire in it (nearest {d:.0f} units; a fire spit stands over its "
                           f"fire, within {SPIT_FIRE:.0f})")
        elif POT.search(e):
            b = bowl(r)
            near = [f for f in flames if (-KIT_UNDER if (f.get("kit") or {}).get("fire") else BOWL_UP[0]) <= f["pos"][2] - r["pos"][2] <= BOWL_UP[1]]
            d = min((math.dist(f["pos"][:2], b) for f in near), default=math.inf)
            if d > BOWL_FIRE:
                out.append(f"pot {r['id']}{where}: not over its own fire ({'no flame under it' if d == math.inf else f'its flame {d:.0f} units from the bowl'}): "
                           f"Skyrim hangs a pot on its spit over a small fire in a ring of stones under the bowl, never "
                           f"beside a burner, an oven or a camp fire (fires.cook_fire lays it)")
    return out


def _bed(r: dict, bases: dict):
    """The world points of a flame's ember bed (the densest band of its model's lowest BED), or None."""
    from tools.places import xform
    from tools.places.look.outline import model_tris
    T = model_tris((bases.get(r.get("base")) or {}).get("model"))
    if T is None or not len(T):
        return None
    P = T.reshape(-1, 3)
    # the disc is where most of the model's points lie low down: the 5-unit band holding most points of its lowest
    # BED, and BED / 4 either side of it (a spark's quad below or beside it is no part of the bed)
    low = P[P[:, 2] <= P[:, 2].min() + BED]
    z = np.floor(low[:, 2] / 5.0) * 5.0
    vals, n = np.unique(z, return_counts=True)
    mid = float(vals[int(np.argmax(n))]) + 2.5
    P = P[np.abs(P[:, 2] - mid) <= BED / 4]
    P = P[np.unique(np.round(P[:, :2] / 3.0), axis=0, return_index=True)[1]]   # each spot of the disc once
    m = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0)), float)
    return P @ m[:3, :3].T + m[:3, 3]


def bed_faults(f: dict, h: dict, bases: dict, where: str = "") -> list[str]:
    """A flame's ember bed lies in its hearth, by both meshes' real triangles: no more than BED_PAST of the bed's points
    beyond the hearth's outline in plan (past a burner's rim or a ring's stones), and the bed's middle gap down to the hearth's triangles
    under it at most BED_GAP (a disc floating in an oven's arch fails)."""
    from tools.places.signhang import _ray_mesh
    B, H = _bed(f, bases), _world(h, bases)
    if B is None or H is None:
        return []
    P = H.reshape(-1, 3)
    c = P[:, :2].mean(axis=0)
    ang = lambda q: (np.degrees(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0])) // 10).astype(int) % 36
    reach = np.zeros(36)
    np.maximum.at(reach, ang(P), np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]))
    reach = np.maximum(reach, np.maximum(np.roll(reach, 1), np.roll(reach, -1)))   # the outline between two bins
    rb = np.hypot(B[:, 0] - c[0], B[:, 1] - c[1])
    past = rb - reach[ang(B)]
    out = []
    if (past > 1.0).mean() > BED_PAST:
        out.append(f"fire {f['id']}{where}: its ember bed reaches {past.max():.0f} units past its hearth {h['id']}'s "
                   f"outline ({int((past > 1.0).sum())} of {len(B)} points): it hangs in the air past the rim "
                   f"(cook_fire lays the maker's burner {BURNER_SCALE:g} and flame {FIRE_SCALE:g})")
    gaps = [g for g in (_ray_mesh(np.array([x, y, z + 1.0]), np.array([0.0, 0.0, -1.0]), H) for x, y, z in B)
            if g is not None]
    if gaps and float(np.median(gaps)) - 1.0 > BED_GAP:
        out.append(f"fire {f['id']}{where}: its ember bed floats {float(np.median(gaps)) - 1.0:.0f} units over its "
                   f"hearth {h['id']} (the maker's lie within {BED_GAP:g}): set it on the hearth's floor")
    return out


def kit_fire_faults(f: dict, live: list[dict], bases: dict, where: str = "") -> list[str]:
    """A kit's fire (tools/places/kit_fires.py) lies on what the kit built for it, a fixture or a part of a whole
    building, by the real triangles of everything about it: its bed neither over the surface nor sunk in it by more than
    BED_GAP, and no more than an eighth of the bed's rim past the edge of what holds it. A part of the bed behind a
    hearth's wall or a bowl's rim is hidden, so it counts as held. A candle's wick stands on its wax or in its oil; a
    torch hangs on its wall with nothing under it."""
    from tools.places import xform
    from tools.places.signhang import _ray_mesh
    burns = (f.get("kit") or {}).get("burns")
    if burns in ("torch", "smoke"):
        return []
    p, r = np.asarray(f["pos"], float), 2.0 if burns == "candle" else BED_RADIUS * float(f.get("scale") or 1.0)
    from tools.places.placing.hung import frames
    near, hangs = [], []
    for q in live:
        b = (bases.get(q.get("base")) or {}).get("bounds")
        if q is f or q.get("kind") in ("light", "sound", "marker", "actor") or is_flame(q, bases) or not b:
            continue
        m = np.asarray(xform.matrix(q["pos"], q.get("rot") or [0, 0, 0], q.get("scale", 1.0)), float)
        c = np.array([[b[i][0], b[j][1], b[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float) @ m[:3, :3].T + m[:3, 3]
        if (c.min(0) - 8 <= p + [r, r, 0]).all() and (c.max(0) + 8 >= p - [r, r, 0]).all():
            W = _world(q, bases)
            if W is not None:
                lo, hi = W.min(1), W.max(1)
                near.append(W[((lo[:, :2] <= p[:2] + r) & (hi[:, :2] >= p[:2] - r)).all(1)])
                hangs.append(q["base"] in frames())
    built = [w for w, h in zip(near, hangs) if not h]      # a pot made to hang over the flame has the flame about it
    W = np.concatenate(near) if near else np.zeros((0, 3, 3))
    if not len(W):
        return [f"fire {f['id']}{where}: nothing under it"]
    spots = [p] if burns == "candle" else [p] + [p + [r * s * math.cos(a), r * s * math.sin(a), 0] for s in (.5, 1.0) for a in np.arange(8) * math.pi / 4]
    up = [None if t is None else 14.0 - t for t in (_ray_mesh(s + [0, 0, 14.0], np.array([0.0, 0.0, -1.0]), W) for s in spots)]
    past = 0
    for s, u in list(zip(spots, up))[9:]:
        if u is None or u < -3 * BED_GAP:
            t = _ray_mesh(p + [0, 0, 4.0], (s - p) / r, W)
            past += t is None or t > r
    held = [u for u in up if u is not None]
    mid = float(np.median(held)) if held else -math.inf
    if mid < -BED_GAP or mid > BED_GAP:
        return [f"fire {f['id']}{where}: its bed lies {abs(mid):.0f} units {'over' if mid < 0 else 'inside'} what the kit built "
                f"for it; `at` in the kit's `fires` is the surface of the bed"]
    from tools.places.kit_fires import KINDS
    high = max((k.get("high", 0) for k in KINDS.values() if k.get("flame") == f["base"]), default=0) * float(f.get("scale") or 1.0)
    logs = max(.45 * high, 20.0)      # the kit's own logs stand in the foot of the flame, up to 0.3 m
    roof = _ray_mesh(p + [0, 0, logs], np.array([0.0, 0.0, 1.0]), np.concatenate(built)) if high and built else None
    if roof is not None and roof + logs < high:
        return [f"fire {f['id']}{where}: its flame, {high:.0f} units high, comes out through what stands {roof + logs:.0f} over its bed; "
                f"a low mouth takes the kind `cook` or a narrower bed"]
    return [f"fire {f['id']}{where}: its bed is wider than what holds it ({past} of 8 points of its rim hang free); the kit's "
            f"`width` is measured inside the rim"] if past > 1 else []


def cook_fire(place_id: str, tag: str, at, ground_z: float, heading: float, bases: dict, pot_base: str) -> list[dict]:
    """The rows of one cook fire laid the Skyrim way: the cooking stand and the
    pot on the same origin at `at` (x, y) on the floor `ground_z`, facing `heading` (radians, the game's Z angle), where
    the cook stands at the pot's own furniture marker; the cooking stone under the bowl and the small flame
    (COOK_FLAME at COOK_FLAME_SCALE) on it, its light at the pair offset and the embers' sound. The pot's row comes last."""
    x, y = float(at[0]), float(at[1])

    def row(part: str, base: str, kind: str, pos, rot=(0.0, 0.0, 0.0)) -> dict:
        return {"id": f"{place_id}.COOKFIRE{tag}{part}", "base": base, "kind": kind,
                "pos": [round(float(v), 2) for v in pos], "rot": [round(float(a) % (2 * math.pi), 5) for a in rot],
                "scale": 1.0, "layer": "place", "flags": [], "seat": {"mode": "free", "dz": 0.0},
                "why": "the cook fire, the Skyrim way: the pot on its stand over a small fire on its cooking stone",
                "tier": "AGENT_INVENTED"}
    pot = row("POT", pot_base, "furniture", (x, y, ground_z), (0.0, 0.0, heading))
    fx, fy = bowl(pot)
    fz = ground_z + COOK_FLAME_UP
    rows = [row("STAND", STAND, "clutter", (x, y, ground_z), (0.0, 0.0, heading)),
            row("STONES", STONES, "static", (fx, fy, ground_z)),
            row("FIRE", COOK_FLAME, "other", (fx, fy, fz))]   # an effect, no solid: it burns under the pot
    rows[-1]["scale"], rows[-2]["scale"] = COOK_FLAME_SCALE, STONES_SCALE
    pair = light_pair(COOK_FLAME) or light_pair(FIRE)
    if pair:
        rows.append(row("LIGHT", pair[0], "light", (fx + pair[1][0], fy + pair[1][1], fz + pair[1][2])))
    rows.append(row("EMBERS", EMBERS, "sound", (fx, fy, fz)))
    return rows + [pot]


def stand_faults(refs: list[dict], bases: dict, stands: list[tuple[str, float, float, float | None]]) -> list[str]:
    """Every stand a person takes (a marker of the place, each patrol point, work and routine spot of its people, each
    quest person's spot), given as (what, x, y, z), at least STAND_CLEAR from every hearth's stones and logs, by the
    hearth's real triangles: a stand inside the ring or at its stones puts the person's feet in the fire.
    A stand on another floor, a tower's top over the fire at its foot, is no stand at it."""
    live = [r for r in refs if r.get("pos") and r.get("base") and not r.get("removed")]
    hearths = [r for r in live if HEARTH.search(_edid(r, bases)) and r.get("kind") != "light"]
    out = []
    for h in hearths:
        W = _world(h, bases)
        if W is None:
            continue
        P, foot = W.reshape(-1, 3)[:, :2], float(W[..., 2].min())
        lo, hi = P.min(0) - STAND_CLEAR, P.max(0) + STAND_CLEAR
        for what, x, y, z in stands:
            if (z is not None and abs(z - foot) > STOREY) or not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]):
                continue
            d = float(np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)))
            c = middle(h, bases)
            inside = math.dist((x, y), c[:2]) < float(np.max(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1])))
            if inside or d < STAND_CLEAR:
                out.append(f"fire {h['id']}: {what} at ({x:.0f}, {y:.0f}) stands {'inside its ring' if inside else f'{d:.0f} units from its stones'}"
                           f" (a stand keeps {STAND_CLEAR:.0f} clear of a fire's stones)")
    return out


def stands_of(refs: list[dict], bases: dict, folk: list[dict], quests: list[dict]) -> list[tuple[str, float, float, float | None]]:
    """The exterior stands people take: the place's markers, and each person's patrol points, work and routine spots,
    and each quest person's spot."""
    def spot(p):             # a row written without a height is taken to be on the hearth's floor
        return float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else None
    out = []
    for r in refs:
        if r.get("removed") or not r.get("pos") or r.get("kind") != "marker":
            continue
        e = _edid(r, bases)
        if re.search(r"idle|patrol|sit|lean|warm|stand", e, re.I):
            out.append((f"marker {r['id']} ({e.split()[0] if e.strip() else r['base']})", *spot(r["pos"])))
    for p in folk:
        who = p.get("name") or p.get("id")
        for i, pt in enumerate((p.get("patrol") or {}).get("points") or []):
            out.append((f"{who}'s patrol point {i}", *spot(pt)))
        spots = [("work", p.get("work"))] + [(f"routine {r.get('kind')} {r.get('start')}", r.get("at")) for r in p.get("routine") or []]
        for what, at in spots:
            if isinstance(at, dict) and at.get("space") == "exterior" and at.get("pos"):
                out.append((f"{who}'s {what} spot", *spot(at["pos"])))
    for q in quests:
        if q.get("space") == "exterior" and q.get("pos") and "/npc." in str(q.get("id")):
            out.append((f"quest person {q['ref']}", *spot(q["pos"])))
    return out
