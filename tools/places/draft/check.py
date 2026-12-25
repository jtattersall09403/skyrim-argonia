"""`draft check <place_id>`: the draft's self-checks, on the place files, the source bundle and the ground bundle.

Fails on: a promise list fault (`tools/places/promises.py`: a gathered sentence of the record, its people or its
quests that no row says, a row with no built evidence, a quest's state not built as a state); a source ref not accounted for (placed, adapted, replaced, or dropped with a reason); a ref not seated as
its rule says (floating or buried); a building on ground steeper than the source's own with no patch; a door no
path reaches; a promised service with nobody giving it; fewer beds than people; anything in water that the source
had on land, or the reverse; a Nordic base added from outside the source place or a levelled base placed; a light off its fixture, an added forge
unlit; a person whose bed or routine points at nothing; a piece set to stay put whose loose moving body has nothing
under it, which the game drops at cell load (`falls`); an obviously wrong piece (`obvious`: a model that does not
resolve or a bare collision box standing on its own, a piece floating with nothing under it, a bridge without support
at both ends);
and every check of the build (`tools/places/check.py`, its streets on the main walked network among them) on the
draft built. The checks that need no build run first, in seconds; the build runs only when they are clean
(`--no-build` stops after them).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

from tools.places.draft import geom, interiors, io, people
from tools.places.draft import paths as paths_mod
from tools.places.draft.geom import LEVELLED
from tools.places.draft.fit import relief_allowed
from tools.places.draft.paths import connected, dist_to_paths
from tools.places.look import geom as lookgeom
from tools.places import ground_check, occlusion, worldparts
from tools.places.seat import Ground, foot_points, foot_relief, seat_all

from tools.places.check import WADE   # the one depth rule: deeper water than a wade needs a walkway

SEAT_TOL = 8.0   # units: one step of the game's ground heights (VHGT), as the build's seat check: a seat nearer than that is the ground's own rounding, never seen
RELIEF_SLACK_ALL = 48.0
SOLID = {"building", "static", "furniture", "container", "door", "activator"}
summary: dict = {}       # the last check's measures (patches, streets, aligned pieces), printed by main
DOOR_REACH = 160.0



def door_end(d: dict, ends: dict):
    """Where a path ends at a door: paths name a carried door by its source id and an added one by its own, and a door
    added by hand keeps its own name there when its row is later given the source ref it was carried from."""
    return ends.get(d.get("src")) if d.get("src") in ends else ends.get(d["id"])

def trainer_faults(folk: list[dict]) -> list[str]:
    """Each trainer give read as the build reads it (tools.places.people.trainer_of): a skill or a level it
    cannot read stops the place's plan in the deploy, so the draft check names it first."""
    from tools.places.people import TRAINER_LEVEL, TRAINER_SKILL, trainer_of
    return [f"{p['id']} ({p.get('name')}) trains at give {g.get('seq')}: the build reads no skill in it (known: "
            f"{sorted(TRAINER_SKILL)}): give the record's words a skill, then python -m tools.places.services_match --fix"
            for p in folk for g in p.get("services") or []
            if (g.get("give_kind_id") or g.get("kind")) == "trainer"
            and (g.get("skill") or trainer_of(g.get("detail") or "")[1]) not in TRAINER_SKILL] + [
            f"{p['id']} ({p.get('name')}) trains at give {g.get('seq')} to no level that a trainer of the game has (known: "
            f"{sorted(TRAINER_LEVEL)}): give the record's words one, then python -m tools.places.services_match --fix"
            for p in folk for g in p.get("services") or []
            if (g.get("give_kind_id") or g.get("kind")) == "trainer"
            and (g.get("level") or trainer_of(g.get("detail") or "")[0]) not in TRAINER_LEVEL]

def patch_bound(row: dict, place: dict, pmax: float) -> float:
    """How far one land row may move the ground: the place's carried ground (`by` "ground", draft/ground.py) up to its
    own cap (`draft.ground_cap`, else the stage's CAP), every other row (the fit's patches, the sap bowl) `pmax`."""
    if row.get("by") == "ground":
        from tools.places.draft.ground import CAP
        return float((place.get("draft") or {}).get("ground_cap") or CAP)
    return pmax


def fast_overlap_fails(fails: list[str]) -> list[str]:
    """The fast phase's overlap failures: it measures from the place files alone, so it sees fewer overlaps than the
    built check does; an accepted row it finds nothing for may still be needed by the build, and only the built check
    (which sees every finding) calls a row stale."""
    return [f for f in fails if not f.startswith("stale accepted entry ")]


def check(place_id: str, bundles: Path = io.BUNDLES, places: Path = io.PLACES, gives: list | None = None) -> list[str]:
    """The fast phase's faults in two parts: the place's rows (pieces, ground, rooms, paths, beds, lights, plan),
    kept by `rowcache` against every file they read, so they rerun only when one of those changed; and the people
    rows (people, promises, stations, life, voices, worn gear), which run each time and cost seconds."""
    if not cacheable(places, bundles):
        return _check(place_id, bundles, places, gives, "all")
    from tools.places.draft import rowcache
    geo = rowcache.cached(f"draft-place/{place_id}", lambda: _place_rows(place_id, bundles, places))
    summary.clear()
    summary.update(geo["summary"])
    return geo["bad"] + _check(place_id, bundles, places, gives, "people", geo)


def cacheable(places: Path, bundles: Path) -> bool:
    """The place rows are kept (shared by every worktree, under the place's name) only for the repository's own
    places and bundles: a check pointed elsewhere (PLACES_DIR at a test's or an audit's copy) reads files the cache
    does not keep, and its result would stand for the real place."""
    return Path(places) == io.ROOT / "newworld" / "places" and Path(bundles) == io.ROOT / "out" / "places" / "bundles"


def _place_rows(place_id: str, bundles: Path, places: Path) -> dict:
    """The place's rows alone, the people files read only where a row asks for them (`edits.PEOPLE_LAZY`)."""
    from tools.places import edits
    edits.PEOPLE_LAZY = True
    try:
        return _check(place_id, bundles, places, None, "place")
    finally:
        edits.PEOPLE_LAZY = False


UNNAMED_USE = ("DOOR", "CONT")


def swapped_in(src_refs: list[dict], rows: list[dict]) -> list[dict]:
    """A copied room's source refs with each row's own base and place over its source's, and those the rows take out
    gone: a source cot swapped for a bed sleeps a person, a source bed swapped for a bench no longer does."""
    over = {r["src"]: r for r in rows if r.get("src")}
    out = []
    for r in src_refs:
        o = over.get(r["id"])
        if o and o.get("removed"):
            continue
        out.append({**r, **{k: o[k] for k in ("base", "pos") if o and o.get(k)}})
    return out


def unnamed_use(refs: list[dict], bases: dict) -> list[str]:
    """A door or container we add (no source ref) is one the player uses: its base must have a name, or the game shows
    no prompt on it (MetalCageDoor01NoName, a ruin prop on MetalCageDoor01's mesh, cannot be opened)."""
    out = []
    for r in refs:
        b = bases.get(r.get("base")) or {}
        if (r.get("src") or r.get("removed") or b.get("type") not in UNNAMED_USE or b.get("name") or not b.get("model")
                or "marker" in str(b.get("model")).lower()):   # a marker door (PrisonMarker) is never seen
            continue
        out.append(f"{r['id']} ({b.get('edid')}): an added {b['type'].lower()} whose base has no name shows no prompt; "
                   "use the named record of the same model")
    return out


def _spaces_as_built(pdir: Path, src, bundles: Path, exterior: list[dict]) -> dict[str, list[dict]]:
    """Each space's refs as the build writes them: the exterior's rows, and each room's carried refs with the room's
    own rows laid over them (a row with a carried ref's id overrides it; the rest are added)."""
    out = {"exterior": [r for r in exterior if not r.get("removed")]}
    for sdir in sorted((pdir / "spaces").iterdir()) if (pdir / "spaces").exists() else []:
        sj = sdir / "space.json"
        if sdir.name == "exterior" or not sj.exists():
            continue
        info = json.loads(sj.read_text())
        copied = io.copied_space(info["copy_of"], src, bundles)
        kept = interiors.kept(info["copy_of"], info.get("room"), info.get("cut"))     # the room's cut, as the build
        over = {r.get("src") or r["id"]: r for r in io.read_jsonl(sdir / "refs.jsonl")} \
            if (sdir / "refs.jsonl").exists() else {}
        room = [{**r, **over.pop(r["id"], {})} for r in (copied.refs if copied else [])
                if kept is None or r["id"] in kept] + list(over.values())
        out[sdir.name] = [r for r in room if not r.get("removed")]
    return out


