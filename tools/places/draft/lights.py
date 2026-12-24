"""A place's light: every light with its fixture, what we add lit as Skyrim lights it, each room's own lights.

- A light belongs to its fixture. A light has no body, so nothing ties it to the lantern, sconce, window or fire it
  was placed for but nearness: the nearest fixture within BIND units in the source is its fixture (`fixtures`). It
  shares that fixture's cluster, stands at its source offset from it turned with the cluster (`follow`), is seated
  `on` it (`seat`), and is left out when its fixture is.
- What we add is lit as Skyrim lights it (measured on Skyrim.esm's exteriors): a forge carries LightForgeFire01 (15 of
  24 placed forges, median offset FORGE_OFFSET in the forge's own frame); a smelter (0 of 21) and an alchemy lab (3 of
  16) carry none (`station_lights`).
- A copied room keeps the source's own lights as they are, shadow casters among them: there is no cap on
  shadow-casting lights in a room (the player's renderer settings decide how many it draws). A light of a room is
  never switched to another base for its shadows.
"""
from __future__ import annotations

import math
import re

from tools.places.draft import io

FIXTURE = re.compile(r"lantern|sconce|candle|torch|brazier|fire|window|light|lamp|chandel", re.I)
NOT_FIXTURE = {"light", "actor", "water", "marker", "tree", "plant", "groundcover", "rock"}
BIND = 128.0          # a light within this of a fixture in the source is that fixture's
OFFSET_TOL = 16.0     # how far a light may stand off its source offset from its fixture
FORGE_LIGHT = "Skyrim.esm:0B15EE"         # LightForgeFire01
FORGE_OFFSET = (-16.0, 167.0, 84.0)       # its median place in the forge's own frame, 15 vanilla forges
STATION_LIGHT = {"forge": (FORGE_LIGHT, FORGE_OFFSET)}


