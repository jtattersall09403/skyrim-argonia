"""`draft <place_id>`: the source bundle and our ground bundle into the place files (docs/design/place-studio.md).

The agent's own calls (skills place-plan to place-story) are inputs, read from place.json's `draft` block:
  anchor [x, y]    where the source's middle goes on our land (default: the place record's position)
  rot_deg          the source's turn onto our land (default: searched)
  search           how far round the anchor the global fit looks (units, default 4096)
  replace          {source base key: our base key | {base, turn_deg}}: a base that cannot stand in our place as it
                   is, swapped for one of like size and use (turn_deg when the new model's front faces another way);
                   never for its look as a Nordic piece: the source's own pieces are accepted as they come
  drop             {source ref id: reason}: a source ref left out by judgement
  roles            {role: {space | pos:[x,y]}}: where a service person works, when the default is wrong
  keep_patches     false to forbid land patches (the check then lists what needs one)
  style_order      [plugin file...]: whose pieces the things this place adds are taken from first (default: the
                   marsh's own mods); a place of another people names its own mods
  vary_interiors   true (set by a new place's first `draft wholesale`): of several doors into one source interior the
                   first keeps it and each further door takes another held interior of like size (interiors.variant_targets)
  add              [{base, pos:[x, y], rot_z?, kind?, dz?, why}]: something the record promises that the source
                   lacks (a forge, a shrine), placed on our land and seated on the ground
Everything else in the place files is written here, deterministically.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from tools.places import identities
from tools.places.draft import clear as clearmod
from tools.places.draft import geom, interiors, io, lights, overlap, people, seating
from tools.places.draft import paths as paths_mod
from tools.places.draft.geom import LEVELLED
from tools.places.draft.cluster import VEG, decompose
from tools.places.draft.fit import Scorer, global_fit, local_fit, patch_for, patch_verts, relief_norm
from tools.places.draft.fit import _pivot as fit_pivot
from tools.places.draft.paths import PATH_WIDTH, STREET_WIDTH, NavGraph, network, simplify
from tools.places.draft import bridges as bridges_mod
from tools.places.seat import Ground, model_bounds, foot_points, foot_relief, seat_all

UNITS_PER_M = 70.0
STREET_SLOPE_MIN, STREET_SLOPE_MAX = 15.0, 35.0   # degrees: our streets climb no steeper than the source's did
DIRECTIONAL = {"door", "building", "static", "furniture", "activator"}
PATCH_MAX = 105.0          # 1.5 m: the most a patch changes any height point
CLUSTER_NUDGE = [float(v) for v in range(64, 2049, 64)]
NUDGE_STEPS = [64.0, 128.0, 192.0, 256.0, 320.0, 384.0]
PATCH_KINDS = {"building", "static", "furniture", "container", "door", "activator"}
TOOL_FILES = ["run.py", "cluster.py", "fit.py", "seating.py", "paths.py", "clear.py", "interiors.py", "people.py",
              "geom.py", "io.py", "walk.py", "overlap.py", "lights.py", "adds.py", "promised.py"]


def water_kept(src_wet: bool, our_wet: bool) -> bool:
    """A source piece stands where it was fitted unless our water and land disagree with it the wrong way: a piece
    that stood in the source's water and now has our ground under it (the place carries the source's ground) stands
    on that ground, its legs sunk; only a piece of the source's dry land that lands in our water must be nudged or
    dropped."""
    return src_wet or not our_wet


def tool_key() -> str:
    h = hashlib.sha256()
    here = Path(__file__).parent
    for f in TOOL_FILES + ["../seat.py"]:
        h.update((here / f).read_bytes())
    return h.hexdigest()[:16]


def lights_out(fixture_id: str) -> str:
    return f"its fixture {fixture_id} is left out; a light goes with its fixture"


def place_record(place_id: str) -> tuple[dict, list[dict]]:
    from tools.argonia_world import db
    w = db.open("newworld")
    rec = next((dict(vars(r)) if not isinstance(r, dict) else r for r in w.rows("place")
                if (r["id"] if isinstance(r, dict) else r.id) == place_id), None)
    gives = [r if isinstance(r, dict) else dict(vars(r)) for r in w.rows("place_give")]
    gives = [g for g in gives if g.get("place_id") == place_id]
    return rec or {}, gives


def _base_type(b: dict) -> str:
    return str(b.get("type") or "")


def src_outside(src, src_door: dict) -> tuple[float, float]:
    """Where one stands outside a source door: the source's own arrival marker when the interior has it."""
    sp = src.spaces.get(src_door["door"].get("to_space"))
    if sp:
        for r in sp.refs:
            d = r.get("door") or {}
            tp = d.get("to_pos")
            if d.get("to_ref") == src_door["id"] and tp and geom.dist(tp, src_door["pos"]) < 512:
                return (tp[0], tp[1])
    rz = src_door.get("rot", [0, 0, 0])[2]
    return (src_door["pos"][0] - 128 * math.sin(rz), src_door["pos"][1] - 128 * math.cos(rz))


def face_out(rot: list, x: float, y: float, base: dict, out) -> tuple[float, float]:
    """A replaced door turned to face out: its front (geom.front, from the mesh) toward `out`, the point one arrives
    at outside it; turned half round about its leaf when its front faced in. Changes rot; returns the new origin."""
    f = geom.front(base)
    if f is None:
        return x, y
    cl = geom.turn(geom.plane(base)["centre"], rot[2])
    n_ = geom.turn(f, rot[2])
    if n_[0] * (out[0] - x - cl[0]) + n_[1] * (out[1] - y - cl[1]) >= 0:
        return x, y
    c1 = geom.turn(geom.plane(base)["centre"], rot[2] + math.pi)
    rot[2] = round((rot[2] + math.pi) % (2 * math.pi), 5)
    return x + cl[0] - c1[0], y + cl[1] - c1[1]


def replace_piece(row: dict, r: dict, rep: dict, bases: dict, outside) -> None:
    """Our row of source ref r, standing where r's own base would, given the base `rep` names: a directional piece's
    plane lined up with the original's (`align` on the row), a door that leads indoors turned to face `outside()`
    (where one arrives outside it), a walkway's top kept where the original's was."""
    b = bases.get(r["base"]) or {}
    x, y, rot = row["pos"][0], row["pos"][1], row["rot"]
    al = geom.align(b, bases.get(rep["base"]) or {}, rep.get("turn_deg")) if r.get("kind") in DIRECTIONAL else None
    orig_yaw = rot[2]
    rot[2] = round((rot[2] + math.radians(al["turn_deg"] if al else float(rep.get("turn_deg", 0)))) % (2 * math.pi), 5)
    if al:
        sx, sy = geom.turn(al["shift_local"], orig_yaw)
        x, y = x + sx, y + sy
        if r.get("kind") == "door" and (r.get("door") or {}).get("to_space"):
            yaw0 = rot[2]
            x, y = face_out(rot, x, y, bases.get(rep["base"]) or {}, outside())
            if rot[2] != yaw0:
                al = {**al, "turn_deg": (al["turn_deg"] + 180.0) % 360.0}
        row["align"] = {"turn_deg": al["turn_deg"], "shift": [round(sx, 1), round(sy, 1)], "of": r["base"]}
    row["base"], row["pos"][0], row["pos"][1] = rep["base"], round(x, 2), round(y, 2)
    if paths_mod.WALKWAY.search(str(b.get("model", ""))):
        # a replaced walkway keeps the original's walking height: its top where the original's top was (a door or
        # a deck that met the original's top still meets it)
        ob, nb = model_bounds(b), model_bounds(bases.get(rep["base"]) or {})
        if ob and nb:
            lift = (ob[1][2] - nb[1][2]) * float(r.get("scale") or 1.0)
            if abs(lift) > 1:
                row["seat"] = dict(row["seat"], dz=round(float(row["seat"].get("dz", 0.0)) + lift, 2))
                row["pos"][2] = round(row["pos"][2] + lift, 2)