def _check(place_id: str, bundles: Path, places: Path, gives: list | None, mode: str, geo: dict | None = None):
    """mode "all" every row; "place" the place's rows, returned with what the people rows read of them; "people"
    the people rows, given that."""
    P, Q = mode in ("all", "place"), mode in ("all", "people")
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    src = io.load(f"src.{place['source_id']}", bundles)
    grd = io.load(f"ground.{place_id}", bundles)
    bases = io.place_bases(src, grd, place)
    if gives is None and Q:
        from tools.places.draft.run import place_record
        gives = place_record(place_id)[1]
    land = io.read_jsonl(pdir / "land.jsonl")
    if P:
        from tools.places.draft.doors import with_land
        G = with_land(Ground.load(grd.path), pdir)
    S = src.ground
    # a removed row (the editor's {id, src, removed}: the source piece kept out) stands for nothing a check reads
    refs = [r for r in io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl") if not r.get("removed")]
    # a piece placed by hand from another plugin is known by its catalogue base (a bedroll is a bed), as the stages know it
    bases.update(io.catalogue_bases({r["base"] for r in refs if r.get("base")} - set(bases)))
    ledger = io.read_jsonl(pdir / "ledger.jsonl")
    paths = io.read_jsonl(pdir / "paths.jsonl")
    folk = io.read_jsonl(pdir / "people.jsonl") if Q else []
    bad: list[str] = []
    summary.clear()
    if Q:
        from tools.places import promises as promise_list     # the promise list, met at plan time, not at hand-over
        bad += promise_list.faults(place_id, pdir)
    if Q and not P:
        return bad + _people_rows(place_id, places, bundles, pdir, place, src, bases, refs, folk, gives, geo)

    if not P:
        raise AssertionError(mode)
    # 1. every source ref accounted for
    seen = {(r["space"], r["src"]) for r in ledger}
    for sid, sp in src.spaces.items():
        whole = (sid, "*") in seen
        for r in sp.refs:
            if (sid, r["id"]) not in seen and not (whole and r.get("kind") != "actor"):
                bad.append(f"unaccounted source ref {sid}/{r['id']}")
    # the record is the brief: a plan against it, and nothing of the source's it does not bring
    bad += plan_checks(place, refs)
    bad += unplaceable(refs)
    bad += unknown_paint(pdir)
    bad += unnamed_use(refs, {**io.catalogue_bases({r["base"] for r in refs if r.get("base")} - set(bases)), **bases})
    from tools.places import leftovers                      # no source actor, dead, blood or note left in a room
    bad += leftovers.faults(place_id, places, bundles)
    bad += unresolved(pdir, bases)
    from tools.places import design_table            # the place's design table names buildings and doors that stand
    bad += [f"design table: {b}" for b in design_table.faults(place_id, pdir)]
    from tools.places import serves                  # every building gives the player something; homes and shut doors few
    bad += serves.faults(place_id, places)
    from tools.places.draft import promised
    unwanted = promised.drops(src.exterior.refs, bases, promised.record(place_id), (place.get("draft") or {}).get("add"))
    for r in refs:
        if r.get("src") in unwanted:
            bad.append(f"{r['id']} ({(bases.get(r['base']) or {}).get('edid')}) stands: {unwanted[r['src']]}")
    # every room a player can enter says what it is: a name on its door, no builder's leftover, no two alike
    from tools.places import edits
    files = edits.load_place(pdir)
    srcn = {sid: (c.meta.get("name") if c else None) for sid, sp in files["spaces"].items()
            if sid != "exterior" for c in [io.copied_space((sp.get("space") or {}).get("copy_of") or "", src, bundles)]}
    from tools.places.draft import hang
    if any(r.get("base") in hang.LANTERNS for r in refs):   # each hanging lantern on a limb of the tree it hangs from
        bad += hang.faults(refs, bases, *hang.measurers(bases))
    from tools.places.draft import sap
    bad += sap.faults(refs, bases, (place.get("sap") or {}).get("none"))                       # every living Hist stands in its sap pool
    from tools.places.draft import torchbugs              # torchbugs at every living Hist and sap pool, past findings owed
    bad += torchbugs.faults(refs, bases, pdir)
    from tools.places.draft import obvious                 # no stand-in box, nothing floating, no bridge on one leg
    wrefs = grd.exterior.refs if grd.exterior else []
    from tools.places.look import piecekeep               # each piece's grounding kept by exactly what it read
    with piecekeep.kept():
        bad += obvious.faults(refs, {**io.catalogue_bases({r["base"] for r in refs + wrefs} - set(bases)), **bases}, G, wrefs,
                              (place.get("draft") or {}).get("accepted_faults") or [])
    from tools.places.draft import falls                   # nothing set to stay put drops at cell load
    for spf in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        sp_refs, sup = io.read_jsonl(spf), falls.carried(pdir, spf.parent.name)
        bad += falls.faults(sp_refs, falls.bases_of(sp_refs + sup), ground=G if spf.parent.name == "exterior" else None,
                            support=sup)
    from tools.places import check as build_check          # one overlap rule and one accepted list with the build's check
    from tools.places import states as quest_states
    from tools.places.draft import overlap as ovl
    found = build_check.overlap_lines([ovl.thing(r, bases) for r in refs if not r.get("removed")], quest_states.load(pdir))
    fails, _acc = build_check.apply_accepted({"overlap": found}, [a for a in build_check.accepted_checks({"place_dir": pdir})
                                                                  if a.get("check") == "overlap"   # the rows it reads
                                                                  and set(map(str, a.get("ids") or [])) <= {r["id"] for r in refs}])
    bad += [f"overlap: {f}" for f in fast_overlap_fails(fails.get("overlap", []))]
    from tools.places.draft import companions              # a thing its source makes of two models stays one thing
    srcs = [src.exterior.refs if src.exterior else []]
    for sid in sorted({str((sp.get("space") or {}).get("copy_of") or "").split("/")[0] for sp in files["spaces"].values()} - {""}):
        if (bundles / f"src.{sid}").exists():
            other = io.load(f"src.{sid}", bundles)
            srcs.append(other.exterior.refs if other.exterior else [])
    bad += companions.faults(refs, srcs)
    if places == io.PLACES:                                # the plan answers the record and the source's structures
        from tools.places.draft import plan
        bad += [f"draft.plan: {c}: {d}" for c, d in plan.for_place(place_id)[1] if c != plan.MISSING]
        from tools.places.draft import differs             # a later place on a shared source says how it differs
        bad += differs.faults(place_id, places)
        from tools.places import units                     # a house stays on its platform; a tree is not moved with it
        bad += units.check_faults(place_id)
    for r in ledger:
        if r["status"] not in ("placed", "adapted", "replaced", "dropped"):
            bad.append(f"ledger {r['src']}: unknown status {r['status']}")
        if r["status"] == "dropped" and not r.get("why"):
            bad.append(f"ledger {r['src']}: dropped without a reason")


    # 2. seated as the rule says
    want = [dict(r, pos=list(r["pos"])) for r in refs]
    seat_all(want, G)
    for r, w in zip(refs, want):
        if abs(r["pos"][2] - w["pos"][2]) > SEAT_TOL:
            bad.append(f"{r['id']} ({r['base']}) not seated: z {r['pos'][2]:.1f}, its rule gives {w['pos'][2]:.1f}")

    # 3. buildings on ground no steeper than the source's (or patched)
    src_by = {r["id"]: r for r in src.exterior.refs}
    patched = {tuple(p["cell"]) for p in land}
    for r in refs:
        if r.get("kind") != "building" or not r["seat"].get("foot"):
            continue
        f = r["seat"]["foot"]
        s = src_by.get(r.get("src"))
        src_rel = foot_relief(S, s["pos"][0], s["pos"][1], s["rot"][2], f) if s else 0.0
        rel = foot_relief(G, r["pos"][0], r["pos"][1], r["rot"][2], f)
        allow = relief_allowed(src_rel, r["seat"], place["fit"].get("relief_norm", 64.0))
        if allow is not None and rel > allow + 1:
            cell = (math.floor(r["pos"][0] / 4096), math.floor(r["pos"][1] / 4096))
            bad.append(f"{r['id']} on ground rising {rel:.0f} (source {src_rel:.0f})"
                       f"{' despite a patch' if cell in patched else ' with no patch'}")

    # 4. water where the source had water, land where it had land
    for r in refs:
        s = src_by.get(r.get("src"))
        if not s or r["seat"].get("mode") in ("on", "free", "above"):
            continue
        sw, ow = S.wet(s["pos"][0], s["pos"][1], 16), G.wet(r["pos"][0], r["pos"][1], 16)
        if r.get("kind") in ("building", "static", "furniture", "container", "door") and sw != ow:
            bad.append(f"{r['id']} ({r['kind']}) {'in water' if ow else 'on land'}; the source had it "
                       f"{'in water' if sw else 'on land'}")

    # 5. every door reached by a path, one network
    # a prison marker's teleport is an arrest's (the jail's release point), not a door one walks to
    doors = [r for r in refs if r.get("door") and r["door"].get("to_space") not in (None, "exterior") and r.get("kind") != "marker"]
    ends = {}
    for p in paths:
        ends.setdefault(p.get("from"), p["points"][0])
        ends.setdefault(p.get("to"), p["points"][-1])
    reached = set()
    for d in doors:
        p = door_end(d, ends)
        if place.get("kit") and not paths:
            continue        # a kit's streets are its own paving, never paths of ours: `places reach` proves each door on the walking mesh
        if G.swum_to(d["pos"]):
            reached.add(d["id"])       # a drowned door is swum to
        elif p is None or dist_to_paths(p, paths) > DOOR_REACH:
            bad.append(f"door {d['id']} reached by no path")
        else:
            reached.add(d["id"])
    if not connected(paths):
        bad.append("the paths are not one network")
    for d in doors:
        sid = d["door"]["to_space"]
        if not (pdir / "spaces" / sid / "space.json").exists():
            bad.append(f"door {d['id']} leads to {sid}, which is not drafted")

    # 8. land patches: small, bounded, never across the waterline (kit_land.crossings, the rule the kit's ground tools write by)
    G0 = Ground.load(grd.path)
    points = 0
    from tools.places import kit_land
    for p in land:
        bound = land_bound(p, place)
        for row, col, dz in p["verts"]:
            points += 1
            if abs(dz) > bound + 0.5:
                bad.append(f"land patch at cell {p['cell']} ({row},{col}) changes the ground by {dz:.0f} (bound {bound:.0f})")
    # at a kit place each vertex with all its rows, which are written over one another; elsewhere each row on its own
    crossed = []
    for rows in [land] if place.get("kit") else [[p] for p in land]:
        crossed += kit_land.crossings(rows, G0.vertex, lambda x, y: G0.water(x * 128.0, y * 128.0), bool(place.get("kit")))
    said, owes = kit_land.owed(place_id, pdir, crossed)
    bad += said
    if owes:
        print(f"  land (8): {owes} vertices taken across the waterline are owed ({kit_land.OWED})")
    from tools.places.draft import landshare                # one value per vertex across places; the kit edge's feather
    others = landshare.neighbours(place_id, places, land)
    mine, intake = landshare.clashes(place_id, land, others)
    bad += mine + landshare.feather_faults(land, others)
    summary["land_kit_clashes"] = intake      # two places' kit rows disagree: the intake's finding, each place's agent cures it
    summary["patch_cells"], summary["patch_points"] = len(land), points
    summary["patch_largest"] = max((abs(v[2]) for p in land for v in p["verts"]), default=0.0)

    # 9. streets: never through a building, never over open water without a walkway
    walk = [r for r in refs if paths_mod.walked(bases.get(r["base"]))
            or "street" in str(r.get("why", ""))]
    solid_b = [r for r in refs if r.get("kind") == "building" and r not in walk and r["seat"].get("foot")
               and not geom.underfoot(r, bases, G)]
    total = 0.0
    for p in paths:
        pts = p["points"]
        # a link walks the building an end of it stands in (a ship's hatch is on its ship), and no other
        own = {r["id"] for r in solid_b for e in (pts[0], pts[-1]) if geom.contains_xy(r, bases, e[0], e[1], 64)}
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) // 128))
            total += math.dist(a[:2], b[:2])
            for k in range(1, n):
                q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                if min(math.dist(q, pts[0][:2]), math.dist(q, pts[-1][:2])) < DOOR_REACH:
                    continue      # the step up to a door
                if any(geom.contains_xy(r, bases, q[0], q[1], -48) for r in solid_b if r["id"] not in own):
                    bad.append(f"street {p['id']} runs through a building at {q[0]:.0f},{q[1]:.0f}")
                    break
                if G.wet(q[0], q[1], WADE) and not any(geom.contains_xy(r, bases, q[0], q[1], 96) for r in walk):
                    bad.append(f"street {p['id']} crosses open water at {q[0]:.0f},{q[1]:.0f} with no walkway")
                    break
    summary["streets"], summary["street_length_m"] = len(paths), round(total / 70.0)

    # 11. a replaced door or directional piece lies in the original's plane
    for r in refs:
        al = r.get("align")
        if not al:
            continue
        old, new = geom.plane(bases.get(al["of"]) or {}), geom.plane(bases.get(r["base"]) or {})
        if not old or not new:
            bad.append(f"{r['id']}: no geometry to prove its plane against {al['of']}")
            continue
        rz = r["rot"][2]
        rz0 = rz - math.radians(al["turn_deg"])
        o = geom.turn(old["centre"], rz0)
        n_ = geom.turn(new["centre"], rz)
        ow = (r["pos"][0] - al["shift"][0] + o[0], r["pos"][1] - al["shift"][1] + o[1])
        nw = (r["pos"][0] + n_[0], r["pos"][1] + n_[1])
        ao = geom.turn((1.0, 0.0) if old["axis"] == 0 else (0.0, 1.0), rz0)
        an = geom.turn((1.0, 0.0) if new["axis"] == 0 else (0.0, 1.0), rz)
        if abs(ao[0] * an[0] + ao[1] * an[1]) < 0.97:
            bad.append(f"{r['id']} ({r['kind']}) faces across the original's plane")
        if math.dist(ow, nw) > 16:
            bad.append(f"{r['id']} ({r['kind']}) plane {math.dist(ow, nw):.0f} units from the original's")
        summary.setdefault("aligned", 0)
        summary["aligned"] += 1

    # 12. nothing floating or buried: the gap between a thing's underside along its true outline and the ground,
    # against how it sat in the source
    norm = place.get("fit", {}).get("relief_norm", 64.0)
    for r in refs:
        f = (r.get("seat") or {}).get("foot")
        s_ = src_by.get(r.get("src"))
        if not f or not s_ or r["seat"].get("mode") not in ("ground", "clear") or r.get("base") != s_.get("base") \
                or r.get("kind") not in SOLID:
            continue
        b = geom.bounds(r, bases)
        if not b:
            continue

        def gaps(g_, x, y, z, rot):
            hs = [g_.height(px, py) for px, py in foot_points(x, y, rot[2], f, 5)]
            return [z + geom.z_span(b, rot)[0] - h for h in hs if h is not None]
        go = gaps(G, r["pos"][0], r["pos"][1], r["pos"][2], r["rot"])
        gs = gaps(S, s_["pos"][0], s_["pos"][1], s_["pos"][2], s_["rot"])
        if not go or not gs:
            continue
        if r["seat"]["mode"] == "ground" and max(go) > max(max(gs), 0.0) + 16:
            bad.append(f"{r['id']} ({r['kind']}) floats {max(go):.0f} above our ground (source {max(gs):.0f})")
        src_rel = foot_relief(S, s_["pos"][0], s_["pos"][1], s_["rot"][2], f)
        allow = relief_allowed(src_rel, r["seat"], norm) or max(norm, RELIEF_SLACK_ALL)
        lo_z, hi_z = (r["pos"][2] + v for v in geom.z_span(b, r["rot"]))
        part = lookgeom.is_part({"kind": r["kind"], "edid": (bases.get(r.get("base")) or {}).get("edid")})
        if lookgeom.is_buried(lo_z, hi_z, lo_z - max(go), False, part):
            bad.append(f"{r['id']} ({r['kind']}) buried: most of it is under our ground (lowest ground {-max(go):.0f} over its foot)")

    # 12b. a thing we added on the ground has ground under its whole footprint: no slope beyond the source's
    # builders' (it would float over the low side or sink into the high), no water under any of it
    from tools.places.draft import adds as adds_mod
    for r in refs:
        if r.get("src") or r.get("kind") not in adds_mod.STAND or (r.get("seat") or {}).get("mode") != "ground":
            continue
        if not adds_mod.ground_ok(r, G, norm):
            f = r["seat"].get("foot")
            rel = foot_relief(G, r["pos"][0], r["pos"][1], r["rot"][2], f) if f else 0.0
            bad.append(f"{r['id']} ({r['kind']}) has no ground under its whole footprint: the ground under it rises "
                       f"{rel:.0f} (at most {norm:.0f}) or water lies under part of it")

    # 13. every door opens the way out: its arrival on our ground, clear of collision, its plane across the way out
    for d in doors:
        a = (d["door"] or {}).get("arrival")
        if not a:
            bad.append(f"door {d['id']} has no arrival point outside it")
            continue
        if not G.has(a[0], a[1]):
            bad.append(f"door {d['id']} arrival is off our ground")
        elif (G.wet(a[0], a[1], 16) and not G.wet(d["pos"][0], d["pos"][1], 16)
              and not (len(a) > 2 and G.water(a[0], a[1]) is not None and a[2] > G.water(a[0], a[1]))):
            bad.append(f"door {d['id']} arrival is in the water")
        pl = geom.plane(bases.get(d["base"]) or {})
        if pl and not G.swum_to(d["pos"]) and not geom.load_box(bases.get(d["base"]) or {}) and \
                math.dist(a[:2], d["pos"][:2]) > 16:
            n_ = geom.turn((1.0, 0.0) if pl["axis"] == 0 else (0.0, 1.0), d["rot"][2])
            out = ((a[0] - d["pos"][0]) / math.dist(a[:2], d["pos"][:2]), (a[1] - d["pos"][1]) / math.dist(a[:2], d["pos"][:2]))
            if abs(n_[0] * out[0] + n_[1] * out[1]) < 0.5:
                bad.append(f"door {d['id']} opens along its wall, not toward its way out")
        f = geom.front(bases.get(d["base"]) or {}) if d.get("align") else None
        if f is not None and math.dist(a[:2], d["pos"][:2]) > 16:
            n_, lc = geom.turn(f, d["rot"][2]), geom.turn(pl["centre"], d["rot"][2])
            if n_[0] * (a[0] - d["pos"][0] - lc[0]) + n_[1] * (a[1] - d["pos"][1] - lc[1]) < 0:
                bad.append(f"door {d['id']} faces in: its front is away from its arrival")
    # 13b. one stepping through a door faces away from it: out of a house down its lane, into a room with the door
    # behind (tools/places/draft/arrivals.py)
    from tools.places.draft import arrivals
    from tools.places.draft import doors as doors_owe
    arr_found = arrivals.faults(arrivals.rows_of(pdir))
    arr_bad, arr_owed = doors_owe.owed_split(arr_found, pdir)
    bad += arr_bad
    if arr_owed:
        print(f"  arrivals (13b): {len(arr_owed)} finding(s) owed to open fault rows ({doors_owe.OWED})")

    # 7. nothing Nordic among what we add from elsewhere (the source place's own pieces are accepted as they come:
    # io.place_bases), and no levelled base placed
    review = io.nordic_review()
    for r in refs:
        b = bases.get(r["base"]) or {}
        why = added_nordic(r["base"], b, review)
        if why:
            bad.append(f"{r['id']} places a Nordic base {r['base']}{why}")
        if str(b.get("type")) in LEVELLED:
            bad.append(f"{r['id']} places a levelled base {r['base']}")
    bad += nordic_in_copies(pdir, src, bases, bundles)
    bad += light_checks(pdir, place, src, bases, refs)
    # 13b. no carried base's texture swap lands on another shape in the mesh the game loads (F131: a mod of ours ships
    # the mesh with its shapes in another order); cured by `python -m tools.places.own_bases moved --write`
    from tools.places import own_bases
    try:
        moved = own_bases.moved_audit([place_id])
    except (OSError, ValueError) as e:   # no asset stack on this machine: the shared test reads it where there is one
        moved = []
        print(f"draft check: texture swaps not read ({e})")
    bad += [f"texture swap: {m} (python -m tools.places.own_bases moved --write)" for m in moved]

    # 14. no world plant left standing in what we placed or on a street (the build's clear check)
    from tools.places.draft import clear as clearmod
    world = [r for r in (grd.exterior.refs if grd.exterior else []) if r.get("layer", "world") == "world"]
    cleared = {c.get("ref") for c in io.read_jsonl(pdir / "clear.jsonl")}
    placed = [r for r in refs if r.get("kind") in geom.SOLID_KINDS]
    bad += clearmod.stray(world, cleared, placed, bases, paths)
    bad += clearmod.unfounded(io.read_jsonl(pdir / "clear.jsonl"), refs, bases, paths)
    # 14b. each way in from a road painted grassless from the world road to its threshold, no plant on it
    from tools.places.draft import roadway
    bad += roadway.place_faults(place_id, places)
    # 14c. each street's edges dressed and each door's apron dressed as Skyrim's are (tools/places/draft/edges.py)
    from tools.places.draft import edges
    dry = [r for r in refs if not (r.get("kind") == "door" and r.get("pos") and G.swum_to(r["pos"]))]   # no apron under water
    bad += edges.ratchet(edges.faults(dry, paths, world, cleared), pdir)
    # 14d. every door of every space, outside and in, by the recipe (the skill place-doors, tools/places/draft/doors.py):
    # each leaf against a person, its building and its opening, read from the meshes and the ground as built; a frame
    # its sources fill standing empty. A finding a walk's open fault row holds is owed to that row (doors_owed.jsonl).
    from tools.places.draft import doors as doors_mod
    from tools.places.look import piecekeep
    with piecekeep.kept():   # each door's reading kept by exactly what it read (look/piecekeep.py)
        door_found, door_problems = doors_mod.accepted_split(doors_mod.place_faults(place_id, places, bundles), pdir)
    doors_mod.release()      # the door check's held meshes and placements, ~1 GB at Helstrom, not read again
    # the stale owed rows judged once, over every door finding: the door check's and the arrivals' (13b)
    door_bad, door_owed = doors_mod.owed_split(door_found, pdir, stale=True, also=arr_found)
    bad += door_bad + door_problems
    if door_owed:
        print(f"  doors (14d): {len(door_owed)} finding(s) owed to open fault rows ({doors_mod.OWED})")
    # 14f. no plant, the place's or the world's, with its leaves in a doorway or its approach, read from its whole drawn
    # mesh (tools/places/draft/doorplants.py)
    from tools.places.draft import doorplants
    bad += doorplants.ratchet(doorplants.faults(doorplants.found(refs, world, cleared, bases)), pdir)
    # 14e. every piece at its source's scale; a building added by hand at the sources' (tools/places/draft/scales.py)
    from tools.places.draft import scales
    bad += scales.ratchet(scales.place_faults(place_id, places, bundles), pdir)

    # 15. every fire as the camp fire recipe lays it: a hearth under its flame, never on bare planks nor in the air,
    # its pot and spit over it (tools/places/draft/fires.py); every banner hung clear of its post (signhang.faults)
    from tools.places.draft import fires
    fired = fires.faults(refs, bases, G)
    built_spaces = _spaces_as_built(pdir, src, bundles, refs)
    for room, rrefs in built_spaces.items():   # what cooks and smiths in each room
        if room != "exterior":
            bases.update(io.catalogue_bases({r["base"] for r in rrefs if r.get("base")} - set(bases)))
            sj = pdir / "spaces" / room / "space.json"
            fired += fires.faults(rrefs, bases, None, room=room,
                                  on_ship=fires.aboard(json.loads(sj.read_text()) if sj.exists() else None))
    bad += fires.ratchet(fired, pdir)
    # 15e. no kit plant with its foot on paving or a floor (tools/places/kit_plants.py)
    from tools.places import kit_plants
    for room, rrefs in {**built_spaces, "exterior": refs}.items():
        bad += kit_plants.footing(rrefs, bases, "" if room == "exterior" else f" ({room})")
    from tools.places import kit_blocks, kit_intake, kit_lights
    bad += kit_blocks.unseen(refs)
    bad += kit_lights.dark(refs, [r for room, rr in built_spaces.items() if room != "exterior" for r in rr])   # its lamps and windows glow
    bad += kit_intake.unpictured(refs)           # every sheet its models ask for is made
    from tools.newworld import place_designs
    bad += place_designs.unregistered(place_id, places=places)   # every kit it stands on is in the register of kits
    bad += kit_blocks.stale(pdir, refs)          # its street blocks, drawn from the pieces and models as they are now
    # 15d. every stall someone's: a service-giver at it by day and goods on it (tools/places/draft/stalls.py)
    from tools.places.draft import stalls
    bad += stalls.faults(built_spaces, bases, io.read_jsonl(pdir / "people.jsonl"))
    bad += stalls.post_faults(built_spaces, bases, io.read_jsonl(pdir / "people.jsonl"))
    bad += stalls.facing_faults(built_spaces, bases, io.read_jsonl(pdir / "people.jsonl"))
    from tools.places import signhang
    bad += signhang.faults(refs, bases)
    # 15a. every sign and banner fixed to a wall, post or the ground by its real triangles, a blade sign clear of a
    # walker's head, a banner's cloth through its sway clear of the ground and of what it does not hang by
    bad += signhang.ratchet(signhang.kept_faults(place_id, refs, bases, G) if cacheable(places, bundles) else
                            signhang.sign_faults(refs, bases, G), pdir)
    # 15c. every loose thing we lay rests as its shape rests (a fish on its side, a jar on its base), from its mesh
    from tools.places import rest
    bad += rest.place_faults(place_id, places)
    # 15f. what rested on a carried piece we moved moved with it (a stall's wares, a table's cups), by the meshes
    from tools.places import riders
    bad += riders.place_faults(place_id, places, bundles=bundles)
    # 15g. a trader's goods on show are real items from the trader's own list (tools/places/displays.py)
    from tools.places import displays
    bad += displays.place_faults(place_id, places, bundles=bundles)
    # 15h. no spot in a room reached by more lights than Skyrim's rooms let reach one (place-light, A room's light)
    from tools.places import interiors as rooms
    ltab = rooms.light_table()
    for room, rrefs in built_spaces.items():
        if room != "exterior" and ltab:
            bad += [f"room {room}: {b}" for b in rooms.lit_spots(rrefs, ltab)]
    # 15b. no banner the palette replaces left hanging where the place hangs its palette banner (a missed swap)
    bad += signhang.palette_missed(built_spaces)
    # 15e. every banner hung is a palette piece or a source banner looked at and kept (banners-kept.jsonl)
    for room, rrefs in built_spaces.items():
        bases.update(io.catalogue_bases({r["base"] for r in rrefs if r.get("base")} - set(bases)))
    bad += signhang.banner_unlisted(built_spaces, bases)

    # what the people rows read of the place: its beds, its venues' room, its rooms' source names
    beds_total = 0
    bed_refs = {}
    for sdir in sorted((pdir / "spaces").iterdir()):
        sj = sdir / "space.json"
        if sdir.name == "exterior" or not sj.exists():
            continue
        sj = json.loads(sj.read_text())
        copied = io.copied_space(sj["copy_of"], src, bundles)
        known = {**io.catalogue_bases({r["base"] for r in copied.refs} - set(bases)), **bases} if sj.get("added") and copied else bases
        rows_ = io.read_jsonl(sdir / "refs.jsonl") if (sdir / "refs.jsonl").exists() else []
        as_built = swapped_in(copied.refs if copied else [], rows_)
        known = {**io.catalogue_bases({r["base"] for r in as_built if r.get("base")} - set(known)), **known}
        for b in interiors.beds_in(as_built, known, sj.get("room"), sj["copy_of"], sj.get("cut")):
            beds_total += b["sleeps"]
            bed_refs[(sdir.name, b["ref"])] = b["sleeps"]
        own = [r for r in io.read_jsonl(sdir / "refs.jsonl") if not r.get("src") and not r.get("removed")] \
            if (sdir / "refs.jsonl").exists() else []
        known = {**io.catalogue_bases({r["base"] for r in own} - set(known)), **known}
        if P and any(".SIGN" in r["id"] or signhang.is_banner(known.get(r.get("base")) or {}) for r in own):
            # 15a in a room: its hung signs and banners fixed by their real triangles against the room's own walls
            over = {r.get("src") or r["id"]: r for r in io.read_jsonl(sdir / "refs.jsonl")}   # as stages.room_refs
            room = [{**r, **over.pop(r["id"], {})} for r in (copied.refs if copied else [])] + list(over.values())
            room = [r for r in room if not r.get("removed") and r.get("pos")]
            known = {**io.catalogue_bases({r["base"] for r in room if r.get("base")} - set(known)), **known}
            mine = {r["id"] for r in own}
            found = signhang.kept_faults(f"{place_id}.{sdir.name}", room, known, None, mine) if cacheable(places, bundles) \
                else signhang.sign_faults(room, known, None, mine)
            bad += signhang.ratchet([f"{f} (in {sdir.name})" for f in found], pdir)
        for r in own:   # a bed added in the room by hand (a bedroll in a ship's hold)
            if r.get("kind") == "furniture" and interiors.is_bed(known.get(r.get("base")) or {}):
                n_ = interiors.sleeps(known.get(r["base"]) or {})
                beds_total += n_
                bed_refs[(sdir.name, r["id"])] = n_
    for r in refs:   # the guard camp's beds, outdoors
        if r.get("kind") == "furniture" and not r.get("removed") and interiors.is_bed(bases.get(r.get("base")) or {}):
            n_ = interiors.sleeps(bases.get(r["base"]) or {})
            beds_total += n_
            bed_refs[("exterior", r["id"])] = n_
    from tools.places.draft import stages as dstages
    out = {"bad": bad, "summary": dict(summary), "bed_refs": [[a, b, n] for (a, b), n in bed_refs.items()],
           "beds_total": beds_total, "srcn": srcn,
           "venue_of": _venue_of(dstages.Standing(place_id, places, bundles))}
    if mode == "place":
        return out
    return bad + _people_rows(place_id, places, bundles, pdir, place, src, bases, refs, folk, gives, out)


