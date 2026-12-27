"""Laying hostile encounters over the creatures' base: the ecology patch rows {"op": "foes"} (the main quest's ways
through D1 and D2, as Skyrim sets them along its early roads) and {"op": "foes", "mode": "spacing"} (every road, path
and stretch of open land of D1 to D5 at newworld/sources/encounter_spacing.json's numbers). What a group is, its reach
and the checks are foes.py's; this module only lays, so the patch stage's prefix cache (patch.prefix_key_of) never
reads it and a change here reruns only the foes rows (docs/design/ecology.md, Encounters on the ways, Encounter
spacing)."""
from __future__ import annotations

import functools
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.ecology import place as P
from tools.newworld.ecology.foes import (APART_M, CELL, GROUP_M, LOW, U, WAY_BAND, WAY_OFF_M, Near, _foe_points,
                                         along, clear_m, encounters_of, free_m, friendly_points, leg_band, own_ground,
                                         legs, line_dist, reach_m, want, way_groups, way_kind)

BANDS = ("D1", "D2", "D3", "D4", "D5")   # the bands the spacing row reaches (D0 is inside a town: guards keep it)
BLOCK = 4                 # the open land is filled in squares of this many game cells a side
SPACING = P.REPO / "newworld/sources/encounter_spacing.json"   # outside sources/ecology: the rows before the foes rows never read it


@functools.cache
def spacing() -> dict:
    """The spacing row's numbers: on a way one encounter every lay_gap_m of wild way, by way and band; on open land
    open_groups_per_km2 hostile groups (owner #131 item 41; docs/design/ecology.md, Encounter spacing)."""
    return json.loads(SPACING.read_text())


def world_legs() -> list[dict]:
    """Every road of the world as a leg: {a: road:<id>, way: road|path (a major road is a road, a minor one a path), pts}."""
    from tools.questform import routes as R
    roads, poly = R.D.world()[6]
    out = []
    for rid, r in sorted(roads.items()):
        pts = [tuple(map(float, q)) for q in poly[rid]]
        if len(pts) > 1:
            out.append({"a": f"road:{rid}", "b": "", "way": "road" if r["road_class_id"] == "major" else "path",
                        "pts": pts, "km": r["length_m"] / 1000, "mn": None})
    return out