def draft(place_id: str, bundles: Path = io.BUNDLES, places: Path = io.PLACES, record: tuple | None = None,
          force: bool = False) -> dict:
    pdir = places / place_id
    pj = pdir / "place.json"
    place = json.loads(pj.read_text())
    dec = place.get("draft") or {}
    io.style_order(dec.get("style_order"))
    src = io.load(f"src.{place['source_id']}", bundles)
    grd = io.load(f"ground.{place_id}", bundles)
    rec, gives = record if record is not None else place_record(place_id)
    key = hashlib.sha256(json.dumps([src.stamp(), grd.stamp(), dec, rec, gives, tool_key()], sort_keys=True,
                                    default=str).encode()).hexdigest()[:16]
    if not force and place.get("draft_key") == key:
        return {"skipped": True, "key": key}
    S = src.ground
    G = Ground.load(grd.path)
    bases = io.place_bases(src, grd, place)
    ext = [r for r in src.exterior.refs]
    by_src = {r["id"]: r for r in ext}
    clusters, of, wild = decompose(ext, bases, S)
    bound = lights.fixtures(ext, bases)      # each light's fixture: it shares its cluster, its seat and its fate
    cl_by = {c.id: c for c in clusters}
    sc = Scorer(clusters, S, G)
    anchor = tuple(dec.get("anchor") or (rec.get("world_x", 0.0), rec.get("world_y", 0.0)))
    pivot = fit_pivot(clusters)
    xf = global_fit(sc, pivot, anchor, dec.get("rot_deg"), float(dec.get("search", 4096)))
    fit = local_fit(sc, clusters, xf, {})

    patched_clusters: set[str] = set()

    # --- refs ---
    ledger: list[dict] = []
    refused: list[str] = []
    replace = io.replacements(dec, bases, refused=refused)
    for m in refused:
        print(f"draft {place_id}: {m}")
    drop = dict(dec.get("drop") or {})
    # a site of the source's (a mine, a cave) our record never names goes, its door and its mouth with it
    for did, why in interiors.unused_rooms(src, [r for r in ext if r.get("kind") == "door"],
                                           interiors.record_text(place_id, rec, gives)).items():
        for sid in interiors.mouth(by_src[did], clusters, of, by_src):
            drop.setdefault(sid, why)
    # the source's traps and treasures the record does not promise
    from tools.places.draft import promised
    for sid, why in promised.drops(ext, bases, promised.record(place_id), dec.get("add")).items():
        drop.setdefault(sid, why)
    # no cluster's piece in another's: the smaller cluster steps clear
    fit.separated = overlap.separate(sc, fit, clusters, by_src, bases,
                                     lambda r: (replace.get(r["base"]) or {}).get("base", r["base"]))
    gave_way = {m["drop"]: m["why"] for m in fit.separated if "drop" in m}
    our: list[dict] = []
    our_id: dict[str, str] = {}
    for r in sorted(ext, key=lambda r: r["id"]):
        rid = r["id"]
        b = bases.get(r.get("base")) or {}
        if r.get("kind") == "actor":
            continue   # accounted with the people
        why = None
        if rid in drop:
            why = drop[rid]
        elif rid in gave_way:
            why = gave_way[rid]
        elif r.get("kind") == "water":
            why = "the source's water plane; our world's water stands here"
        elif rid in wild:
            why = wild[rid]
        elif rid not in of:
            why = "outside every cluster"
        elif _base_type(b) in LEVELLED:
            why = "levelled (decision 0035)"
        if why:
            ledger.append({"src": rid, "space": "exterior", "status": "dropped", "why": why})
            continue
        cid = of[rid]
        cx = fit.per[cid]
        seat = lights.seat(r, by_src[bound[rid]]) if rid in bound else \
            seating.infer(r, [by_src[i] for i in cl_by[cid].members], bases, S, False)
        x, y = cx.pt(r["pos"][0], r["pos"][1])
        rot = cx.rot3(r.get("rot"))
        rep = replace.get(r["base"])
        row = {"id": io.mint(place_id, "exterior", rid), "base": r["base"], "kind": r.get("kind"),
               "pos": [round(x, 2), round(y, 2), r["pos"][2]], "rot": rot, "scale": r.get("scale", 1.0),
               "layer": "place", "flags": r.get("flags") or [], "src": rid, "seat": seat, "cluster": cid}
        for k in io.CARRIED_KEYS:
            if r.get(k) is not None:
                row[k] = r[k]
        if rep:
            replace_piece(row, r, rep, bases, lambda: cx.pt(*src_outside(src, r)))
        our_id[rid] = row["id"]
        our.append(row)
        loc = fit.local.get(cid, {})
        moved = abs(loc.get("dx", 0)) + abs(loc.get("dy", 0)) + abs(loc.get("drot_deg", 0)) > 0
        status = "replaced" if r["base"] in replace else ("adapted" if moved or cid in patched_clusters else "placed")
        lrow = {"src": rid, "space": "exterior", "status": status, "as": row["id"], "cluster": cid}
        if status == "replaced":
            lrow["base"] = rep["base"]
        ledger.append(lrow)
    # a light whose fixture is left out goes with it
    led_of = {lr.get("as"): lr for lr in ledger if isinstance(lr.get("as"), str)}
    for row in [r for r in our if r["src"] in bound and bound[r["src"]] not in our_id]:
        led_of[row["id"]].update({"status": "dropped", "why": lights_out(bound[row["src"]])})
        led_of[row["id"]].pop("as", None)
        led_of[row["id"]].pop("base", None)
        our_id.pop(row["src"])
        our.remove(row)
    # links to our ids; a supporter or parent left out is let go
    for row in our:
        s = row["seat"]
        if s.get("mode") == "on":
            if s["on"] in our_id:
                s["on"] = our_id[s["on"]]
            else:
                src_r = by_src[row["src"]]
                row["seat"] = seating.infer({**src_r, "kind": "tree"}, [], bases, S, False)   # tree: never `on`
        ep = row.get("enable_parent")
        if ep:
            if ep["ref"] in our_id:
                row["enable_parent"] = {**ep, "ref": our_id[ep["ref"]]}
            elif ep["ref"] in by_src:
                row.pop("enable_parent")     # its parent was left out
        if row.get("linked"):    # a link leads only to a thing the place carries: the source's world is not ours
            row["linked"] = [{**lk, "ref": our_id[lk["ref"]]} for lk in row["linked"] if lk.get("ref") in our_id]
            if not row["linked"]:
                row.pop("linked")
    seating.levels(our, by_src, bases, G)    # a walked structure with its own flight stands as one body
    # things the place record promises that the source lacks, added by the agent (draft.add)
    # (the rows for rooms are placed by the `add` stage once the rooms are written)
    from tools.places.draft import adds
    added = [row for space, row in adds.rows(place_id, dec, bases) if space == "exterior"]
    adds.settle(added, our, bases, G, relief_norm(S, ext, bases), lambda m: print(f"draft {place_id}: {m}"))
    our.extend(added)
    # --- water and land as our world has them: a thing on the wrong side of the waterline after the fit is
    # nudged to the nearest ground of its kind, or dropped; the land is never turned to water or water to land ---
    gone: dict[str, str] = {}
    lrow_of = {lr.get("as"): lr for lr in ledger if lr["space"] == "exterior"}

    def wrong(row) -> bool:
        if not row.get("src") or row["seat"].get("mode") in ("on", "free", "above") or row.get("kind") not in PATCH_KINDS:
            return False
        r_src = by_src[row["src"]]
        return not water_kept(S.wet(r_src["pos"][0], r_src["pos"][1], 16), G.wet(row["pos"][0], row["pos"][1], 16))

    # a door never leaves its building: a cluster whose door is on the wrong side moves whole
    by_cluster: dict[str, list[dict]] = {}
    for row in our:
        by_cluster.setdefault(row.get("cluster"), []).append(row)
    # one grid of every solid, each test leaving out the pieces being moved, re-bucketed when they move
    solid_grid = overlap.Grid([r for r in our if r.get("kind") in overlap.SOLID], bases)
    for cid, rows in sorted(by_cluster.items(), key=lambda kv: str(kv[0])):
        if not any(r.get("kind") == "door" and wrong(r) for r in rows):
            continue
        # ... and never into another cluster's piece (separate's rule, kept after it)
        solids = [r for r in rows if r.get("kind") in overlap.SOLID]
        best = None
        for d in [0.0] + CLUSTER_NUDGE:
            for k in range(16):
                dx, dy = d * math.cos(k * math.pi / 8), d * math.sin(k * math.pi / 8)
                for r in rows:
                    r["pos"][0] += dx
                    r["pos"][1] += dy
                bad_doors = sum(1 for r in rows if r.get("kind") == "door" and wrong(r))
                n = sum(1 for r in rows if wrong(r))
                hits = solid_grid.hits(solids, z=False, skip=rows) if bad_doors == 0 else 0
                for r in rows:
                    r["pos"][0] -= dx
                    r["pos"][1] -= dy
                score = (bad_doors, hits, n, d)
                if best is None or score < best[0]:
                    best = (score, dx, dy)
                if d == 0.0:
                    break
            if best[0][:3] == (0, 0, 0):
                break
        _, dx, dy = best
        for r in rows:
            r["pos"][0], r["pos"][1] = round(r["pos"][0] + dx, 2), round(r["pos"][1] + dy, 2)
            solid_grid.move(r)
            lr = lrow_of[r["id"]]
            if lr["status"] == "placed" and (dx or dy):
                lr["status"] = "adapted"
        fit.local.setdefault(cid, {})["nudge"] = [round(dx, 1), round(dy, 1)]
    for row in sorted(our, key=lambda r: r["id"]):
        if not row.get("src") or row["seat"].get("mode") in ("on", "free", "above") or row.get("kind") not in PATCH_KINDS:
            continue
        r_src = by_src[row["src"]]
        want = S.wet(r_src["pos"][0], r_src["pos"][1], 16)
        x, y = row["pos"][0], row["pos"][1]
        if water_kept(want, G.wet(x, y, 16)):
            continue
        solid = row.get("kind") in overlap.SOLID

        def clear_at(sx, sy):   # never nudged into another thing (nor another into it)
            if not solid:
                return True
            moved = {**row, "pos": [sx, sy, row["pos"][2]]}
            return solid_grid.hits([moved], z=False, skip=[row]) == 0
        spot = next(((x + d * math.cos(a), y + d * math.sin(a)) for d in NUDGE_STEPS
                     for a in (k * math.pi / 4 for k in range(8)) if G.wet(x + d * math.cos(a), y + d * math.sin(a), 16) == want
                     and G.has(x + d * math.cos(a), y + d * math.sin(a))
                     and clear_at(x + d * math.cos(a), y + d * math.sin(a))), None)
        lr = lrow_of[row["id"]]
        if spot:
            row["pos"][0], row["pos"][1] = round(spot[0], 2), round(spot[1], 2)
            solid_grid.move(row)
            lr["status"] = "adapted" if lr["status"] == "placed" else lr["status"]
            lr["nudge"] = round(geom.dist((x, y), spot), 1)
        else:
            gone[row["id"]] = (f"no {'water' if want else 'dry land'} within {NUDGE_STEPS[-1]:.0f} units of its fitted spot;"
                               " our water and land are kept as they are")
    # what stood on a dropped thing goes with it
    changed = True
    while changed:
        changed = False
        for row in our:
            if row["id"] not in gone and row["seat"].get("on") in gone:
                gone[row["id"]] = "stood on a thing that was dropped"
                changed = True
    for row in our:
        if row["id"] in gone:
            lr = lrow_of[row["id"]]
            lr.update({"status": "dropped", "why": gone[row["id"]]})
            lr.pop("as", None)
    our = [r for r in our if r["id"] not in gone]
    our_id = {k: v for k, v in our_id.items() if v not in gone}
    for row in our:
        if (row.get("enable_parent") or {}).get("ref") in gone:
            row.pop("enable_parent")
        if row.get("linked"):
            row["linked"] = [lk for lk in row["linked"] if lk.get("ref") not in gone]

    # --- land patches, the last resort: only to ease the ground under a building, bounded, never across the
    # waterline ---
    sums: dict[tuple, dict] = {}
    norm = relief_norm(S, ext, bases)
    if dec.get("keep_patches", True):
        for row in sorted((r for r in our if r.get("kind") == "building" and r.get("src")), key=lambda r: r["id"]):
            f = row["seat"].get("foot")
            if not f or row["seat"].get("mode") != "ground":
                continue
            r_src = by_src[row["src"]]
            src_rel = foot_relief(S, r_src["pos"][0], r_src["pos"][1], r_src["rot"][2], f)
            need = patch_for(G, S, r_src, row["pos"][0], row["pos"][1], row["rot"][2], f, row["kind"],
                             src_rel, "relief", row["seat"], norm)
            if not need:
                continue
            target, why = need
            verts = patch_verts(G, row["pos"][0], row["pos"][1], row["rot"][2], f, target, PATCH_MAX)
            if not verts:
                continue
            G.apply_patches([{"cell": list(k), "verts": v} for k, v in verts.items()])
            label = f"{row.get('cluster')} {row['base']}: {why}"
            lr = lrow_of[row["id"]]
            if lr["status"] == "placed":
                lr["status"] = "adapted"
            lr["patch"] = why
            for cell, vs in verts.items():
                c = sums.setdefault(cell, {"verts": {}, "why": []})
                for rr, cc, dz in vs:
                    c["verts"][(rr, cc)] = round(c["verts"].get((rr, cc), 0.0) + dz, 1)
                if label not in c["why"]:
                    c["why"].append(label)
    land = [{"cell": list(cell), "verts": [[k[0], k[1], v] for k, v in sorted(c["verts"].items()) if abs(v) >= 1],
             "why": "; ".join(c["why"]), "by": "draft"} for cell, c in sorted(sums.items())]
    # a flight of the source's steps that abuts a deck a little off its height hangs flush on it (one walked surface)
    from tools.places.draft import walk
    walk.flush_steps(our, bases)
    lights.follow(our, by_src, bound, lambda cid: fit.per[cid].rot)   # each light at its place by its fixture
    seat_all(our, G)

    # --- interiors ---
    ext_doors = [by_src[r["src"]] for r in our if r.get("door") and r["door"].get("to_space") in src.spaces
                 and r["door"]["to_space"] != "exterior"]
    spaces = interiors.plan(place_id, src, ext_doors, our_id, bases, replace, ledger, vary=bool(dec.get("vary_interiors")))
    our_by_id = {r["id"]: r for r in our}
    for sid, sp in spaces.items():
        if sp["parent"] == "exterior":
            row = our_by_id[sp["door_from"]]
            row["door"] = {**row["door"], "to_space": sid, "to_ref": sp["door_back"]}
            for door_out, back in sp.get("also") or []:   # a building's further doors, each paired with its own inside
                our_by_id[door_out]["door"] = {**our_by_id[door_out]["door"], "to_space": sid, "to_ref": back}
    copies: dict[str, list[str]] = {}
    for sid, sp in spaces.items():
        copies.setdefault(sp["src_space"], []).append(sid)
    for sp_id, sp in sorted(src.spaces.items()):
        if sp_id == "exterior":
            continue
        if sp_id in copies:
            # a copied space is accounted whole: every ref but its actors comes across in each copy
            ledger.append({"src": "*", "space": sp_id, "status": "placed", "as": sorted(copies[sp_id]),
                           "count": sum(1 for r in sp.refs if r.get("kind") != "actor")})
            continue
        for r in sp.refs:
            ledger.append({"src": r["id"], "space": sp_id, "status": "dropped",
                           "why": "its interior is not reached by any placed door"})

    # --- paths ---
    def front(src_door: dict) -> tuple[float, float]:
        return src_outside(src, src_door)

    our_row_of_src = {r["src"]: r for r in our if r.get("src")}

    def to_ours(src_ref_id: str, p) -> tuple[float, float]:
        """A source point near a placed ref, taken with that ref as it was finally placed (fit, then any nudge)."""
        row = our_row_of_src[src_ref_id]
        xf = fit.per[row["cluster"]]
        m, at = xf.pt(*p), xf.pt(*by_src[src_ref_id]["pos"][:2])
        return (m[0] + row["pos"][0] - at[0], m[1] + row["pos"][1] - at[1])

    nodes_src, nodes_our = {}, {}
    for d in ext_doors:
        f = front(d)
        nodes_src[d["id"]] = f
        nodes_our[d["id"]] = to_ours(d["id"], f)
    landing = next((c for c in clusters if c.kind == "landing"), None)
    if landing:
        # the landing's shore end: from its member nearest the town, walk towards the town until dry land
        cand = [by_src[i] for i in landing.members if by_src[i].get("kind") not in VEG and i in our_row_of_src]
        first = min(cand, key=lambda r: (geom.dist(r["pos"], pivot), r["id"]))
        start = first["pos"]
        d = geom.dist(start, pivot) or 1.0
        ux, uy = (pivot[0] - start[0]) / d, (pivot[1] - start[1]) / d
        land_src = (start[0], start[1])
        for k in range(int(d // 64)):
            p = (start[0] + ux * 64 * k, start[1] + uy * 64 * k)
            if not S.wet(*p):
                land_src = p
                break
        nodes_src["landing"] = land_src
        # on our side the shore end is where the landing's own pieces meet our dry ground: the dry spot nearest any of
        # them (of two as near, the one nearer the town), never a bank the landing does not reach
        q, best = to_ours(first["id"], land_src), None
        for row in our:
            if row.get("cluster") != landing.id or row.get("kind") not in ("building", "static"):
                continue
            for ring in [0.0] + [float(v) for v in range(64, 1025, 64)]:
                if best is not None and ring > best[0]:
                    break
                spots = [(row["pos"][0] + ring * math.cos(t), row["pos"][1] + ring * math.sin(t))
                         for t in (k * math.pi / 8 for k in range(16 if ring else 1))]
                dry = [sp for sp in spots if G.has(*sp) and not G.wet(sp[0], sp[1], 16)]
                if dry:
                    sp = min(dry, key=lambda sp: (geom.dist(sp, anchor), sp))
                    cand = (ring, geom.dist(sp, anchor), sp)
                    best = cand if best is None or cand < best else best
                    break
        nodes_our["landing"] = best[2] if best else q

    # a camp (beds in the open: the guards' tents) is a stop of its sleepers' day like a door: a street reaches its
    # edge, the first point out of its tents from its bed nearest the town
    src_solid = [r for r in ext if r.get("kind") == "building" and geom.foot(r, bases)]
    camps: dict[str, dict] = {}
    for r in ext:
        if r.get("kind") == "furniture" and r["id"] in our_row_of_src and r["id"] in of \
                and interiors.is_bed(bases.get(r.get("base")) or {}):
            cur = camps.get(of[r["id"]])
            if cur is None or (geom.dist(r["pos"], pivot), r["id"]) < (geom.dist(cur["pos"], pivot), cur["id"]):
                camps[of[r["id"]]] = r
    for cid, bed in sorted(camps.items()):
        d = geom.dist(bed["pos"], pivot) or 1.0
        ux, uy = (pivot[0] - bed["pos"][0]) / d, (pivot[1] - bed["pos"][1]) / d
        edge = None
        for k in range(1, int(min(d, 2048) // 64)):
            p = (bed["pos"][0] + ux * 64 * k, bed["pos"][1] + uy * 64 * k)
            if not S.wet(*p) and not any(geom.contains_xy(o, bases, p[0], p[1], 64) for o in src_solid
                                         if geom.dist(o["pos"], p) < 2048):
                edge = p
                break
        if edge:
            nodes_src[f"camp.{cid}"] = edge
            nodes_our[f"camp.{cid}"] = to_ours(bed["id"], edge)

    # the source's streets: its painted roads, its walkways, its navmesh's preferred paths
    paint = paths_mod.road_points(src.exterior.path)
    paint_grid = {(round(x / 128), round(y / 128)) for x, y in paint}
    walk_src = [r for r in ext if r.get("kind") in ("building", "static") and paths_mod.walked(
        bases.get(r["base"]))]
    prefer = {(int(x // 128), int(y // 128)) for x, y in paint}
    for r in walk_src:
        for x, y in foot_points(r["pos"][0], r["pos"][1], r["rot"][2], geom.foot(r, bases), 5):
            prefer.add((int(x // 128), int(y // 128)))
    nav = NavGraph(src.exterior.navmesh, prefer)
    edges = network(nodes_src, nav)
    max_slope = max(STREET_SLOPE_MIN, min(STREET_SLOPE_MAX, sorted(
        [paths_mod.route_slope(S, simplify(pts, 32)) for _, _, pts in edges] or [STREET_SLOPE_MIN])[
        int(0.9 * (len(edges) - 1)) if edges else 0] + 5))
    # where our streets may not go: water with no walkway of ours over it, inside a building
    walk_our = [r for r in our if r.get("src") in {w["id"] for w in walk_src}]
    blocked_cells: set = set()
    blocked_by: dict = {}     # cell -> ids of the buildings standing in it (a link is free of the one its end is in)
    for r in our:
        f = geom.foot(r, bases)
        if r.get("kind") == "building" and f and r not in walk_our and not geom.underfoot(r, bases, G):
            rad = geom.reach(r, bases)
            for i in range(round((r["pos"][0] - rad - 80) / 128), round((r["pos"][0] + rad + 80) / 128) + 1):
                for j in range(round((r["pos"][1] - rad - 80) / 128), round((r["pos"][1] + rad + 80) / 128) + 1):
                    if geom.contains_xy(r, bases, i * 128.0, j * 128.0, 80):
                        blocked_cells.add((i, j))
                        blocked_by.setdefault((i, j), set()).add(r["id"])
    walk_cells: set = set()
    for r in walk_our:
        # the cells whose middle is on the deck, and those its long middle line runs through (a deck narrower than a
        # cell): a cell only brushed by the deck's edge is open water, and a link routed through it would run beside
        # the deck, not on it
        rad = geom.reach(r, bases)
        for i in range(round((r["pos"][0] - rad) / 128), round((r["pos"][0] + rad) / 128) + 1):
            for j in range(round((r["pos"][1] - rad) / 128), round((r["pos"][1] + rad) / 128) + 1):
                if geom.contains_xy(r, bases, i * 128.0, j * 128.0):
                    walk_cells.add((i, j))
        walk_cells.update((round(x / 128), round(y / 128)) for x, y in geom.middle_line(r, bases, 64.0))

    def blocked(x, y) -> bool:
        k = (round(x / 128), round(y / 128))
        return k in blocked_cells or (G.wet(x, y, 8) and k not in walk_cells)
    bridges: list[dict] = []
    walk_base = None
    if walk_src:
        counts: dict[str, int] = {}
        for r in walk_src:
            kb = (replace.get(r["base"]) or {}).get("base", r["base"])
            if not paths_mod.is_deck(bases.get(kb)):
                continue    # a bridge is laid of level walkway pieces a person walks on, never a flight or a board
            if not (bases.get(kb) or {}).get("nordic") and geom.foot({"base": kb, "kind": "building"}, bases):
                counts[kb] = counts.get(kb, 0) + 1
        walk_base = max(sorted(counts), key=lambda kb: counts[kb]) if counts else None
    if walk_src and walk_base is None:
        wb = io.walkway_base()      # the source walks on none: the style's own walkway piece
        if wb:
            bases.setdefault(wb["key"], wb)
            walk_base = wb["key"]

    def bridge_over(route, k) -> list[dict]:
        if not walk_base:
            return []
        return bridges_mod.over(place_id, route, k, walk_base, bases, G, our + bridges)

    # Every link is routed on our ground, our decks counting as ground: over land and the place's own walkways
    # wherever they lead, crossing open water only where nothing else joins the two ends, and then where it is
    # narrowest (walkway pieces carry it there). The routed line is eased into a curve, so a street bends with the
    # land and a boardwalk's line follows its decks. A link with an end on the water (a door on a ship or a pier)
    # or mostly over water is a walkway.
    def walked(x, y):
        """The height one walks at: the ground, or the water's surface (a deck's level) over water."""
        h, w = G.height(x, y), G.water(x, y)
        return h if w is None or h is None or h >= w else w

    def open_water(x, y) -> bool:
        return G.wet(x, y, 8) and (round(x / 128), round(y / 128)) not in walk_cells

    # a path goes round the trees and rocks that stand in its way, as a walked path does (and fewer are cleared for
    # it): the cell a trunk stands in costs dear, the cells beside it somewhat
    crowd: dict = {}
    for r in (grd.exterior.refs if grd.exterior else []):
        if r.get("kind") in ("tree", "rock") and r.get("layer", "world") == "world":
            ci, cj = round(r["pos"][0] / 128), round(r["pos"][1] / 128)
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    crowd[(ci + di, cj + dj)] = crowd.get((ci + di, cj + dj), 0.0) + (1.0 if not di and not dj else 0.4)

    by_wall = {(i + di, j + dj) for (i, j) in blocked_cells for di in (-1, 0, 1) for dj in (-1, 0, 1)} - blocked_cells
    trodden: set = set()      # cells of the links already laid: later links take them, so paths share a stretch

    def dear(x, y, crossing=False) -> float:
        """A step's cost on our ground: the going underfoot, trees and rocks in the way, a wall close beside, less
        where a path already runs; open water dear when a crossing is allowed."""
        k = (round(x / 128), round(y / 128))
        d = 1.0 + GOING_DEAR * paths_mod.going(x, y) + TREE_DEAR * crowd.get(k, 0.0) + (WALL_DEAR if k in by_wall else 0.0)
        if k in trodden:
            d *= TRODDEN
        return d * paths_mod.WATER_DEAR if crossing and open_water(x, y) else d

    def own(*pts) -> set:
        """The buildings a link's ends stand in (a ship's hatch is on its ship's deck): the link walks those, and no
        other building."""
        ids: set = set()
        for q in pts:
            ids |= blocked_by.get((round(q[0] / 128), round(q[1] / 128)), set())
        return ids

    afloat = {n for n, p in nodes_our.items() if n != "landing" and G.wet(p[0], p[1], 16)}
    paths_src, paths_our = [], []
    for k, (a, b, pts) in enumerate(edges):
        street = sum(nav.pref[nav.nearest(p)] for p in pts[1:-1]) * 2 >= max(1, len(pts) - 2) if nav else True
        width = paths_mod.width_from_paint(pts, paint_grid, STREET_WIDTH if street else PATH_WIDTH)
        guide = [nodes_our[a]] + [fit.warp(*p) for p in simplify(pts, 32)[1:-1]] + [nodes_our[b]]
        hug = 0.5 if len(guide) > 2 else 0.0    # the source's own street is kept to; a bare straight line is not
        mine = own(nodes_our[a], nodes_our[b])

        def walled(x, y, mine=mine) -> bool:
            return bool(blocked_by.get((round(x / 128), round(y / 128)), set()) - mine)

        def shut(x, y, walled=walled) -> bool:
            return walled(x, y) or open_water(x, y)
        routed = paths_mod.astar(G, nodes_our[a], nodes_our[b], shut, max_slope, guide, level=walked,
                                 dear=dear, bank=lambda x, y: G.wet(x, y, 8), hug=hug)
        keep_off = shut
        if routed is None:
            # our water parts what the source joined: cross it where it is narrowest, and carry the link there on the
            # source's own walkway pieces (a bridge the place needs that the source lacks, in the source's style)
            routed = paths_mod.astar(G, nodes_our[a], nodes_our[b], walled, max_slope, guide, level=walked,
                                     dear=lambda x, y: dear(x, y, True),
                                     bank=lambda x, y: G.wet(x, y, 8), hug=hug)
            keep_off = walled
        line = paths_mod.smooth(routed, shut) if routed else guide   # eased, never off a deck or the land into water
        if routed and keep_off is walled:
            bridges.extend(bridge_over(line, k))
        for q in line:
            trodden.add((round(q[0] / 128), round(q[1] / 128)))
        laid = simplify([(round(p[0], 1), round(p[1], 1)) for p in line], 8)
        wet = sum(1 for p in laid if G.wet(*p)) > len(laid) / 2
        deck = wet or a in afloat or b in afloat
        paths_src.append({"points": [list(p) for p in pts], "width": PATH_WIDTH if deck else width})
        paths_our.append({"id": f"{place_id}.path.{k + 1:02d}",
                          "kind": "walkway" if deck else "street" if street else "path",
                          "points": [list(p) for p in laid], "width": PATH_WIDTH if deck else width,
                          "style": "boardwalk" if deck else "dirt", "from": a, "to": b,
                          "laid": "routed on our ground and decks" if routed else "the source's line, mapped"})

    from tools.places.draft.walk import deck_heights
    deck_heights(our, bases)   # one stands on a walkway's deck (its mesh's top surface), not on its rails
    # --- doors: where one arrives outside each door, on our ground, and which way the door opens ---
    our_by_id = {r["id"]: r for r in our}
    pairs = [(sp, a, b) for _, sp in sorted(spaces.items()) if sp["parent"] == "exterior"
             for a, b in [(sp["door_from"], sp["door_back"])] + [tuple(x) for x in sp.get("also") or []]]
    for sp, door_out, door_in in pairs:   # every door into the place's rooms, a building's further doors among them
        ext_door = our_by_id[door_out]
        p = nodes_our.get(ext_door["src"])
        back = next((r for r in sp["overrides"] if r["id"] == door_in), None)
        if p is None or back is None:
            continue
        # one arrives on dry ground clear of every placed thing's body (geom.stands_in, the build's own test): step
        # out along the way out, then round it. A door standing on a thing (a ship's hatch) lands one on that thing.
        sup = our_by_id.get(ext_door["seat"].get("on")) if ext_door["seat"].get("mode") == "on" else None
        near = [r for r in our + bridges if r.get("kind") in geom.SOLID_KINDS and r is not ext_door and r is not sup
                and math.dist(r["pos"][:2], ext_door["pos"][:2]) < 4096]

        def stand_z(q):
            if sup is not None and geom.contains_xy(sup, bases, q[0], q[1]):
                return ext_door["pos"][2]
            g = G.height(*q)
            if g is None:
                return None
            # over water one stands on a deck laid over it (a bridge, a pier), else on the drowned ground
            w = G.water(*q)
            lvl = max(g, w) if w is not None else g
            h = geom.stand_height(q[0], q[1], lvl, near, bases)
            return h if h > lvl or lvl == g else g

        def clear(q):
            z = stand_z(q) if G.has(*q) else None
            if z is None:
                return False
            w = G.water(*q)
            if (G.wet(q[0], q[1], 16) and not G.wet(ext_door["pos"][0], ext_door["pos"][1], 16)
                    and z != ext_door["pos"][2] and not (w is not None and z > w)):
                return False
            return not any(geom.stands_in(r, bases, (q[0], q[1], z)) for r in near)
        maker = (back.get("door") or {}).get("to_pos")
        if maker and clear(maker[:2]):   # the maker's own arrival, carried with the building, where one can stand
            h = stand_z(maker[:2])
            arrival = [round(maker[0], 2), round(maker[1], 2), round(h if h is not None else maker[2], 2)]
            back["door"] = {**back["door"], "to_pos": arrival}
            ext_door["door"] = {**ext_door["door"], "arrival": arrival}
            continue
        if not clear(p):
            d0 = math.dist(p, ext_door["pos"][:2]) or 1.0
            ux, uy = (p[0] - ext_door["pos"][0]) / d0, (p[1] - ext_door["pos"][1]) / d0
            cands = [(ext_door["pos"][0] + ux * r_, ext_door["pos"][1] + uy * r_) for r_ in (96.0, 160.0, 224.0, 288.0, 384.0)]
            cands += [(p[0] + r_ * math.sin(t), p[1] + r_ * math.cos(t)) for r_ in (64.0, 128.0, 192.0, 256.0)
                      for t in (k * math.pi / 8 for k in range(16))]
            p = next((q for q in cands if clear(q)), p)
            nodes_our[ext_door["src"]] = p
        h = stand_z(p)
        out_yaw = math.atan2(p[0] - ext_door["pos"][0], p[1] - ext_door["pos"][1]) % (2 * math.pi)
        arrival = [round(p[0], 2), round(p[1], 2), round(h if h is not None else ext_door["pos"][2], 2)]
        back["door"] = {**back["door"], "to_pos": arrival, "to_rot": [0.0, 0.0, round(out_yaw, 5)]}
        if maker:
            back["arrival_kept"] = ("the maker's arrival stands off dry ground or in a placed thing here: set a step "
                                    "out along the way from the door, facing away from it")
        ext_door["door"] = {**ext_door["door"], "arrival": arrival}

    if bridges:
        our.extend(bridges)
        walk_cells.update((round(r["pos"][0] / 128), round(r["pos"][1] / 128)) for r in bridges)
        seat_all(our, G)

    # --- vegetation clearance ---
    src_buildings = [r for r in ext if r.get("kind") == "building"]
    src_veg = [r for r in ext if r.get("kind") in clearmod.CLEARED_KINDS]
    clearance = clearmod.measure(src_veg, src_buildings, bases, paths_src, list(nodes_src.values()))
    our_buildings = [r for r in our if r.get("kind") == "building"]
    footprints = [r for r in our if geom.foot(r, bases) and (r.get("kind") not in VEG or r.get("kind") in geom.SOLID_KINDS)]
    world = [r for r in (grd.exterior.refs if grd.exterior else []) if r.get("layer", "world") == "world"]
    clear_rows = clearmod.apply(world, clearance, our_buildings, bases, paths_our, list(nodes_our.values()), footprints)
    from tools.places.draft import bodies
    solid = bodies.load(bases)
    if solid is not None:
        clear_rows += clearmod.across(world, {r.get("ref") for r in clear_rows}, paths_our, list(nodes_our.values()), solid)

    # --- people ---
    folk, factions, stations = draft_people(place_id, rec, gives, src, bases, our, spaces, clusters, fit, of,
                                            nodes_our, paths_our, dec, ledger, G, identities.read(place_id, places))
    lit = lights.station_lights(place_id, our, stations)   # what we add is lit as Skyrim lights it
    our.extend(lit)
    from tools.places.draft import hang
    hung, hb = hang.rows_for(place_id, our, bases, G)      # rope lanterns on the Hist and the trees round it
    our.extend(hung)
    bases.update({k: hb[k] for k in hang.LANTERNS if k in hb})
    from tools.places.draft import sap
    sap_none: list[dict] = []
    pools, sb = sap.rows_for(place_id, our, bases, G, sap_none)   # a sap pool at the roots of each living Hist
    our.extend(pools)
    bases.update({k: sb[k] for k in (sap.POOL,) if k in sb})
    seat_all(our, G)
    hollow = sap.dish(G, our, bases, {tuple(r["cell"]) for r in land})   # each pool in its hollow
    land += hollow
    G.apply_patches(hollow)
    seat_all(our, G)

    # --- write ---
    io.write_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl", our)
    for sid, sp in sorted(spaces.items()):
        sdir = pdir / "spaces" / sid
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "space.json").write_text(json.dumps({"space_id": sid, "copy_of": sp["copy_of"], "name": sp["name"],
                                                     "door_from": sp["door_from"], "parent": sp["parent"],
                                                     "room": sp["room"]},
                                                    indent=1) + "\n")
        io.write_jsonl(sdir / "refs.jsonl", sp["overrides"])
    # spaces no longer drafted are removed
    for old in (pdir / "spaces").iterdir():
        if old.is_dir() and old.name != "exterior" and old.name not in spaces:
            for f in old.iterdir():
                f.unlink()
            old.rmdir()
    io.write_jsonl(pdir / "land.jsonl", land)
    io.write_jsonl(pdir / "clear.jsonl", clear_rows)
    io.write_jsonl(pdir / "paths.jsonl", paths_our)
    who = identities.read(place_id, places)
    people.give_to_residents(folk, gives, who, next(iter((stations.get("found") or {}).get("shrine") or []), None),
                             people.routes_of(place_id))
    people.apply_identities(folk, who)
    io.write_jsonl(pdir / "people.jsonl", folk)
    io.write_jsonl(pdir / "ledger.jsonl", sorted(ledger, key=lambda r: (r["space"], r["src"])))
    centre = fit.xf.to
    reach = max((geom.dist(r["pos"], centre) + geom.radius(r, bases) for r in our if r.get("kind") not in VEG),
                default=0.0)
    radius_m = int(math.ceil(reach / UNITS_PER_M / 5.0) * 5)
    counts = {
        "source_refs": len(ledger),
        "placed": sum(1 for r in ledger if r["status"] == "placed"),
        "adapted": sum(1 for r in ledger if r["status"] == "adapted"),
        "replaced": sum(1 for r in ledger if r["status"] == "replaced"),
        "dropped": sum(1 for r in ledger if r["status"] == "dropped"),
        "exterior_refs": len(our), "clusters": len(clusters), "land_patches": len(land), "plants_cleared": len(clear_rows),
        "paths": len(paths_our), "interiors": len(spaces),
        "people": {k: sum(1 for p in folk if p["role"] == k) for k in sorted({p["role"] for p in folk})},
        "beds": sum(b["sleeps"] for sp in spaces.values() for b in interiors.beds_in(
            src.spaces[sp["src_space"]].refs, bases, sp["room"], sp["copy_of"])),
    }
    place.pop("needs_look", None)
    place.update({
        "fit": {**fit.as_dict(), "clusters_info": [c.as_dict() for c in clusters], "relief_norm": norm,
                "patch_max": PATCH_MAX},
        "clearance": clearance,
        "factions": factions,
        "stations": stations,
        "lights": {"added": [{"id": r["id"], "base": r["base"], "on": r["seat"]["on"]} for r in lit]},
        "hang": {"added": [{"id": r["id"], "base": r["base"], "on": r["seat"]["on"]} for r in hung]},
        "sap": {"added": [{"id": r["id"], "on": r["id"].split(".sap.", 1)[1]} for r in pools], **({"none": sap_none} if sap_none else {})},
        "ground": {"bundle": f"ground.{place_id}", "sha": G.sha, "stamp": grd.stamp()},
        "source": {"bundle": f"src.{place['source_id']}", "stamp": src.stamp()},
        "radius_m": radius_m,
        "counts": counts,
        "draft_key": key,
    })
    pj.write_text(json.dumps(place, indent=1, ensure_ascii=False) + "\n")
    # every place file in the contract's one order and text (the studio's writer), so a finalise diffs only its edits
    from tools.places import edits
    edits.write_place(pdir, edits.load_place(pdir))
    # the things added in rooms (those outside are placed above), then each room's name from who lives and works in it
    from tools.places.draft import names, stages
    counts["add"] = stages.run("add", place_id, places, bundles, log=lambda *_: None)
    st = stages.Standing(place_id, places, bundles)
    names.apply(st, lambda *_: None, gives)
    # the day and the late evening Skyrim's kind of place has, over the place's own public spots (the people stage's)
    spots, inside = people.public_spots(st.place, st.ext)
    people.days(st.files["people"], rec.get("place_kind_id"), spots=spots, inside=inside, holds=stages.venues(st),
                hearths=stages.hearths(st), where=stages.door_spots(st))
    from tools.places import life      # each a day and a spot of their own (town-life.md rules 31, 32, 34)
    people.stagger(st.files["people"])
    people.spread(st.files["people"], life.spots({"place": st.place, "folk": st.files["people"], "bases": st.bases,
                                                  "refs": [dict(r, space=r.get("space") or "exterior") for r in st.ext]}))
    st.write()
    # a first spot for each quest thing the records put here (never over the owner's)
    counts["quests"] = stages.run("quests", place_id, places, bundles, log=lambda *_: None)
    return counts


SHRINE_GIVE = "shrine-blessing"
# a living Hist itself (its tree or trunk), never a gland growth, its roots, a dead twin or its pool
SHRINE_EDID = re.compile(r"^hist(?:tree|trunk)\d+(?:moss)?$|shrine|altar", re.I)
SHRINE_BASE = "King of the Murkmire.esp:0D72B8"   # HistTree04: a young Hist, some 6 m tall


def shrine_swap(row: dict, dec: dict, bases: dict) -> bool:
    """The Hist an added shrine stands as, when the record asks for more than a young one (a city's great tree):
    `draft.shrine` {base, scale?} names it, and the added row takes that base and scale in its own place and id.
    True when the row changed."""
    want = dec.get("shrine") or {}
    if not want.get("base") or not str(row.get("why", "")).startswith("shrine:"):
        return False
    scale = float(want.get("scale", 1.0))
    if row["base"] == want["base"] and float(row.get("scale", 1.0)) == scale:
        return False
    row["base"], row["scale"] = want["base"], scale
    f = geom.foot(row, bases)
    if f:
        row["seat"] = dict(row.get("seat") or {"mode": "ground", "dz": 0.0}, foot=f)
    row["why"] = ("shrine: the record promises a Hist blessing and names the place's own great tree; the source has "
                  "no Hist, so the great Hist the record names (draft.shrine) stands in the town's middle")
    return True


def add_shrine(place_id, gives, our, bases, stations, centre, paths_our, G) -> None:
    """A promised shrine blessing needs a thing to carry it: the source's own Hist or shrine when it placed one,
    else a young Hist added where a town's shrine stands (its square, the town's middle), clear of buildings and
    streets. Recorded in stations (found or added) as `shrine`."""
    if not any(g["give_kind_id"] == SHRINE_GIVE for g in gives):
        return
    stations["needed"] = sorted(set(stations["needed"]) | {"shrine"})
    have = sorted((math.dist(r["pos"][:2], centre[:2]), r["id"]) for r in our
                  if r.get("layer") == "place" and r.get("kind") != "door"
                  and SHRINE_EDID.search(str((bases.get(r["base"]) or {}).get("edid", ""))))
    have = [i for _, i in have[:1]]   # one blessing, at the Hist nearest the town's middle
    stations["found"]["shrine"] = have
    if have:
        return
    bases.update(io.catalogue_bases({SHRINE_BASE} - set(bases)))
    b = bases.get(SHRINE_BASE)
    if not b:
        stations["missing"].append("shrine")
        return
    probe = {"base": SHRINE_BASE, "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    rad = geom.radius(probe, bases)
    solids = [r for r in our if r.get("kind") in geom.SOLID_KINDS]
    for ring in [0.0] + [128.0 * k for k in range(1, 24)]:
        for j in range(1 if ring == 0 else 16):
            t = j * math.pi / 8
            q = (centre[0] + ring * math.sin(t), centre[1] + ring * math.cos(t))
            if not G.has(*q) or G.wet(q[0], q[1], 16):
                continue
            if paths_our and paths_mod.dist_to_paths(q, paths_our) < rad:
                continue
            if any(math.dist(q, r["pos"][:2]) < rad + geom.radius(r, bases) for r in solids):
                continue
            row = {"id": io.mint(place_id, "station", "shrine"), "base": SHRINE_BASE, "kind": "static",
                   "pos": [round(q[0], 2), round(q[1], 2), 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0,
                   "layer": "place", "flags": [], "src": None, "seat": {"mode": "ground", "dz": 0.0},
                   "why": "shrine: the record promises a Hist blessing; the source has no Hist, so a young one "
                          "stands in the town's middle"}
            f = geom.foot(row, bases)
            if f:
                row["seat"]["foot"] = f
            our.append(row)
            stations["added"].append({"station": "shrine", "id": row["id"], "base": SHRINE_BASE,
                                      "space": "exterior", "by": None})
            stations["found"]["shrine"] = [row["id"]]
            return
    stations["missing"].append("shrine")


# A smith's yard as Bethesda lays one (Riverwood's, Skyrim.esm, measured in the forge's own frame: x right, y
# ahead, yaw relative to the forge's): the grindstone beside the forge, the workbench and the tanning rack across the
# yard behind it, each turned to face the yard where its user stands.
YARD = {"grindstone": (3.0, -179.0, 296.0), "armour-workbench": (-354.0, 91.0, 162.0),
        "tanning-rack": (-204.0, -103.0, 251.0)}
GOING_DEAR = 1.2         # how much dearer the hardest going underfoot is than the easiest
WALL_DEAR = 0.8          # a step in a cell right beside a wall: a path keeps to the middle of a gap
TRODDEN = 0.55           # a step where a path already runs costs this much of a fresh one: links share a stretch
TREE_DEAR = 1.5          # how much dearer a street's step is in a cell a world tree or rock stands in
FLOOR = re.compile(r"road|dock|boardwalk|walkway|pier|jetty", re.I)
YARD_PAD = 24.0          # the least gap between two placed bodies
DOOR_CLEAR = 256.0       # no station within this of a door
YARD_RINGS = (224.0, 320.0, 448.0, 576.0, 704.0, 896.0, 1152.0, 1408.0)


def _station_row(place_id, st, b, x, y, yaw, owner) -> dict:
    why = f"{st}: promised by the place record ({owner['role']}'s work), lacking in the source"
    return {"id": io.mint(place_id, "station", st), "base": b["key"], "kind": "furniture",
            "pos": [round(x, 2), round(y, 2), 0.0], "rot": [0.0, 0.0, round(yaw % (2 * math.pi), 5)],
            "scale": 1.0, "layer": "place", "flags": [], "src": None, "seat": {"mode": "ground", "dz": 0.0},
            "why": why + (f" ({b['fallback']})" if b.get("fallback") else "")}


def _floor(o: dict, bases: dict) -> bool:
    """A piece one walks on (a road, a deck, a pier): a station may stand on it, as on the ground."""
    b = overlap.box(o, bases)
    m = str((bases.get(o.get("base")) or {}).get("model", ""))
    return bool(b) and (FLOOR.search(m) is not None or b[1][2] <= geom.STEP)


def yard_clear(row, near, doors, paths_our, G, bases, mine=()) -> bool:
    """A station stands clear: on dry ground at its corners, its body clear of every placed solid (and of the
    yard's other pieces) by true record box, clear of doors and of the streets."""
    f = geom.foot(row, bases, 0.0) or [-32.0, -32.0, 32.0, 32.0]
    pts = foot_points(row["pos"][0], row["pos"][1], row["rot"][2], f, 3)
    for x, y in pts:
        if not G.has(x, y) or G.wet(x, y, 8):
            return False
    for o in list(near) + list(mine):
        if _floor(o, bases):   # on a road or a deck by its edge only, never with its origin in it (the build's rule)
            if overlap.inside(row["pos"], o, bases, z=False, pad=32.0) or overlap.inside(o["pos"], row, bases, z=False):
                return False
        elif overlap.foot_hits(row, o, bases, YARD_PAD / 2):
            return False
    if any(geom.dist(row["pos"], d["pos"]) < DOOR_CLEAR for d in doors):
        return False
    return all(paths_mod.dist_to_paths(q, paths_our) > 16 for q in pts + [tuple(row["pos"][:2])])


def yard_place(place_id, st, b, bases, our, paths_our, G, c, found, owner, added) -> dict | None:
    """Where an added station stands: the forge on clear ground near its worker with room for the yard about it;
    the yard's pieces in Riverwood's layout round the forge; any other station on the nearest clear ground round
    the yard (or round its worker), facing it. Seated on the ground with its true footprint."""
    forge = next((r for r in our if r["id"] in (found.get("forge") or [])), None) \
        if people.STATION_OWNER.get(st) == "smith" else None
    near = [o for o in our if o.get("kind") in overlap.SOLID
            and geom.dist(o["pos"], forge["pos"] if forge is not None else c) < 4096]
    doors = [o for o in our if o.get("door")]
    mine = [r for r in our if r["id"] in {a["id"] for a in added}]
    if st == "forge" or (st in YARD and forge is not None):
        if st == "forge":
            fb = b
            others = [(k, io.station_base(k)) for k in YARD]
            for _, kb in others:
                if kb is not None:
                    bases.setdefault(kb["key"], kb)
            for whole in (True, False):   # the whole yard round it, else the forge alone where it fits
                for ring in YARD_RINGS:
                    for j in range(16):
                        t = j * math.pi / 8
                        qx, qy = c[0] + ring * math.sin(t), c[1] + ring * math.cos(t)
                        for turn in range(8):
                            yaw = t + math.pi + turn * math.pi / 4      # facing back towards its worker first
                            f = _station_row(place_id, st, fb, qx, qy, yaw, owner)
                            if not yard_clear(f, near, doors, paths_our, G, bases, mine):
                                continue
                            # room for the rest of the yard in its layout
                            ok = True
                            for k, kb in (others if whole else []):
                                if kb is None:
                                    continue
                                u, v, dyaw = YARD[k]
                                dx, dy = geom.turn((u, v), yaw)
                                o = _station_row(place_id, k, kb, qx + dx, qy + dy, yaw + math.radians(dyaw), owner)
                                if not yard_clear(o, near, doors, paths_our, G, bases, mine + [f]):
                                    ok = False
                                    break
                            if ok:
                                return _seat_foot(f, bases)
            return None
        u, v, dyaw = YARD[st]
        dx, dy = geom.turn((u, v), forge["rot"][2])
        row = _station_row(place_id, st, b, forge["pos"][0] + dx, forge["pos"][1] + dy,
                           forge["rot"][2] + math.radians(dyaw), owner)
        if yard_clear(row, near, doors, paths_our, G, bases, mine):
            return _seat_foot(row, bases)
    about = forge["pos"] if forge is not None else c
    for ring in ((160.0,) + YARD_RINGS[:4] + (640.0,) if forge is not None else YARD_RINGS):   # in the worker's reach
        for j in range(24):
            t = j * math.pi / 12
            qx, qy = about[0] + ring * math.sin(t), about[1] + ring * math.cos(t)
            for turn in (0.0, math.pi / 2, -math.pi / 2, math.pi):     # facing the yard first
                row = _station_row(place_id, st, b, qx, qy, t + math.pi + turn, owner)
                if yard_clear(row, near, doors, paths_our, G, bases, mine):
                    return _seat_foot(row, bases)
    return None


def _seat_foot(row: dict, bases: dict) -> dict:
    f = geom.foot({"base": row["base"], "kind": "furniture"}, bases)
    if f:
        row["seat"]["foot"] = f
    return row


def room_station(place_id, st, b, bases, src_refs, overrides, pts, into, k, owner) -> dict:
    """An added station indoors: on the floor one walks in on, stepped towards the room's beds (`pts`), clear of the
    room's things by the build's rule. `into` is the arrival inside the room's door; `k` counts the stations this
    worker already has."""
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    if into:
        # on the floor one walks in on (the source's own arrival inside), stepped into the room towards its
        # beds: a point the room's navmesh holds, never a guess at a floor height
        d_ = math.dist(into[:2], (mx, my)) or 1.0
        step = min(192.0 + 64.0 * k, d_ * 0.5)
        cx_, cy_, cz_ = into[0] + (mx - into[0]) / d_ * step, into[1] + (my - into[1]) / d_ * step, into[2]
    else:
        cx_, cy_, cz_ = mx + 128 * (k + 1), my, min(p[2] for p in pts)
    row = {"id": io.mint(place_id, "station", st), "base": b["key"], "kind": "furniture",
           "pos": [round(cx_, 2), round(cy_, 2), round(cz_, 2)], "rot": [0.0, 0.0, 0.0],
           "scale": 1.0, "layer": "place", "flags": [], "src": None, "seat": {"mode": "free"},
           "why": f"{st}: promised by the place record ({owner['role']}'s work), lacking in the source"}
    if b.get("fallback"):
        row["why"] += f" ({b['fallback']})"
    # clear of the room's things by the build's rule (its shell and walls hold the room): the nearest spot
    ov_src = {o.get("src"): o for o in overrides if o.get("src")}
    things = [ov_src.get(r_["id"], r_) for r_ in src_refs] + [o for o in overrides if not o.get("src")]
    things = [t for t in things if t.get("kind") in overlap.SOLID - {"building", "static"}
              and geom.dist(t["pos"], row["pos"]) < 1024]
    x0, y0 = row["pos"][0], row["pos"][1]
    for dx_, dy_ in [(0.0, 0.0)] + list(overlap.SHIFTS):
        row["pos"][0], row["pos"][1] = round(x0 + dx_, 2), round(y0 + dy_, 2)
        if not any(overlap.inside(row["pos"], t, bases, z=False, pad=16) or overlap.inside(t["pos"], row, bases, z=False, pad=16)
                   for t in things):
            break
    return row


def draft_people(place_id, rec, gives, src, bases, our, spaces, clusters, fit, of, nodes_our, paths_our, dec, ledger, G,
                 who: dict | None = None):
    roles_override = dec.get("roles") or {}
    # beds of each copy
    slots: dict[str, list[dict]] = {}
    for sid, sp in sorted(spaces.items()):
        for b in interiors.beds_in(src.spaces[sp["src_space"]].refs, bases, sp["room"], sp["copy_of"]):
            for k in range(b["sleeps"]):
                slots.setdefault(sid, []).append({"space": sid, "ref": b["ref"], "slot": k})
    shared = {sp["src_space"] for sp in spaces.values() if sum(1 for o in spaces.values()
                                                             if o["src_space"] == sp["src_space"]) > 1}
    houses = sorted((sid for sid, sp in spaces.items() if sp["src_space"] in shared
                     or re.search(r"house|home|hut|shack", f"{sid} {sp.get('name') or ''}", re.I)), key=str)
    halls = sorted((sid for sid in spaces if sid not in houses), key=lambda s: (-len(slots.get(s, [])), s))
    # the guard camp's beds: beds standing outdoors (tents and bedrolls) are the guards', the way Bethesda's guards
    # sleep in a barracks or their camp, never in an inn's rooms or a family's home
    camp = sorted(r["id"] for r in our if r.get("kind") == "furniture" and interiors.is_bed(bases.get(r["base"]) or {}))
    for rid in camp:
        # one guard to a bed, even a double: a bed has one owner, and a guard owns his own
        slots.setdefault("exterior", []).append({"space": "exterior", "ref": rid, "slot": 0})
    barracks = sorted(sid for sid in halls if re.search(r"barrack|guard", f"{sid} {spaces[sid].get('name') or ''}", re.I))
    free = {sid: list(v) for sid, v in slots.items()}

    def take(sid):
        return free[sid].pop(0) if free.get(sid) else None

    # source actors and the bases they offer
    actors = []
    for sp_id, sp in sorted(src.spaces.items()):
        for r in sp.refs:
            if r.get("kind") == "actor" and r.get("base") in src.npcs:
                actors.append((sp_id, r))
    used_bases: dict[str, int] = {}
    # the bases our people are built on: the source's own actors, the sources `draft.people_from` names, or, where
    # the source has no person to build on, Black Marsh's own (people.PEOPLE_FALLBACK)
    pool, pool_npcs, people_from = people.base_pool(src, dec, lambda sid_: io.load(f"src.{sid_}", src.path.parent))
    if people_from and not dec.get("people_from"):
        print(f"draft {place_id}: the source has no person to build on; people's bases from {', '.join(people_from)}")
    pick_base = people.base_picker(pool, pool_npcs, used_bases)

    centre = fit.xf.to
    town = {"space": "exterior", "pos": [round(centre[0], 1), round(centre[1], 1)], "radius": 1024}
    door_fronts = sorted(nodes_our.items(), key=lambda kv: kv[0])
    building_doors = [(k, v) for k, v in door_fronts if k != "landing" and not k.startswith("camp.")]
    used_fronts: set[str] = set()
    stations_need = sorted({g["give_kind_id"] for g in gives if g["give_kind_id"] in people.STATIONS})
    found: dict[str, list[str]] = {}
    for st in stations_need:
        pat = re.compile(io.STATION_EDID[st], re.I)
        found[st] = sorted(r["id"] for r in our if pat.search(str((bases.get(r["base"]) or {}).get("edid", ""))))
    stations = {"needed": stations_need, "found": found,
                "missing": [s for s in stations_need if not found[s]]}

    folk: list[dict] = []
    taken_names: set[str] = set()
    crime = f"{place_id}.crime"
    factions = [{"id": crime, "kind": "crime", "name": rec.get("name"), "jail": None, "owing": None},
                {"id": f"{place_id}.guard", "kind": "guard", "crime": crime},
                {"id": f"{place_id}.town", "kind": "town", "crime": crime}]
    # the inn: the hall with the most beds that no source trader keeps as a shop
    shops = {sp_id for sp_id, r in actors if people.usable(src.npcs[r["base"]], src.npcs) and any(
        people.role_score(src.npcs[r["base"]], ro) >= 2 for ro in ("merchant", "smith", "apothecary", "spell-trader"))}
    inn_space = next((h for h in halls if spaces[h]["src_space"] not in shops and h not in barracks),
                     halls[0] if halls else None)
    # an inn that rents a room keeps one bed nobody owns: the rented bed (vanilla: the innkeeper's script points at it)
    rent_bed = None
    if inn_space and free.get(inn_space) and any(g["give_kind_id"] == "inn-room" for g in gives):
        rent_bed = free[inn_space].pop(0)["ref"]
        free[inn_space] = [b_ for b_ in free[inn_space] if b_["ref"] != rent_bed]
    copies_of: dict[str, list[str]] = {}
    for sid_, sp_ in sorted(spaces.items()):
        copies_of.setdefault(sp_["src_space"], []).append(sid_)
    our_by_id = {r["id"]: r for r in our}
    indoor_free = list(halls)

    def work_for(role: str, n: int) -> dict:
        o = roles_override.get(role)
        if o:
            return {"space": o.get("space", "exterior"), **({"pos": o["pos"]} if o.get("pos") else {}), "radius": 512}
        if role == "boatman" and "landing" in nodes_our:
            p = nodes_our["landing"]
            return {"space": "exterior", "pos": [round(p[0], 1), round(p[1], 1)], "radius": 384}
        if role == "carter":
            p = people.road_end(paths_our, centre, lambda q: not G.wet(q[0], q[1], 16))
            if p:
                return {"space": "exterior", "pos": p, "radius": 384}
        # where the source's own person of this trade worked (Bethesda places a trader in their shop)
        for sp_id, r in actors:
            n_ = src.npcs[r["base"]]
            if people.usable(n_, src.npcs) and people.role_score(n_, role) >= 2 and sp_id != "exterior" and copies_of.get(sp_id):
                sid = copies_of[sp_id][0]
                if role in people.OUTDOOR_WORK:
                    # a smith works the yard outside the shop's door
                    door = spaces[sid]["door_from"]
                    src_door = next((k for k in nodes_our if our_by_id.get(door, {}).get("src") == k), None)
                    if src_door:
                        p = nodes_our[src_door]
                        return {"space": "exterior", "pos": [round(p[0], 1), round(p[1], 1)], "radius": 384}
                if sid in indoor_free:
                    indoor_free.remove(sid)
                return {"space": sid, "radius": 1024}
        if role in people.INDOOR and indoor_free:
            others = [i for i in indoor_free if i != inn_space] or indoor_free
            sid = inn_space if role == "innkeeper" and inn_space in indoor_free else others[0]
            indoor_free.remove(sid)
            return {"space": sid, "radius": 1024}
        if role == "smith" and stations["found"].get("forge"):
            r = next(x for x in our if x["id"] == stations["found"]["forge"][0])
            return {"space": "exterior", "ref": r["id"], "radius": 512}
        for k, p in building_doors:
            if k not in used_fronts and not G.wet(p[0], p[1], 16):
                used_fronts.add(k)
                return {"space": "exterior", "pos": [round(p[0], 1), round(p[1], 1)], "radius": 384}
        return town

    def bed_for(prefer: list[str]) -> dict | None:
        for sid in prefer:
            s = take(sid)
            if s:
                return s
        return None

    def own_bed(prefer: list[str]) -> dict | None:
        """A bed of one's own (a guard's, a lodger's): one no one else sleeps in, even a double, whose every slot it
        takes; a bed has one owner."""
        for sid in prefer:
            whole = [s for s in free.get(sid, []) if sum(1 for o in slots.get(sid, []) if o["ref"] == s["ref"])
                     == sum(1 for o in free[sid] if o["ref"] == s["ref"])]
            if whole:
                ref = whole[0]["ref"]
                free[sid] = [s for s in free[sid] if s["ref"] != ref]
                return whole[0]
        return None

    def station_used(ref_id: str, w: dict) -> bool:
        row = next((r for r in our if r["id"] == ref_id), None)
        if row is None or w.get("space", "exterior") != "exterior":
            return False
        c = w.get("pos") or next((r["pos"] for r in our if r["id"] == w.get("ref")), None)
        return c is not None and geom.dist(row["pos"], c) <= w.get("radius", 384) + 256

    members: dict[str, int] = {}

    def household(home: str | None) -> dict:
        """One family to a house (town-life.md): its first sleeper heads it (the working person when one lives
        there), the second is the partner, the rest their kin; inns, halls and the camp hold no household."""
        if home not in houses:
            return {}
        k = members.get(home, 0)
        members[home] = k + 1
        return {"household": {"id": f"{place_id}.household.{home}", "relation": ("head", "partner")[k] if k < 2 else "kin"}}

    services = people.service_people(gives, people.routes_of(place_id))
    free_houses = list(houses)
    for n, sp in enumerate(services):
        role = sp["role"]
        work = work_for(role, n)
        home = None
        if role == "innkeeper" and work.get("space") in slots:
            home = work["space"]
        elif free_houses:
            home = free_houses.pop(0)
        if role in people.NO_BED:
            bed, home = None, work.get("space") if work.get("space") != "exterior" else home
        else:
            bed = bed_for([home] if home else []) or bed_for(houses + [h for h in halls if h not in barracks])
            if bed is None and not houses and not halls:
                bed = bed_for(["exterior"])     # a camp with no roof: its people sleep in its open beds, as its guards do
            home = bed["space"] if bed else home
        pid = io.mint(place_id, "person", role, str(n))
        bed_at = {"space": bed["space"], "ref": bed["ref"], "radius": 128} if bed else town
        eat = people.guard_eat(bed) if home == "exterior" else {"space": home, "radius": 1024} if home else town
        wander = town     # where the evening is spent is the kind of place's (people.days)
        services_ids = [g["kind"] for g in sp["gives"]]
        fr = [{"faction": crime, "rank": 0}, {"faction": f"{place_id}.town", "rank": 0}]
        if any(k.startswith("trader-") or k == "inn-room" for k in services_ids):
            vid = f"{place_id}.vendor.{n + 1:02d}"
            factions.append({"id": vid, "kind": "vendor", "crime": crime, "hours": list(people.SERVICE_HOURS),
                             "sells": sorted(k for k in services_ids if k.startswith("trader-")), "chest": True,
                             "person": pid})
            fr.append({"faction": vid, "rank": 0})
        folk.append({"id": pid, "name": people.placeholder_name(pid, taken_names), "base_from": pick_base(role),
                     **household(home), "role": role, "home": home, "bed": bed_at if bed else None, "work": work,
                     "services": sp["gives"], "faction_ranks": fr,
                     "routine": people.routine(role, bed_at, work, eat, wander)})
    # the crafting stations the record promises and the source lacks, by the person who works them, the way
    # Skyrim's towns set them (town-life.md): the smith's yard, the apothecary's lab, the enchanter with the spell
    # trader, the cooking pot at the inn
    added = []
    for st in sorted(stations_need, key=lambda x: (x != "forge", x)):   # the forge first: the yard is laid round it
        role = people.STATION_OWNER.get(st)
        owner = next((p for p in folk if p["role"] == role), None) or next((p for p in folk if p["role"] != "guard"), None)
        if owner is None:
            continue
        w = owner["work"]
        used = [i for i in found[st] if station_used(i, w)]
        if used:
            continue
        same = next((o for o in stations_need if o != st and found.get(o) and io.STATION_KEYWORD.get(o)
                     and io.STATION_KEYWORD.get(o) == io.STATION_KEYWORD.get(st)
                     and any(station_used(i, w) for i in found[o])), None)
        if same:   # one piece already does this work (Skyrim's forge is its anvil too)
            found[st] = list(found[same])
            continue
        b = io.station_base(st)
        if b is None:
            continue
        bases[b["key"]] = b
        k = sum(1 for a in added if a["by"] == owner["id"])
        if w.get("space", "exterior") == "exterior":
            c = w.get("pos") or next(r["pos"] for r in our if r["id"] == w.get("ref"))
            row = yard_place(place_id, st, b, bases, our, paths_our, G, c, found, owner, added)
            if row is None:
                continue
            our.append(row)
            space = "exterior"
        else:
            space = w["space"]
            sp = spaces[space]
            src_refs = src.spaces[sp["src_space"]].refs
            beds = interiors.beds_in(src_refs, bases, sp["room"], sp["copy_of"])
            anchor_ids = {b_["ref"] for b_ in beds} or {sp.get("room")}
            pts = [r["pos"] for r in src_refs if r["id"] in anchor_ids] or [src_refs[0]["pos"]]
            into = next((r_.get("door") or {} for r_ in our + [o for v in spaces.values() for o in v["overrides"]]
                         if r_["id"] == sp["door_from"]), {}).get("to_pos")
            row = room_station(place_id, st, b, bases, src_refs, sp["overrides"], pts, into, k, owner)
            sp["overrides"].append(row)
        if space == "exterior" and (st == "forge" or not station_used(row["id"], w)):
            # the worker's stop is the station (the forge for a smith; a lab that had to stand further off)
            w.pop("pos", None)
            w["ref"] = row["id"]
        added.append({"station": st, "id": row["id"], "base": b["key"], "space": space, "by": owner["id"]})
        found[st].append(row["id"])
    stations["added"] = added
    stations["missing"] = [s_ for s_ in stations_need if not found[s_]]
    add_shrine(place_id, gives, our, bases, stations, centre, paths_our, G)

    # guards: patrol the streets in two shifts
    # each guard walks streets end to end and back, never cutting across: the day and night guard of a pair share
    # a beat (Whiterun's patrol chains run along its streets, town-life.md)
    beats = people.beats(paths_our)
    n_guards = people.guard_count(sum(1 for c in clusters if c.kind == "building"))
    for k in range(n_guards):
        shift = "day" if k % 2 == 0 else "night"
        bed = own_bed(["exterior"] + barracks + [h for h in halls if h != inn_space] + houses)
        pid = io.mint(place_id, "person", "guard", str(k))
        pts = people.patrol(beats, k)
        work = {"space": "exterior", "pos": pts[0] if pts else town["pos"], "radius": 256}
        bed_at = {"space": bed["space"], "ref": bed["ref"], "radius": 128} if bed else town
        folk.append({"id": pid, "name": people.placeholder_name(pid, taken_names), "base_from": pick_base("guard"),
                     "role": "guard", "shift": shift, "home": bed["space"] if bed else None,
                     "bed": bed_at if bed else None, "work": work, "services": [],
                     "faction_ranks": [{"faction": crime, "rank": 0}, {"faction": f"{place_id}.guard", "rank": 0}],
                     "patrol": {"points": pts, "loop": True},
                     "routine": people.routine("guard", bed_at, work, people.guard_eat(bed_at if bed else None),
                                               town, shift)})
    # residents fill the beds left in the homes
    n = 0
    for sid in houses:
        while free.get(sid):
            bed = take(sid)
            pid = io.mint(place_id, "person", "resident", str(n))
            bed_at = {"space": sid, "ref": bed["ref"], "radius": 128}
            folk.append({"id": pid, "name": people.placeholder_name(pid, taken_names), **household(sid),
                         "base_from": pick_base("resident"), "role": "resident", "home": sid, "bed": bed_at,
                         "work": town, "services": [], "faction_ranks": [{"faction": crime, "rank": 0},
                                                                          {"faction": f"{place_id}.town", "rank": 0}],
                         "routine": people.routine("resident", bed_at, town, {"space": sid, "radius": 1024}, town)})
            n += 1
    # then the open beds, until the place holds the record's population (and the guards draft.guards keeps)
    keep_free = set(dec.get("free_beds") or []) | {rent_bed}
    _, filled, _ = people.fill_to_record(place_id, folk, our, bases, rec.get("population"), dec.get("guards"),
                                         keep_free, centre=town["pos"])
    for p in folk:
        if p["id"] in filled:
            p["base_from"] = pick_base("resident")
    people.rebase(folk, src.npcs, pool, pool_npcs, who)   # each person on a base of their identity's sex and race
    # the source's own actors: stand-ins for ours, or left to the town rule
    base_users: dict[str, list[str]] = {}
    for p in folk:
        if p["base_from"]:
            base_users.setdefault(p["base_from"], []).append(p["id"])
    for sp_id, r in actors:
        if r["base"] in base_users:
            ledger.append({"src": r["id"], "space": sp_id, "status": "replaced", "as": base_users[r["base"]]})
        else:
            ledger.append({"src": r["id"], "space": sp_id, "status": "dropped",
                           "why": "people come from the place record's promises, the guards and the beds"})
    stations["rent_bed"] = {"space": inn_space, "ref": rent_bed} if rent_bed else None
    return folk, factions, stations