def _venue_of(st) -> dict:
    """What every room of the place would hold as the evening's hearth (`stages.venue`): which rooms are hearths is
    the people's (an innkeeper's work room), so the people rows choose among these."""
    from tools.places.draft import stages as dstages
    return json.loads(json.dumps({sp: dstages.venue(st, sp) for sp in st.files["spaces"] if sp != "exterior"}, default=str))


def _people_rows(place_id: str, places: Path, bundles: Path, pdir: Path, place: dict, src, bases: dict, refs: list,
                 folk: list, gives: list, geo: dict) -> list[str]:
    """The rows that read the place's people, quests, stock or talk: they run every time, on what the place's rows
    kept of the place (`geo`)."""
    from tools.places import built_first, edits
    from tools.places.draft import names
    bad: list[str] = []
    files = edits.load_place(pdir)
    bad += names.faults(files, names.room_names(place_id, files, place, gives, places, geo["srcn"]),
                        people=(places.parent / "sources" / "people" / f"{place_id}.json").exists())
    bed_refs = {(a, b): n for a, b, n in geo["bed_refs"]}
    beds_total = geo["beds_total"]
    # 6. services, beds, people
    given = {(g["seq"]) for p in folk for g in p.get("services") or []}
    for g in gives:
        if g["give_kind_id"] in people.PERSON_GIVES and g["seq"] not in given:
            bad.append(f"promised {g['give_kind_id']} ({g.get('detail')}) has nobody giving it")
    bad += trainer_faults(folk)
    sleepers = [p for p in folk if people.needs_bed(p)]   # innkeepers keep the inn all night, a band its post (Skyrim)
    at_once = built_first.asleep(sleepers)      # a day guard and a night guard take one bed between them
    if beds_total < at_once:
        bad.append(f"{at_once} people asleep at once for {beds_total} beds")
    use: dict = {}
    for p in folk:
        hours = sum(s["hours"] for s in p["routine"])
        if hours != 24:
            bad.append(f"{p['id']} routine covers {hours} hours")
        if p["role"] in people.NO_BED:
            if any(s["kind"] == "sleep" for s in p["routine"]):
                bad.append(f"{p['id']} ({p['role']}) sleeps, but the role keeps its post all day and night")
            continue
        if not p.get("bed"):
            if people.needs_bed(p):
                bad.append(f"{p['id']} ({p['role']}) has no bed")
            continue
        k = (p["bed"]["space"], p["bed"]["ref"])
        if k not in bed_refs:
            bad.append(f"{p['id']} sleeps in {k}, which is not a bed of the draft")
        use.setdefault(k, []).append(p)
    for k, who in use.items():
        n = built_first.asleep(who)
        if n > bed_refs.get(k, 0):
            bad.append(f"bed {k} slept in by {n} at once: {', '.join(str(p.get('name') or p['id']) for p in who)}")
    bad += inn_beds(folk, bed_refs, use)
    homes: dict = {}
    for p in folk:
        hh = (p.get("household") or {}).get("id")
        if hh:
            homes.setdefault(hh, set()).add(p.get("home"))
        elif p["role"] == "resident":
            bad.append(f"resident {p['id']} belongs to no household")
    for hh, hs in homes.items():
        if len(hs) != 1:
            bad.append(f"household {hh} lives in several homes {sorted(map(str, hs))}")
    from tools.places.demographics import cast_races
    races = cast_races(place_id, places)      # a person cast as a Nord may stand on a Nord actor
    for p in folk:
        if people.needs_patrol(p) and len((p.get("patrol") or {}).get("points") or []) < 2:
            bad.append(f"guard {p['id']} has no patrol")
        if not p.get("base_from"):
            bad.append(f"{p['id']} ({p['role']}) has no actor base")
        elif p["base_from"] in src.npcs and not people.usable(src.npcs[p["base_from"]], src.npcs,
                                                                             race_wanted=races.get(p["id"])):
            bad.append(f"{p['id']} built on a Nordic, levelled or beast actor {p['base_from']}")

    # no hearth sent more people at one hour than its seats and standing spots hold
    from tools.places.draft import people as dpeople
    hearths = [sp for p in folk for sp in [(p.get("work") or {}).get("space")]     # as stages.hearths reads them
               if p.get("role") == "innkeeper" and sp not in (None, "exterior")]
    hearths += (place.get("draft") or {}).get("hearths") or []
    bad += dpeople.venue_faults(folk, {sp: geo["venue_of"][sp] for sp in dict.fromkeys(hearths) if geo["venue_of"].get(sp)})

    # how people live there (town-life.md rules 28 to 34): counts, own days, open shops, spots, beds, markers
    from tools.places import life
    kind = life.place_kind(place_id)[0] if places == io.PLACES else None
    # (the floors of idle markers and seats are dressing's, judged by hand after the draft: `life check` at hand-over)
    bad += life.split_accepted([f for f in life.faults(life.load(place_id, places, bases=dict(bases)), kind)[0]
                                if not f.startswith(("R33 idle markers", "R33 seats"))], pdir)[0]

    # voices dealt so no one voice serves over 35% of a sex's Argonians and no household of three shares one
    from tools.places import voices
    vrows = voices.rows_of(place_id)
    bad += voices.faults(place_id, vrows, voices.deal(place_id, vrows))

    # no person wears or carries a mesh the worn audit fails (tools/places/wornmesh.py; cached by its inputs)
    if places == io.PLACES:
        from tools.places import wornmesh
        bad += wornmesh.faults(place_id)
    # 10. every promised crafting station placed and worked by someone
    st = place.get("stations") or {}
    for s_ in st.get("missing") or []:
        bad.append(f"promised station {s_} is missing")
    bad += station_faults(st.get("added") or [], folk, {r["id"]: r for r in refs})

    from tools.places import rulings     # the place's standing rulings a machine can test (rulings.jsonl)
    bad += rulings.check_place(place_id, places)
    from tools.places import demographics     # its people cast to the record's demographics (place-people)
    bad += demographics.faults(place_id, places)
    # the place's built beds given out in the cast's order (place-design)
    bad += built_first.faults(place_id, places)
    if places == io.PLACES:                  # a person speaking of another place has its tie recorded (place-people)
        from tools.places import ties
        bad += [x for x in ties.unrecorded() if f" of {place_id} speaks of " in x]
    if places == io.PLACES:
        from tools.places import runner, state    # who runs it, as the design's call says; the state and the order here
        bad += runner.faults(place_id)[0] + state.faults(place_id)
        bad += stranger_faults(place_id, folk)
        from tools.places import owners       # each sign on what its owner runs; an owed row a cure made stale fails here
        bad += owners.apply_owed(owners.faults(place_id, places), owners.owed_rows(pdir))[0]
    bad += quest_body_faults(io.read_jsonl(pdir / "quests.jsonl"))
    from tools.places.draft import fires
    bad += fires.stand_faults(refs, bases, fires.stands_of(refs, bases, io.read_jsonl(pdir / "people.jsonl"),
                                                            io.read_jsonl(pdir / "quests.jsonl")))
    return bad