def lay(shards: dict, actors: dict, taken: set, out: Path, log=print, mode: str = "main",
        sunk=None) -> dict:
    """Encounters on every low-band leg of the main quest short of its number (mode "main"), or, mode "spacing", on
    every road and path of the world and over its open land at the band's spacing (`spacing()`); `sunk(row)` refuses a spot more than a body under the world's ground (the
    patch check's rule). -> {leg: added heads}."""
    from tools.newworld import frame as _frame
    from tools.newworld.ecology import approach as A
    rows, bind, _, enc = P.load_sources()
    foe_lvl = {r["id"]: r["foe_level"] for r in P.jsonl("danger_band")}
    tough = P.toughness.load()
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    world = A.World(out)
    judge = P.RowJudge(out)
    given = {int(f, 16) for f in taken}
    every, calm, foes = _foe_points(shards, actors)
    friends = Near(friendly_points(out), own_ground())
    keep_u = clear_m() * U
    cast = P.hostile_spells()
    by_tag = {P.cast_tag(k, cast): v for k, v in cast.items() if v}
    groups = way_groups(enc, bind)
    added: dict = {}
    jj, ii = np.mgrid[0:32, 0:32]
    bands_ok = LOW if mode == "main" else BANDS
    fb: dict = defaultdict(list)          # the hostiles by game cell, for the spacing checks

    def fb_add(o: dict) -> None:
        fb[(math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))].append(o)
    for o in foes:
        fb_add(o)

    def actor_line(p: dict, band: str, reg: str, cl: str, c: tuple, ident: str) -> str:
        rec = p.pop("rec")
        name = f"{rec}@{band}"
        src = rec.split("~")[0].split("+")[0]
        tag = "+" + rec.split("+", 1)[1] if "+" in rec else ""
        lvl = P.band_level(band, p["size"], foe_lvl)
        if name in actors and actors[name]["level"] != lvl:
            name += f"/{p['size']}"
        if name in actors and actors[name]["hostile"] is not True:
            name += ("-" if "/" in name else "/") + "hostile"
        gear = p.pop("gear", None)
        if name not in actors:
            actors[name] = {"name": name, "src": src, "band": band, "level": lvl, "edid_suffix": P.edid_suffix(name, band),
                            "health_mult": P.BAND_HEALTH[band], "kind": p["kind"], "size": p["size"], "hostile": True,
                            "damage_bonus": 0 if p["people"] else P.toughness.bonus(src, p["size"], band, tough)}
            if gear:
                actors[name]["gear"] = gear
            if shown := (bind["kinds"].get(p["kind"]) or {}).get("shown_name"):
                actors[name]["shown"] = shown
            if by_tag.get(tag):
                actors[name]["spells"] = by_tag[tag]
        p.update(actor=name, region=reg, band=band, cell=list(c), cls=cl, id=ident,
                 fid=f"{P.fid_of(ident, given):06X}")
        return json.dumps(p, sort_keys=True)

    def kinds_for(reg: str, band: str) -> list[tuple[str, dict]]:
        """(what, row) in the order a leg takes them: fords, people, the dead, nests."""
        out_ = []
        hostile = [r for r in rows.get(reg, []) if r["hostility"] == "hostile" and r["kind"] in bind["kinds"]
                   and way_kind(r)]
        hostile = [r for r in hostile if any(reach_m(x) for x in bind["kinds"][r["kind"]]["records"])]
        out_ += [("ford", r) for r in hostile if r["habitat"].startswith("water")]
        out_ += [("nest", r) for r in hostile if not r["habitat"].startswith("water")]
        for g in groups.get(reg, []):
            undead = re.search(r"undead|skeleton|dead", (g.get("race", "") + g["key"]).lower()) is not None
            out_.append(("dead" if undead else "pair", {"npc": g, "habitat": "open", "size_class": "npc"}))
        return out_

    def try_lay(leg: dict, what: str, r: dict, at: tuple, band: str, reg: str, seed: int) -> int:
        rng = np.random.default_rng((0xF0E5, seed))
        people = "npc" in r
        if people:
            g = r["npc"]
            looks = [x for x in (g.get("looks") or g["records"]) if reach_m(x)]   # an Unaggressive look never attacks
            if not looks:
                return 0
            tier_key = P.GEAR_TIER.get(band, "low")
            tier = (g.get("gear") or {}).get(tier_key) if isinstance(g.get("gear"), dict) else None
            n = 2 if what == "pair" else int(rng.integers(1, 4))
            recs = []
            for _ in range(n):
                look = looks[int(rng.integers(len(looks)))]
                gi = int(rng.integers(len(tier))) if tier else -1
                # no group spell: its strongest (Firebolt, Ice Spike: 25) are over D1's 15; a caster keeps its record's own
                recs.append((look + (f"~{tier_key}{gi}" if gi >= 0 else ""),
                             tier[gi] if gi >= 0 else None))
            reach = min(reach_m(x.split("~")[0].split("+")[0]) or 0 for x, _ in recs)
            kind = "npc:" + re.sub(r"[^a-z]+", "-", g.get("race", "people").lower()).strip("-")
            size = "npc"
        else:
            recs = P.fitting([x for x in bind["kinds"][r["kind"]]["records"] if reach_m(x)], band)
            if not recs:
                return 0
            rec = P.pick_record(recs, band, rng)
            reach = reach_m(rec) or 0
            lo, hi = r["group"]
            n = int(lo + round((hi - lo) * rng.beta(2, 2)))
            recs = [(rec, None)] * max(1, n)
            kind, size = r["kind"], r["size_class"]
        if reach <= WAY_OFF_M:
            return 0
        # the cells round the spot on the way, nearest first
        cx0, cy0 = math.floor(at[0] / CELL), math.floor(at[1] / CELL)
        for c in sorted({(cx0 + dx, cy0 + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)},
                        key=lambda c: math.hypot((c[0] + .5) * CELL - at[0], (c[1] + .5) * CELL - at[1])):
            info = cells.get((c[0] // 2, c[1] // 2))
            if not info or info.get("margin") or info.get("danger_band_id") not in bands_ok:
                continue
            if every[c] + len(recs) > P.CAP[info["danger_band_id"]]:   # the cell's own cap
                continue
            v = world.view(*c)
            if v is None:
                continue
            wx, wy = v.world(jj + 0.5, ii + 0.5)
            d = line_dist(wx, wy, leg["pts"], reach * U) / U
            near_at = np.hypot(wx - at[0], wy - at[1]) / U
            ok = (d >= WAY_OFF_M) & (d <= reach * 0.8) & (near_at <= 60)
            ok &= v.road[:32, :32] >= WAY_OFF_M
            if not ok.any():
                continue
            if not window_ok(c, len(recs)):    # no 5x5 window of cells over Skyrim's most hostiles in one
                continue
            for x, y in [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in calm.get((c[0] + dx, c[1] + dy), [])]:
                ok &= np.hypot(wx - x, wy - y) > P.PREY_GAP_M * U
            for o in (q for dx in range(-3, 4) for dy in range(-3, 4) for q in fb.get((cx0 + dx, cy0 + dy), ())):
                if abs(o["x"] - at[0]) < 3 * CELL and abs(o["y"] - at[1]) < 3 * CELL:   # another encounter APART_M off,
                    gap = APART_M if str(o.get("id", "")).startswith("foes/") else GROUP_M   # a base hostile out of its group
                    ok &= np.hypot(wx - o["x"], wy - o["y"]) > gap * U
            if not ok.any():
                continue
            ok &= ~friend_mask(c, wx, wy)
            row = r
            if people:   # open ground first, else any dry ground a walker stands on
                row = {"habitat": "open", "size_class": "npc"}
                if not (v.mask(row) & ok).any():
                    row = {"habitat": "any", "size_class": "npc"}
            m = v.mask(row) & ok
            if not m.any():
                continue
            got = []
            for i, (rec, gear) in enumerate(recs):
                one = P.spot(v, row, 1, band, False, rng, *c, kind=kind, size=size, rec=rec,
                             people=people, gear=gear, allow=m if not got else _ring(v, got[0], m))
                got += one
            lines = []
            for i, p in enumerate(got):
                p["hostile"] = True
                ident = f"foes/{_frame.source_key(*c)}/{what}/{kind}/{seed % 100000}/{i}"
                ln = actor_line(p, band, info["region_id"], v.cls(), c, ident)
                o = json.loads(ln)
                if judge(o, actors) or friends.within(o["x"], o["y"], keep_u) or (sunk and sunk(o)):
                    given.discard(int(o["fid"], 16))
                    continue
                lines.append(ln)
            if not lines:
                continue
            for ln in lines:
                o = json.loads(ln)
                taken.add(o["fid"])
                shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(ln)
                foes.append(o)
                fb_add(o)
                every[c] += 1
            return len(lines)
        return 0

    fmask: dict = {}
    most = spacing()["worst_5x5_actors"]["skyrim"] if mode == "spacing" else None

    def window_ok(c: tuple, n: int) -> bool:
        """Every 5x5 window of game cells holding c stays within Skyrim's most hostiles in one window."""
        if most is None:
            return True
        cnt = {(c[0] + dx, c[1] + dy): len(fb.get((c[0] + dx, c[1] + dy), ())) for dx in range(-4, 5) for dy in range(-4, 5)}
        return all(sum(cnt[(c[0] + sx + i, c[1] + sy + j)] for i in range(5) for j in range(5)) + n <= most
                   for sx in range(-4, 1) for sy in range(-4, 1))

    def friend_mask(c: tuple, wx: np.ndarray, wy: np.ndarray) -> np.ndarray:
        """The cell's grid points within keep_u of what a built place made (friends), once a cell."""
        if c not in fmask:
            k = int(keep_u // CELL) + 1
            near = [p for dx in range(-k, k + 1) for dy in range(-k, k + 1)
                    for p in friends.b.get((c[0] + dx, c[1] + dy), ())]
            m = np.zeros(np.shape(wx), bool)
            for px, py in near:
                m |= np.hypot(wx - px, wy - py) < keep_u
            if friends.ground:
                m |= np.array([(math.floor(x / CELL), math.floor(y / CELL)) in friends.ground
                               for x, y in zip(np.ravel(wx), np.ravel(wy))], bool).reshape(m.shape)
            fmask[c] = m
        return fmask[c]

    def near_foes(pts: list, pad_u: float = 2 * CELL) -> list[dict]:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1 = math.floor((min(xs) - pad_u) / CELL), math.floor((max(xs) + pad_u) / CELL)
        y0, y1 = math.floor((min(ys) - pad_u) / CELL), math.floor((max(ys) + pad_u) / CELL)
        return [o for cx in range(x0, x1 + 1) for cy in range(y0, y1 + 1) for o in fb.get((cx, cy), ())]

    def lay_along(leg: dict, need: int, band: str, reg: str, name: str) -> tuple[int, int]:
        """`need` encounters spread along a leg, the least used kind first. -> (encounters, heads)."""
        options = kinds_for(reg, band)
        heads, made = 0, 0
        stops = [k / (need + 1) for k in range(1, need + 1)]
        path = along(leg["pts"])
        uses = Counter()
        for f in stops:
            for what, r in sorted(options, key=lambda w: uses[w[1]["npc"]["key"] if "npc" in w[1] else w[1]["kind"]]):
                key = r["npc"]["key"] if "npc" in r else r["kind"]
                done = False
                for shift in sorted({round(k * 0.04, 2) for k in range(-25, 26)}, key=abs):   # its stop first, then along
                    at = path[int(min(max(f + shift, 0.02), 0.98) * (len(path) - 1))]
                    if friends.within(*at, keep_u * 0.5):
                        continue
                    seed = int(hashlib.sha256(f"{name}/{what}/{key}/{f:.2f}/{shift}".encode()).hexdigest()[:8], 16)
                    got = try_lay(leg, what, r, at, band, reg, seed)
                    if got:
                        heads += got
                        made += 1
                        uses[key] += 1
                        done = True
                        break
                if done:
                    break
        return made, heads

    if mode == "spacing":
        sp = spacing()
        for leg in world_legs():
            band, reg = leg_band(leg, cells)
            if band not in BANDS or not reg:
                continue
            if P.ONLY is not None and not {(math.floor(x / CELL), math.floor(y / CELL)) for x, y in leg["pts"]} & P.ONLY:
                continue        # a window run: only the ways through its cells
            have = encounters_of(leg, near_foes(leg["pts"]), actors)
            need = int(free_m(leg, friends, BANDS) // sp["lay_gap_m"][leg["way"]][band]) - len(have)
            if need <= 0:
                continue
            made, heads = lay_along(leg, need, band, reg, leg["a"])
            added[leg["a"]] = heads
        log(f"ecology patch: foes spacing: ways: {sum(added.values())} hostiles added on {len(added)} ways")
        from tools.newworld.ecology import spacing as S
        side = BLOCK * CELL
        blocks = defaultdict(list)
        for (x, y), info in cells.items():
            if info.get("margin") or info.get("danger_band_id") not in BANDS:
                continue
            for gx in (2 * x, 2 * x + 1):
                for gy in (2 * y, 2 * y + 1):
                    blocks[(gx // BLOCK, gy // BLOCK)].append((gx, gy))
        open_heads = 0
        for (bx, by), gcs in sorted(blocks.items()):
            if P.ONLY is not None and not set(gcs) & P.ONLY:
                continue
            pts = [((bx * BLOCK) * CELL + (i + .5) * side / 8, (by * BLOCK) * CELL + (j + .5) * side / 8)
                   for i in range(8) for j in range(8)]
            wild = []
            for x, y in pts:
                info = cells.get((math.floor(x / CELL) // 2, math.floor(y / CELL) // 2))
                if info and not info.get("margin") and info.get("danger_band_id") in BANDS \
                        and not friends.within(x, y, keep_u):
                    wild.append((x, y, info["danger_band_id"], info["region_id"]))
            if not wild:
                continue
            band = Counter(w[2] for w in wild).most_common(1)[0][0]
            km2 = (side / U / 1000) ** 2 * len(wild) / len(pts)
            inside = [o for cx in range(bx * BLOCK, (bx + 1) * BLOCK) for cy in range(by * BLOCK, (by + 1) * BLOCK)
                      for o in fb.get((cx, cy), ())]
            have = len(S.groups_of([{"x": o["x"], "y": o["y"], "reach_m": 0} for o in inside])) if inside else 0
            need = int(sp["open_groups_per_km2"][band] * km2 + 0.5) - have
            rng = np.random.default_rng((0x0BE7, bx & 0xFFFF, by & 0xFFFF))
            order = rng.permutation(len(wild))
            k = 0
            for i in order:
                if need <= 0:
                    break
                x, y, b, reg = wild[int(i)]
                leg = {"pts": [(x - U, y), (x + U, y)], "a": f"open/{bx},{by}", "way": "open"}
                options = kinds_for(reg, b)
                if not options:
                    continue
                what, r = options[(k + int(i)) % len(options)]
                seed = int(hashlib.sha256(f"open/{bx},{by}/{i}".encode()).hexdigest()[:8], 16)
                got = try_lay(leg, what, r, (x, y), b, reg, seed)
                k += 1
                if got:
                    open_heads += got
                    need -= 1
        added["open"] = open_heads
        log(f"ecology patch: foes spacing: open land: {open_heads} hostiles added")
        return added
    for leg in legs():
        if P.ONLY_PLACES is not None and not {leg["a"], leg["b"]} & P.ONLY_PLACES:
            continue        # a window run: only the legs of the places it redoes
        band, reg = leg_band(leg, cells)
        if band not in LOW or not reg:
            continue
        band = WAY_BAND
        have = encounters_of(leg, foes, actors)
        need = want(leg, friends) - len(have)
        name = f"{leg['a']}->{leg['b']}"
        if need <= 0 or not want(leg, friends):
            continue
        options = kinds_for(reg, band)
        heads, made = 0, 0
        stops = [k / (need + 1) for k in range(1, need + 1)]
        path = along(leg["pts"])
        uses = Counter()
        for f in stops:
            for what, r in sorted(options, key=lambda w: uses[w[1]["npc"]["key"] if "npc" in w[1] else w[1]["kind"]]):
                key = r["npc"]["key"] if "npc" in r else r["kind"]
                for shift in sorted({round(k * 0.04, 2) for k in range(-25, 26)}, key=abs):   # its stop first, then along
                    at = path[int(min(max(f + shift, 0.02), 0.98) * (len(path) - 1))]
                    if friends.within(*at, keep_u * 0.5):
                        continue
                    seed = int(hashlib.sha256(f"{name}/{what}/{key}/{f:.2f}/{shift}".encode()).hexdigest()[:8], 16)
                    got = try_lay(leg, what, r, at, band, reg, seed)
                    if got:
                        heads += got
                        made += 1
                        uses[key] += 1
                        break
                if made == stops.index(f) + 1:
                    break
        added[name] = heads
        log(f"ecology patch: foes: {name} ({band}, {leg['km']:.2f} km): {made} encounters, {heads} hostiles added "
            f"(had {len(have)}, wants {want(leg, friends)})")
    return added


def _ring(v, first: dict, m: np.ndarray, r_m: float = 6.0) -> np.ndarray:
    """A group's later members within r_m of its first."""
    jj, ii = np.mgrid[0:32, 0:32]
    wx, wy = v.world(jj + 0.5, ii + 0.5)
    near = (np.hypot(wx - first["x"], wy - first["y"]) / U) <= r_m
    return (m & near) if (m & near).any() else m


# --- the check ----------------------------------------------------------------------------------------------------