def is_fixture(r: dict, bases: dict) -> bool:
    b = bases.get(r.get("base")) or {}
    return r.get("kind") not in NOT_FIXTURE and bool(FIXTURE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"))


def fixtures(refs: list[dict], bases: dict) -> dict[str, str]:
    """{light ref id: its fixture's ref id} over one space's source refs."""
    fx = [r for r in refs if is_fixture(r, bases)]
    grid: dict[tuple, list] = {}
    for f in fx:
        grid.setdefault((int(f["pos"][0] // BIND), int(f["pos"][1] // BIND)), []).append(f)
    out = {}
    for r in refs:
        if r.get("kind") != "light":
            continue
        gx, gy = int(r["pos"][0] // BIND), int(r["pos"][1] // BIND)
        near = [(math.dist(r["pos"], f["pos"]), f["id"]) for i in (-1, 0, 1) for j in (-1, 0, 1)
                for f in grid.get((gx + i, gy + j), ())]
        best = min(near, default=None)
        if best and best[0] <= BIND:
            out[r["id"]] = best[1]
    return out


def fixtures_of(rows: list[dict]) -> dict[str, dict]:
    """Our rows by the source piece they stand for: a carried piece by its `src`, and a piece swapped in for one
    (`look swap`: a torchbug lantern for a candle lantern) by the source piece it replaced (`swapped_src`), so the
    fixture's light stays bound to its replacement."""
    out = {r["swapped_src"]: r for r in rows if r.get("swapped_src") and not r.get("removed")}
    out.update({r["src"]: r for r in rows if r.get("src") and not r.get("removed")})
    return out


def orphans(rows: list[dict], bound: dict[str, str]) -> list[dict]:
    """Our exterior light rows whose source fixture has no row of ours: the light goes with its fixture."""
    have = set(fixtures_of(rows))
    return [r for r in rows if r.get("src") in bound and bound[r["src"]] not in have]


def turn_of(place: dict):
    """The turn a source piece of cluster `cid` took (clockwise, radians): the cluster's own where the fit set it apart,
    else the place's one transform's (a wholesale baseline turns every piece by `fit.rot_deg`)."""
    fit = place.get("fit") or {}
    per = fit.get("clusters") or {}
    whole = math.radians(float(fit.get("rot_deg", 0.0))) if "wholesale" in place else 0.0
    return lambda cid: float((per.get(cid) or {}).get("rot", whole))


def seat(light: dict, fixture: dict) -> dict:
    """A light's seat rule: `on` its fixture, at its source height over the fixture's origin."""
    return {"mode": "on", "on": fixture["id"], "dz": round(light["pos"][2] - fixture["pos"][2], 2)}


def offset(light: dict, fixture: dict, turn: float) -> tuple[float, float]:
    """The light's source offset from its fixture in plan, turned by the cluster's turn (clockwise, radians)."""
    dx, dy = light["pos"][0] - fixture["pos"][0], light["pos"][1] - fixture["pos"][1]
    c, s = math.cos(turn), math.sin(turn)
    return dx * c + dy * s, -dx * s + dy * c


def grown(fixture: dict, src_fixture: dict) -> float:
    """How much the fixture was scaled from its source (a house shrunk or grown whole): its light's offset scales
    with it, so a lamp keeps its place on the wall."""
    return float(fixture.get("scale") or 1.0) / float(src_fixture.get("scale") or 1.0)


def plan_shift(row: dict) -> tuple[float, float]:
    """How far a replaced piece was shifted to line its plane up with the original's: its light keeps the offset
    from where the original stood."""
    sh = (row.get("align") or {}).get("shift") or (0.0, 0.0)
    return float(sh[0]), float(sh[1])


def follow(rows: list[dict], by_src: dict[str, dict], bound: dict[str, str], turn_of) -> int:
    """Put every bound light of ours at its source offset from its fixture as the fixture now stands. `rows` are our
    exterior rows; `turn_of(cluster id)` is that cluster's turn. Returns the lights moved."""
    ours = fixtures_of(rows)
    n = 0
    for lid, fid in sorted(bound.items()):
        row, f = ours.get(lid), ours.get(fid)
        if row is None or f is None:
            continue
        k = grown(f, by_src[fid])
        ox, oy = offset(by_src[lid], by_src[fid], turn_of(f.get("cluster")))
        sx, sy = plan_shift(f)
        x, y = round(f["pos"][0] - sx + ox * k, 2), round(f["pos"][1] - sy + oy * k, 2)
        z = round(f["pos"][2] + (by_src[lid]["pos"][2] - by_src[fid]["pos"][2]) * k, 2)   # a raised fixture lifts its light
        if abs(x - row["pos"][0]) > 0.011 or abs(y - row["pos"][1]) > 0.011 or abs(z - row["pos"][2]) > OFFSET_TOL:
            row["pos"][0], row["pos"][1] = x, y
            if abs(z - row["pos"][2]) > OFFSET_TOL:
                row["pos"][2] = z
            n += 1
    return n


def off_fixture(rows: list[dict], by_src: dict[str, dict], bound: dict[str, str], turn_of) -> list[str]:
    """The check: every bound light of ours stands within OFFSET_TOL of its source offset from its fixture."""
    ours = fixtures_of(rows)
    bad = []
    for lid, fid in sorted(bound.items()):
        row, f = ours.get(lid), ours.get(fid)
        if row is None:
            continue
        if f is None:
            bad.append(f"light {row['id']} stands without its fixture {fid}, which is left out")
            continue
        k = grown(f, by_src[fid])
        ox, oy = offset(by_src[lid], by_src[fid], turn_of(f.get("cluster")))
        sx, sy = plan_shift(f)
        want = (f["pos"][0] - sx + ox * k, f["pos"][1] - sy + oy * k,
                f["pos"][2] + (by_src[lid]["pos"][2] - by_src[fid]["pos"][2]) * k)
        d = math.dist(want, row["pos"])
        if d > OFFSET_TOL:
            bad.append(f"light {row['id']} stands {d:.0f} units off its place by its fixture {f['id']}")
    return bad


# --- what we add ---
def station_lights(place_id: str, rows: list[dict], stations: dict, own=frozenset()) -> list[dict]:
    """The light rows what we add carries: each added light source the measured pairing holds
    (tools/places/light_pairs.py: the light Skyrim, its DLCs and our source mods place beside that base, at its offset
    in the base's own frame), an added station by the same table, else a forge at FORGE_OFFSET; seated `on` it.
    `own`: the ids of the lights this stage added on its last run, which never count as a source already lit (else a
    second run drops what the first added, and a third adds it again)."""
    from tools.newworld.place.openpad import BANKS
    from tools.places.light_pairs import light_row
    by_id = {r["id"]: r for r in rows}
    out, done = [], set()
    for a in (stations or {}).get("added") or []:
        lit, st = STATION_LIGHT.get(a.get("station")), by_id.get(a.get("id"))
        if st is None or a.get("space", "exterior") != "exterior":
            continue
        row = light_row(st, io.mint(place_id, "light", a["id"]))
        if row is not None:
            out.append(dict(row, cluster=st.get("cluster"), src=None))
            done.add(st["id"])
            continue
        if not lit:
            continue
        done.add(st["id"])
        base, (u, v, w) = lit
        rz = st["rot"][2]
        c, s = math.cos(rz), math.sin(rz)
        out.append({"id": io.mint(place_id, "light", a["id"]), "base": base, "kind": "light",
                    "pos": [round(st["pos"][0] + u * c + v * s, 2), round(st["pos"][1] - u * s + v * c, 2),
                            round(st["pos"][2] + w, 2)],
                    "rot": [0.0, 0.0, 0.0], "scale": 1.0, "layer": "place", "flags": [], "src": None,
                    "seat": {"mode": "on", "on": st["id"], "dz": w}, "cluster": st.get("cluster"),
                    "why": f"the {a['station']}'s fire light, as Skyrim's forges carry it"})
    # every other light source we add (one the measured table pairs with a light) carries its light the same way
    lit = [r for r in rows if r.get("kind") == "light" and r["id"] not in own and not r.get("removed")]
    lit_on = {(r.get("seat") or {}).get("on") for r in lit}
    # a light seated on nothing (a lamp set copied whole with its light) is its fixture's by nearness, as a source
    # light is (`fixtures`): an added source with such a light within BIND is already lit
    free = [r["pos"] for r in lit if not (r.get("seat") or {}).get("on")]
    for r in rows:
        if r.get("src") or r.get("layer") != "place" or r["id"] in done or r["id"] in lit_on or r.get("removed"):
            continue
        if r.get("layout") == BANKS:             # the country's own plants up to the walls, as the world lays them: no light
            continue
        if (r.get("kit") or {}).get("fire"):     # a kit's fire: the kit says whether it lights, and kit_fires laid its light
            continue
        if r.get("kind") != "light" and any(math.dist(r["pos"], p) <= BIND for p in free):
            continue
        row = light_row(r, io.mint(place_id, "light", r["id"]))
        if row is not None:
            out.append(dict(row, cluster=r.get("cluster"), src=None))
    return [{k: v for k, v in r.items() if v is not None or k == "src"} for r in out]


# --- the load order's lights ---
_lights: dict | None = None


def light_bases(path=None) -> dict[str, dict]:
    """Every light base of the load order (the catalogue's lights.jsonl), by key."""
    global _lights
    p = path or io.CATALOGUE.with_name("lights.jsonl")
    if path is not None:
        return {r["key"]: r for r in io.read_jsonl(p)} if p.exists() else {}
    if _lights is None:
        _lights = {r["key"]: r for r in io.read_jsonl(p)} if p.exists() else {}
    return _lights


def casts(base: dict | None) -> bool:
    return "Shadow" in str(((base or {}).get("light") or {}).get("flags") or "")