BODY_WIDTH = 50.0   # a standing person's width (PlaceCheck.BodyWidth): two quest people nearer stand inside each other


def quest_body_faults(rows: list[dict]) -> list[str]:
    """Two quest people's spots in one space within a body's width of each other, on one floor: they stand inside each
    other (MN05's Keel-Raa and his two blades). Whether a spot stands inside a piece is the quest check's placecheck,
    on the pieces' own triangles."""
    people = [r for r in rows if str(r.get("ref", "")).startswith(("npc.", "person.")) and r.get("pos")]
    bad = []
    for i, a in enumerate(people):
        for b in people[i + 1:]:
            if a.get("ref") == b.get("ref") or (a.get("space") or "exterior") != (b.get("space") or "exterior") \
                    or abs(a["pos"][2] - b["pos"][2]) > 100:   # one person's spot in several quests is one body
                continue
            d = ((a["pos"][0] - b["pos"][0]) ** 2 + (a["pos"][1] - b["pos"][1]) ** 2) ** 0.5
            if d < BODY_WIDTH:
                bad.append(f"quest spots: {a['id']} stands {d:.0f} from {b['id']}, inside their body: set each a body's "
                           f"width ({BODY_WIDTH:.0f}) apart on open floor (place-story, Quest things get first spots)")
    return bad


