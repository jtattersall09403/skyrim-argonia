"""A camp fire, as one recipe (place-dressing, "A camp fire"), laid by the stations stage for a cook fire and checked
on every place by the draft check.

A fire is a base that reads as a hearth (a ring of stones, the burner ALPAFurnWoodBurner01, or Bethesda's
Campfire01LandBurning, which carries its own rocks, logs and flame); on a base with no flame of its own, the flame
effect FXfireWithEmbersLogs01 FLAME_UP above the base; the light at the measured pair offset from the flame
(light_pairs.json); the embers' sound at the flame; and for a cook fire the cooking stand with its stones, its hook
within SPIT_REACH of the fire's middle at the flame's height + SPIT_UP (on the burner's rim), the pot on the hook (the
pot and the stand share their origin and turn: the pot's model hangs where the stand's hook is). All on bare ground
(draft bare), never on deck planks: on a deck the fire stands on a hearth piece.

The check (`faults`), on every flame but a lamp's own (a lamp, lantern, sconce or torch within LAMP_REACH): a flame
with no hearth base within REACH; a camp fire's light or embers with no flame, lamp or forge within REACH; a standing lamp (a brazier) with a foot on
nothing, by its real triangles; a flame on planks with no hearth under it; a pot or a
spit whose fire is more than POT_REACH away; a fire with nothing under it (its base more than AIR over the ground or
any deck under it).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np

HEARTH = re.compile(r"burner|campfire01land|firepit|fire ?pit|hearth|stone ?ring|firering|brazier|firepot|fireplace", re.I)
BURNING = re.compile(r"campfire01landburning", re.I)          # a hearth that carries its own flame
FLAME = re.compile(r"^fxfire", re.I)
CAMP_LIGHT = re.compile(r"^lightcampfire", re.I)
FORGE = re.compile(r"forge|smelter|oven|kiln", re.I)                 # a fire of its own, a light or embers by it is its
SPIT = re.compile(r"cookingstand|cookingspit", re.I)
POT = re.compile(r"cookingpot|cookpot", re.I)
LAMP = re.compile(r"lamp|lantern|sconce|torch|candle|chandelier", re.I)   # a flame in its fixture is a lamp's
STANDING = re.compile(r"brazier|cavelamp|firepot|firebowl", re.I)   # a lamp that stands on its feet
FOOT = 8.0            # a standing lamp's foot this far over what is under it stands in the air
LAMP_REACH = 16.0     # a flame this near a lamp's origin is that lamp's own, not a camp fire
REACH = 64.0          # a flame's hearth base within this (its mesh's middle, across)
POT_REACH = 60.0      # a pot's or a spit's hook within this of its fire's middle
AIR = 24.0            # a fire's base this far over whatever is under it stands in the air
FLAME_UP = 46.0       # the flame effect over a base with none (measured on the held cook fires: burner 58, flame 104)
SPIT_REACH = 40.0
SPIT_UP = 20.0

# the cook fire's pieces (the Argonian set the held camps use)
BURNER = "King of the Murkmire.esp:1AD5CF"      # ALPAFurnWoodBurner01: argonia/clutter/burner01.nif
FIRE = "Skyrim.esm:04318B"                      # FXfireWithEmbersLogs01
EMBERS = "Skyrim.esm:0355A4"                    # FXFireEmbers02LP (sound)
STAND = "King of the Murkmire.esp:1AD604"       # CookingStand01WithStoneArgonian: clutter/woodfires/cookingstand02.nif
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


def faults(refs: list[dict], bases: dict, G) -> list[str]:
    from tools.places.draft import bare
    live = [r for r in refs if r.get("pos") and r.get("base") and not r.get("removed")]
    lamps = [r for r in live if r.get("kind") != "light" and LAMP.search(_edid(r, bases))]   # a fixture, never the light it carries
    flames = [r for r in live if is_flame(r, bases)
              and not any(math.dist(r["pos"][:2], q["pos"][:2]) <= LAMP_REACH for q in lamps)]
    hearths = [r for r in live if HEARTH.search(_edid(r, bases))]
    fires = flames + [r for r in hearths if BURNING.search(_edid(r, bases))]
    decks = None
    out = []
    for f in flames:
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
        owners = fires + lamps + [q for q in live if FORGE.search(_edid(q, bases))]
        if not any(math.dist(r["pos"][:2], f["pos"][:2]) <= REACH for f in owners):
            out.append(f"fire {r['id']}: a camp fire's {'light' if CAMP_LIGHT.search(e) else 'embers'} with no flame "
                       f"within {REACH:.0f}")
    for r in live:
        e = _edid(r, bases)
        if not (SPIT.search(e) or POT.search(e)):
            continue
        c = middle(r, bases)
        d = min((math.dist(c[:2], middle(f, bases)[:2] if f in hearths else np.asarray(f["pos"][:2], float))
                 for f in fires), default=math.inf)
        if d > POT_REACH:
            kind = "spit" if SPIT.search(e) else "pot"
            out.append(f"{kind} {r['id']}: its fire is {'none' if d == math.inf else f'{d:.0f} units'} away "
                       f"(within {POT_REACH:.0f})")
    return out


def cook_fire(place_id: str, tag: str, at, ground_z: float, heading: float, bases: dict, pot_base: str) -> list[dict]:
    """The rows of one cook fire at `at` (x, y) on ground `ground_z`: the burner, the flame FLAME_UP over it, its light
    at the pair offset, the embers, the cooking stand with its hook over the fire at the flame's height + SPIT_UP, and
    the pot (pot_base) on the hook. `heading`: the stand's turn (radians, the game's Z angle). `bases`: model bounds by
    key for the burner and the stand."""
    from tools.places import xform
    x, y = float(at[0]), float(at[1])

    def row(part: str, base: str, kind: str, pos, rot=(0.0, 0.0, 0.0)) -> dict:
        return {"id": f"{place_id}.COOKFIRE{tag}{part}", "base": base, "kind": kind,
                "pos": [round(float(v), 2) for v in pos], "rot": [round(float(a) % (2 * math.pi), 5) for a in rot],
                "scale": 1.0, "layer": "place", "flags": [], "seat": {"mode": "free", "dz": 0.0},
                "why": "the cook fire: a hearth, its flame, light and embers, the stand over it with the pot on its hook",
                "tier": "AGENT_INVENTED"}
    bb = (bases.get(BURNER) or {}).get("bounds") or [[-26.5, -26.5, 0.2], [62.5, 26.4, 65.1]]
    bc = [(bb[0][i] + bb[1][i]) / 2 for i in range(2)]
    rows = [row("HEARTH", BURNER, "clutter", (x - bc[0], y - bc[1], ground_z))]
    fz = ground_z + FLAME_UP
    rows.append(row("FIRE", FIRE, "static", (x, y, fz)))
    pair = light_pair(FIRE)
    if pair:
        rows.append(row("LIGHT", pair[0], "light", (x + pair[1][0], y + pair[1][1], fz + pair[1][2])))
    rows.append(row("EMBERS", EMBERS, "sound", (x, y, fz)))
    sb = (bases.get(STAND) or {}).get("bounds") or [[-16.2, 28.7, 0.0], [26.1, 64.0, 67.2]]
    hook = [(sb[0][0] + sb[1][0]) / 2, (sb[0][1] + sb[1][1]) / 2, 0.0]
    R = xform.rotation([0.0, 0.0, heading])
    off = [sum(R[i][k] * hook[k] for k in range(3)) for i in range(3)]
    sp = (x - off[0], y - off[1], fz + SPIT_UP)
    rows.append(row("STAND", STAND, "clutter", sp, (0.0, 0.0, heading)))
    rows.append(row("POT", pot_base, "furniture", sp, (0.0, 0.0, heading)))
    return rows