def stranger_faults(place_id: str, folk: list[dict]) -> list[str]:
    """The game files' stock plan refuses a person who works in a private room whose lock list leaves them out (a
    player sent to them there trespasses, stock/doors.py): the same rule, read here from the people files, so a lane
    meets it before the game files are made."""
    from tools.places.stock import doors
    src = io.ROOT / "newworld" / "sources" / "people" / f"{place_id}.json"
    if not src.exists():
        return []
    doc = json.loads(src.read_text())
    households = {h["id"]: {"home_space": h.get("home_space")} for h in doc.get("households") or []}
    persons = {p["id"]: {"household_id": (p.get("household") or {}).get("id"), "wealth": p.get("wealth")}
               for p in doc.get("people") or []}
    return [f"{who} works in {space}, a private room not on its lock list: a player sent to them there trespasses "
            f"(work them in a public room or their own, by the skill place-npcs)"
            for who, space in doors.strangers(folk, doors.kinds(folk, households, persons))]


def station_faults(added: list[dict], folk: list[dict], ref_by: dict) -> list[str]:
    """Every added station placed and worked: by its worker's work stop, or a work stop of their day (a smith at the
    yard forge in the morning and at the shop's forge inside after)."""
    bad: list[str] = []
    for a in added:
        if a["station"] == "shrine":     # a shrine is used by the passer-by, not worked
            if a["id"] not in ref_by:
                bad.append(f"shrine {a['id']} is not placed")
            continue
        p_ = next((p for p in folk if p["id"] == a.get("by")), None)
        w = (p_ or {}).get("work")
        if w is None:
            bad.append(f"station {a['station']} has nobody to work it")
        elif a["space"] == "exterior":
            r = ref_by.get(a["id"])
            stops = [w] + [s_.get("at") or {} for s_ in p_.get("routine") or [] if s_.get("kind") == "work"]
            near = False
            for w_ in stops:
                if w_.get("space", "exterior") != "exterior":
                    continue
                c = w_.get("pos") or (ref_by.get(w_.get("ref")) or {}).get("pos")
                if r is not None and c is not None and math.dist(r["pos"][:2], c[:2]) <= w_.get("radius", 384) + 256:
                    near = True
            if not near:
                bad.append(f"station {a['station']} stands away from its worker's work stop")
        elif w.get("space") != a["space"]:
            bad.append(f"station {a['station']} is not where its worker works")
    return bad


def land_bound(row: dict, place: dict) -> float:
    """The most a land row may change the ground: the source's ground carried (`by` "ground") is bounded by the ground
    stage's cap (the place's `draft.ground_cap`, else ground.CAP); any other row eases the ground under a building, by
    `fit.patch_max` at most, but in a kit-built place, where the kit's cap holds for every row."""
    if row.get("by") == "ground":
        from tools.places.draft.ground import CAP
        return float((place.get("draft") or {}).get("ground_cap") or CAP)
    # in a kit-built place every row cuts or fills the kit's own terrain (its moats, podiums and quays): the kit's cap
    if row.get("by") == "kit" or place.get("kit"):
        return float((place.get("kit") or {}).get("ground_cap") or KIT_CAP)
    return float((place.get("fit") or {}).get("patch_max", 105.0))


PRINTED = 1000    # lines of faults printed
KIT_CAP = 1400.0   # 20 m: the kit's cuts and fills reach 17.4 m (Giovesse's podium, 1,216 units)


UNPLACEABLE = {"GRAS", "LAND", "WATR", "TXST", "LTEX"}   # records the game draws from the land, never as a placed ref


def unresolved(pdir: Path, bases: dict, cat: dict | None = None) -> list[str]:
    """A row of any space whose base names no record: in no bundle of the place, not in the asset catalogue or its
    lights, not one of ours. The game places nothing there and the build has nothing to copy."""
    if cat is None:
        from tools.places import draft_bundle
        cat = draft_bundle.catalogue()
    from tools.places.interiors import light_table
    lights = light_table()   # light records: the catalogue's lights table, apart from its placeable pieces
    out = []
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        for r in io.read_jsonl(f):
            b = r.get("base")
            if b and b != occlusion.PLANE and not r.get("removed") and b not in bases and b not in cat and b not in lights:
                out.append(f"{f.parent.name}/{r['id']}: its base {b} names no record (no bundle, catalogue or base of "
                           f"ours holds it): give it a base that exists")
    return out


def unknown_paint(pdir: Path, known: set | None = None) -> list[str]:
    """A paint row whose land texture is no record the land table holds (the catalogue's sources, the bundles' ground
    and every ground material the world file defines: tools/places/assets/land.gather): the studio cannot draw it and
    the build cannot paint it."""
    f = Path(pdir) / "paint.jsonl"
    if not f.exists():
        return []
    if known is None:
        from tools.places.assets import land
        from tools.places.draft import rowcache
        known = set(rowcache.cached("land-textures", lambda: sorted(land.gather())))
    out = []
    for ln in f.read_text(encoding="utf-8").splitlines():
        r = json.loads(ln) if ln.strip() else {}
        t = r.get("texture")
        if t and t not in known:
            out.append(f"paint {r.get('id') or r.get('why', '')[:40]}: texture {t} is no land texture we hold "
                       f"(tools/places/assets/land.gather); paint with a key the world or a source defines")
    return out


def unplaceable(refs: list[dict], cat: dict | None = None) -> list[str]:
    """A placed ref whose base is a record the game cannot place (a grass is drawn by the land's texture, not placed):
    the writer cannot copy it, and every link to it is left dangling in the plugin."""
    if cat is None:
        from tools.places import draft_bundle
        cat = draft_bundle.catalogue()
    return [f"{r['id']}: its base {r['base']} ({(cat.get(r['base']) or {}).get('edid')}) is a "
            f"{(cat.get(r['base']) or {}).get('type')} record, which cannot be placed: swap it for a static or plant"
            for r in refs if (cat.get(r.get("base")) or {}).get("type") in UNPLACEABLE]


def plan_checks(place: dict, refs: list[dict]) -> list[str]:
    """`draft.plan` (shape and faults: tools/places/draft/plan.py) against the draft's standing source buildings:
    each one's cluster judged kept. The record's promises and structures are checked by `plan.for_place`."""
    from tools.places.draft import plan
    clusters = {r.get("cluster") for r in refs if r.get("kind") == "building" and r.get("src") and r.get("cluster")}
    return [f"draft.plan: {cause}: {detail}" for cause, detail in
            plan.faults((place.get("draft") or {}).get("plan"), [], clusters=clusters)]


def light_checks(pdir: Path, place: dict, src, bases: dict, refs: list[dict]) -> list[str]:
    """Every light with its fixture (within lights.OFFSET_TOL of its source offset from it); every added station that
    Skyrim lights carrying its light, or standing nearer than two street lights may (kit_lights.NEAREST) to one that has."""
    from tools.places.draft import lights
    from tools.places.kit_lights import NEAREST
    ext = [r for r in src.exterior.refs]
    by_src = {r["id"]: r for r in ext}
    bad = lights.off_fixture(refs, by_src, lights.fixtures(ext, bases), lights.turn_of(place))
    have = {r["id"] for r in refs}
    lit = [r["pos"] for r in refs if r.get("kind") == "light"]
    for r in lights.station_lights(place["place_id"], refs, place.get("stations")):
        if r["id"] not in have and not any(math.dist(r["pos"], q) < NEAREST for q in lit):
            bad.append(f"added station {r['seat']['on']} lacks its light ({r['why']})")
    return bad


def added_nordic(key: str, base: dict, review: dict) -> str | None:
    """Why a placed base is refused as Nordic, or None: a Nordic sign always; never a door or a hatch, which may be
    Nordic; otherwise a base marked Nordic unless the
    Nordic review looked at it and judged it neutral (a stone house of Baan Malur)."""
    if io.is_nordic_sign(base):
        return " (a Nordic sign)"
    if io.is_door(None, base) or "hatch" in f"{base.get('edid') or ''} {base.get('model') or ''}".lower():
        return None   # a door or a hatch may be Nordic (owner, 2026-12-08)
    if base.get("nordic") and io.is_nordic(key, base, review):
        return " from outside the source place"
    return None


def inn_beds(folk: list[dict], bed_refs: dict, use: dict) -> list[str]:
    """An inn that rents a room keeps a bed no one owns; guards sleep in their camp or barracks, never in the inn's
    rooms. The inn is the room of the bed it lets (`room_bed`: a lodging house apart from the common room has it there),
    else the room its keeper works in."""
    bad = []
    for p in folk:
        lets = [g for g in p.get("services") or [] if (g.get("give_kind_id") or g.get("kind")) == "inn-room"]
        if not lets:
            continue
        rented = {g["room_bed"] for g in lets if g.get("room_bed")}
        inn = next((sp for (sp, k) in bed_refs if k in rented), (p.get("work") or {}).get("space"))
        if not any(sp == inn and (sp, k) not in use and (not rented or k in rented) for (sp, k) in bed_refs):
            bad.append(f"{p['id']} rents the inn's room, but every bed of {inn} is owned")
        bad += [f"guard {q['id']} sleeps in the inn {inn}" for q in folk
                if q["role"] == "guard" and (q.get("bed") or {}).get("space") == inn]
    return bad


def nordic_in_copies(pdir: Path, src, bases: dict, bundles: Path = io.BUNDLES) -> list[str]:
    """An interior copy brings its source room whole and as it comes; an override row that swaps in or adds a base
    from outside the source place must not be Nordic (the review's verdict, else the folder rule). A room added from
    another source (`draft.add` `room`) is all from outside: none of its pieces may be Nordic."""
    bad = []
    review = io.nordic_review()
    for sj in sorted((pdir / "spaces").glob("*/space.json")):
        sp = json.loads(sj.read_text())
        if sp.get("space_id") == "exterior" or not sp.get("copy_of"):
            continue
        rows = {r["src"]: r for r in io.read_jsonl(sj.parent / "refs.jsonl") if r.get("src")}
        keep = interiors.kept(sp["copy_of"], sp.get("room"), sp.get("cut"))
        src_sp = io.copied_space(sp["copy_of"], src, bundles)
        place_source = src.meta.get("source_id") or src.meta.get("bundle_id", "").removeprefix("src.")
        outside = bool(sp.get("added") and src_sp and sp["copy_of"].split("/", 1)[0] != place_source)
        if outside:
            bases = {**bases, **io.catalogue_bases({r["base"] for r in src_sp.refs})}
        for r in (src_sp.refs if src_sp else []):
            if r.get("kind") == "actor" or (keep is not None and r["id"] not in keep):
                continue
            row = rows.get(r["id"], r)
            if not outside and row.get("base") == r.get("base"):
                continue   # the place's own source room keeps its pieces as they come; only a swapped-in base is judged
            if row.get("base") == r.get("base") and io.is_door(r, bases.get(r.get("base"))):
                continue   # a room's own door leaf, as its maker set it, Nordic or not (decision 0006)
            if not row.get("removed") and not io.is_door(row, bases.get(row.get("base"))) \
                    and io.is_nordic(row.get("base"), bases.get(row.get("base")) or {}, review):
                bad.append(f"{sj.parent.name}/{r['id']} keeps a Nordic base {row['base']}")
        own = set() if outside else {r.get("base") for r in (src_sp.refs if src_sp else [])}
        for row in io.read_jsonl(sj.parent / "refs.jsonl"):
            if row.get("base") in own:
                continue   # a piece the room itself already uses (a second of its own doors) is not from outside
            if not row.get("src") and not io.is_door(row, bases.get(row.get("base"))) \
                    and io.is_nordic(row.get("base"), bases.get(row.get("base")) or {}, review):
                bad.append(f"{sj.parent.name}/{row['id']} adds a Nordic base {row['base']}")
    return bad


def same_ids(place_id: str, places: Path = io.PLACES) -> list[str]:
    """No two placed things of a place share an id: the build gives an id one record, and the writer refuses a second."""
    first, bad = {}, []
    for f in sorted((places / place_id / "spaces").glob("*/refs.jsonl")):
        for line in f.read_text().splitlines():
            i = json.loads(line)["id"] if line.strip() else None
            if i in first:
                bad.append(f"{i} is the id of two things ({first[i]} and {f.parent.name}): give one an id of its own")
            elif i:
                first[i] = f.parent.name
    return bad


def round_trip(place_id: str, places: Path = io.PLACES) -> list[str]:
    """The place files are in the contract's canonical order and text: the studio's load then write is byte-equal."""
    import tempfile
    from tools.places import edits
    pdir = places / place_id
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp) / "places" / place_id     # the writer keeps a place's sources beside its places folder
        edits.write_place(td, edits.load_place(pdir))
        return [f"{f.relative_to(td)} is not in the canonical order and text (load then write changes it)"
                for f in sorted(td.rglob("*")) if f.is_file()
                and (not (pdir / f.relative_to(td)).exists() or (pdir / f.relative_to(td)).read_bytes() != f.read_bytes())]


def build_check(place_id: str, places: Path = io.PLACES) -> list[str]:
    """The build's own checks on this draft: the place built as `draft.walk.network` builds it (cached by the place
    files' key), then every check of `tools/places/check.py` on that plugin. The same code as `check <place_id>` on
    the real build, so a draft that passes here passes there."""
    from tools.places import check as C
    from tools.places.draft import walk
    ctx, bad = walk.network(place_id, places)
    if ctx is None:
        return bad
    res = C.run(ctx)
    summary["network"] = ctx.get("streets")
    summary["build_check"] = {k: len(v) for k, v in res.items()}
    full = walk.check_out(place_id) / "shards" / place_id / "check_failures"
    full.mkdir(parents=True, exist_ok=True)
    for k, v in res.items():
        (full / f"{k}.txt").write_text("".join(f"{f}\n" for f in v))
    # every walk's corridor grows no grass on the land this build writes (tools/places/draft/walkclear.py)
    from tools.places.draft import walkclear
    grass = walkclear.place_faults(place_id, places, out=walk.check_out(place_id))
    return bad + [f"check {k}: {f}" for k, v in res.items() for f in v] + grass + unsettled(ctx, places / place_id)


def unsettled(ctx: dict, pdir: Path) -> list[str]:
    """The streets are settled on the built mesh: mending them again (`walk.mend`, the join's own pass) re-lays
    nothing."""
    from tools.places import check as C
    from tools.places.draft import walk
    W = walk.Walkable(ctx, *C.surfaces(ctx))
    bad = []
    for p in io.read_jsonl(pdir / "paths.jsonl") if (pdir / "paths.jsonl").exists() else []:
        n = walk.mend(dict(p, points=[list(q) for q in p["points"]]), W)
        if n is None or n:
            bad.append(f"street {p['id']} is not settled on the built mesh: a second mend "
                       f"{'finds no way for a stretch' if n is None else f're-lays {n} stretch(es)'}")
    summary["second_mend"] = len(bad)
    return bad


def stale_ground(place_id: str, bundles: Path = io.BUNDLES) -> list[str]:
    """One line when the world file has changed under the place's ground bundle (ground-check's test): every rule that
    reads the ground would then report faults the place does not have."""
    st = worldparts.ground_stamp(place_id, bundles)
    if not st or not ground_check.ESM.exists():
        return []
    moved = worldparts.changed(st, ground_check.ESM)
    if not moved:
        return []
    cut, world = (time.strftime("%Y-%m-%d %H:%MZ", time.gmtime(f.stat().st_mtime))
                  for f in (bundles / f"ground.{place_id}" / "bundle.json", ground_check.ESM))
    return [f"the ground bundle ground.{place_id} is stale (cut {cut}, world file {world}; changed: {'; '.join(moved)}): "
            f"run `python -m tools.places extract --ground {place_id}`"]


def phases(place_id: str, no_build: bool = False, fast=None, built=None) -> tuple[list[str], str]:
    """The draft check in two phases: first everything that needs no build (the place files, the source and ground
    bundles: ledger, promises, plan, seats, lights, sap, paths, people, round trip), in seconds; the build and its
    checks (minutes) only when the first phase is clean. Returns the faults and the phase they came from. The first
    phase changes no bundle: each is parsed once for the run (io.READ_ONLY). A stale ground bundle stops it before
    any rule runs."""
    stale = stale_ground(place_id)
    if stale:
        return stale, "fast"
    fast = fast or (_fast if no_build else _apart)
    built = built or build_check
    bad = fast(place_id)
    if bad or no_build:
        return bad, "fast"
    return built(place_id), "build"


def _fast(place_id: str) -> list[str]:
    return _read_only(lambda: check(place_id) + same_ids(place_id) + round_trip(place_id))


def _fast_and_summary(place_id: str) -> tuple[list[str], dict]:
    return _fast(place_id), dict(summary)


def _apart(place_id: str) -> list[str]:
    """The fast phase in a process that ends with it: its rules held 1.6 GB beside the whole of the build and the build's
    checks that follow (a farm's check 1.6 to 3.4 GB once its fast phase was clean, 2026-12-25)."""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    sys.stdout.flush()
    with ProcessPoolExecutor(1, mp_context=get_context("fork")) as one:
        bad, said = one.submit(_fast_and_summary, place_id).result()
    summary.clear()
    summary.update(said)
    return bad


def _read_only(fn):
    io.READ_ONLY = True
    try:
        return fn()
    finally:
        io.READ_ONLY = False
        io._LOADED.clear()


SCOPES = ("seat", "life", "doors", "glaze", "floating", "lights", "signs", "ways", "promises", "rooms", "blocks", "kits", "links", "stock", "land")   # `--only a,b`: seconds


NEAR = 2100.0   # units (30 m): the pieces and world trees that can hold up a changed piece, for `floating` over rows


def scoped(place_id: str, names: set[str], bundles: Path = io.BUNDLES, places: Path = io.PLACES,
           spaces: set[str] | None = None, rows: set[str] | None = None) -> list[str]:
    """The rules named, alone, over the place as it stands, every red at once: seat (each exterior piece at the height
    its seat rule gives), life (people at their work, shops open, R28 to R34), doors (every door of every space),
    glaze (the rooms' plain walls), serves (what each building gives the player), floating (nothing floating, buried or a stand-in), lights (each light with its
    fixture, a hanging lantern on its limb), signs (each sign and post fixed by its triangles, clear of a head),
    ways (every walk clear of solid pieces by their real shapes, tools/places/ways.py), promises (the promise list),
    stock (the owner's stock rules on the place's source rows, tools/places/stock/rules.py),
    blocks (a kit city's street blocks as its pieces stand and are modelled, tools/places/kit_blocks.py), kits (every
    kit it stands on has its row in the register, tools/newworld/place_designs.py). `spaces`:
    the doors of those spaces alone; `rows`: floating judged for those exterior rows alone, over the pieces within
    NEAR of them. The lane
    check (tools/places/lanecheck.py) runs those a change's rows reach; the full check runs after landing."""
    pdir = places / place_id
    out: list[str] = []
    if "stock" in names:   # a place may be stocked before it is drafted
        from tools.places.stock import rules as stock_rules
        out += stock_rules.faults(place_id, places)
        if names == {"stock"}:
            return out
    place = json.loads((pdir / "place.json").read_text())
    refs = [r for r in io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl") if not r.get("removed")]
    G = grd = bases = None
    if names & {"seat", "floating", "life", "lights", "signs", "ways"}:
        src = io.load(f"src.{place['source_id']}", bundles)
        grd = io.load(f"ground.{place_id}", bundles)
        bases = io.place_bases(src, grd, place)
        bases.update(io.catalogue_bases({r["base"] for r in refs if r.get("base")} - set(bases)))      # as the full check reads them
    if names & {"seat", "floating", "signs", "ways"}:
        from tools.places.draft.doors import with_land
        G = with_land(Ground.load(grd.path), pdir)
    if "seat" in names:
        want = [dict(r, pos=list(r["pos"])) for r in refs]
        seat_all(want, G)
        out += [f"{r['id']} ({r['base']}) not seated: z {r['pos'][2]:.1f}, its rule gives {w['pos'][2]:.1f}"
                for r, w in zip(refs, want) if abs(r["pos"][2] - w["pos"][2]) > SEAT_TOL
                and (rows is None or r["id"] in rows)]
    if "floating" in names:
        from tools.places.draft import obvious
        from tools.places.look import piecekeep
        wrefs = grd.exterior.refs if grd.exterior else []
        frefs, fw = refs, wrefs
        if rows is not None:
            mine = [r for r in refs if r["id"] in rows]
            near = lambda q: any(math.dist(q["pos"][:2], m["pos"][:2]) < NEAR for m in mine)  # noqa: E731
            frefs, fw = [r for r in refs if r["id"] in rows or near(r)], [w for w in wrefs if near(w)]
        with piecekeep.kept():
            got = obvious.faults(frefs, {**io.catalogue_bases({r["base"] for r in frefs + fw} - set(bases)), **bases},
                                 G, fw, (place.get("draft") or {}).get("accepted_faults") or [])
        out += got if rows is None else [f for f in got if f.split(" ", 1)[0] in rows]
    if "life" in names:
        from tools.places import life
        out += life.split_accepted([f for f in life.faults(life.load(place_id, places, bases=dict(bases)),
                                                           life.place_kind(place_id)[0])[0]
                                    if not f.startswith(("R33 idle markers", "R33 seats"))], pdir)[0]
    if "doors" in names:
        from tools.places.draft import doors
        out += doors.accepted_split(doors.place_faults(place_id, places, bundles, spaces=spaces), pdir)[0]
    if "glaze" in names:
        from tools.places import rulings
        out += rulings.check_place(place_id, places)
    if "serves" in names:
        from tools.places import serves
        out += serves.faults(place_id, places)
    if "cast" in names:
        from tools.places import built_first
        out += built_first.faults(place_id, places)
    if "lights" in names:
        out += light_checks(pdir, place, src, bases, refs)
        from tools.places.draft import hang
        if any(r.get("base") in hang.LANTERNS for r in refs):
            out += hang.faults(refs, bases, *hang.measurers(bases))
    if "signs" in names:
        from tools.places import signhang
        out += signhang.faults(refs, bases) + signhang.ratchet(signhang.sign_faults(refs, bases, G, only=rows), pdir)
    if "ways" in names:
        from tools.places import ways
        out += ways.place_faults(place_id, places, bundles, only=rows)
    if "blocks" in names:          # a kit city's streets drawn as they stand (tools/places/kit_blocks.py)
        from tools.places import kit_blocks
        out += kit_blocks.unseen(refs) + kit_blocks.stale(pdir, refs)
    if "land" in names:            # no step of land the game's record cannot hold: it stops every build beside it
        from tools.places import kit_land
        out += kit_land.place_faults(place_id, places)
    if "links" in names:
        from tools.places import links
        out += links.problems(place_id, places)
    if "kits" in names:
        from tools.newworld import place_designs
        out += place_designs.unregistered(place_id, places=places)
    if "promises" in names:
        from tools.places import promises as promise_list
        out += promise_list.faults(place_id, pdir)
    if "rooms" in names:   # each thing we set in a room rests on a real surface and cuts into nothing (triangles)
        from tools.places import rooms_rest
        out += rooms_rest.place_faults(place_id, places, spaces)
    return out


def misasked(argv: list[str]) -> str | None:
    """What is wrong with the words of a `draft check` call, read before the call waits for its turn on the machine."""
    rest = [a for a in argv if a != "--no-build"]
    if "--only" in rest:
        i = rest.index("--only")
        names = {n for n in rest[i + 1].split(",") if n} if i + 1 < len(rest) else set()
        rest = rest[:i] + rest[i + 2:]
        if not names or names - set(SCOPES):
            odd = f": no rule is called {', '.join(sorted(names - set(SCOPES)))}" if names - set(SCOPES) else ""
            return f"usage: python -m tools.places draft check <place_id> --only {','.join(SCOPES)} (any of them){odd}"
    if len(rest) != 1 or rest[0].startswith("-"):
        return "usage: python -m tools.places draft check <place_id> [--no-build] [--only <rules>]"
    return None


def main(argv: list[str]) -> int:
    if wrong := misasked(argv):
        print(wrong)
        return 2
    no_build = "--no-build" in argv
    argv = [a for a in argv if a != "--no-build"]
    if "--only" in argv:
        i = argv.index("--only")
        names = {n for n in argv[i + 1].split(",") if n}
        argv = argv[:i] + argv[i + 2:]
        bad = scoped(argv[0], names)
        for b in bad:
            print("FAIL", b)
        print(f"draft check {argv[0]} --only {','.join(sorted(names))}: {'PASS' if not bad else f'{len(bad)} problems'}")
        return 0 if not bad else 1
    bad, phase = phases(argv[0], no_build)
    if phase == "fast" and bad and not no_build:
        print("the build is not run until the fast phase is clean")
    for b in bad[:PRINTED]:
        print("FAIL", b)
    if len(bad) > PRINTED:
        print(f"... and {len(bad) - PRINTED} more")
    print("measures:", json.dumps(summary))
    print(f"draft check {argv[0]}{' (fast phase)' if phase == 'fast' else ''}: "
          f"{'PASS' if not bad else f'{len(bad)} problems'}")
    return 0 if not bad else 1

