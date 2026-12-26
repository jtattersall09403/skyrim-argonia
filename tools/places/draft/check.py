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

import functools
import json
import math
import sys
import time
from pathlib import Path

from tools.places.draft import geom, interiors, io, people, rulerows
from tools.places.draft import paths as paths_mod
from tools.places.draft.geom import LEVELLED
from tools.places.draft.fit import relief_allowed
from tools.places.draft.paths import connected, dist_to_paths
from tools.places.draft.rulerows import rule, shared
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
    """The fast phase's faults, rule by rule (RULES, below): each rule's findings are a kept row of its own, read again
    only when a file it read or a function it ran changed (draft/rulerows.py), over inputs made once a run by the first
    rule that asks."""
    R = rules_of(place_id, bundles, places, gives)
    summary.clear()
    bad: list[str] = []
    for part in ("place", "promises", "people") if R.inputs.keep else ("promises", "place", "people"):
        got, measures = R.part(part)
        bad += got
        summary.update(measures)
    return bad


def rules_of(place_id: str, bundles: Path = io.BUNDLES, places: Path = io.PLACES, gives: list | None = None) -> rulerows.Rules:
    """The place's rules for one run, kept where its files are the repository's own."""
    return rulerows.Rules(rulerows.Shared(place_id, bundles, places, gives, keep=cacheable(places, bundles)))


def cacheable(places: Path, bundles: Path) -> bool:
    """The rules' rows are kept (shared by every worktree, under the place's name) only for the repository's own
    places and bundles: a check pointed elsewhere (PLACES_DIR at a test's or an audit's copy) reads files the cache
    does not keep, and its result would stand for the real place."""
    return Path(places) == io.ROOT / "newworld" / "places" and Path(bundles) == io.ROOT / "out" / "places" / "bundles"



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


# ---- what the rules share: each made once a run by the first rule that asks (rulerows.Shared) ------------------------
@shared
def _place(C) -> dict:
    return json.loads((C.pdir / "place.json").read_text())


@shared
def _src(C):
    return io.load(f"src.{C.place['source_id']}", C.bundles)


@shared
def _grd(C):
    return io.load(f"ground.{C.place_id}", C.bundles)


@shared
def _refs(C) -> list[dict]:
    """The exterior's rows: a removed one (the editor's {id, src, removed}: the source piece kept out) stands for nothing
    a check reads."""
    return [r for r in io.read_jsonl(C.pdir / "spaces" / "exterior" / "refs.jsonl") if not r.get("removed")]


@shared
def _bases(C) -> dict:
    """The place's bases; a piece placed by hand from another plugin is known by its catalogue base (a bedroll is a bed),
    as the stages know it."""
    bases = io.place_bases(C.src, C.grd, C.place)
    bases.update(io.catalogue_bases({r["base"] for r in C.refs if r.get("base")} - set(bases)))
    return bases


@shared
def _ground(C):
    """The ground as the build lays it."""
    from tools.places.draft.doors import with_land
    return with_land(Ground.load(C.grd.path), C.pdir)


@shared
def _land(C) -> list[dict]:
    return io.read_jsonl(C.pdir / "land.jsonl")


@shared
def _ledger(C) -> list[dict]:
    return io.read_jsonl(C.pdir / "ledger.jsonl")


@shared
def _paths(C) -> list[dict]:
    return io.read_jsonl(C.pdir / "paths.jsonl")


@shared
def _folk(C) -> list[dict]:
    return io.read_jsonl(C.pdir / "people.jsonl")


@shared
def _world(C) -> list[dict]:
    return C.grd.exterior.refs if C.grd.exterior else []


@shared
def _src_by(C) -> dict:
    return {r["id"]: r for r in C.src.exterior.refs}


@shared
def _doors(C) -> list[dict]:
    """The doors into rooms. A prison marker's teleport is an arrest's (the jail's release point), not a door one walks to."""
    return [r for r in C.refs if r.get("door") and r["door"].get("to_space") not in (None, "exterior") and r.get("kind") != "marker"]


@shared
def _built(C) -> dict[str, list[dict]]:
    return _spaces_as_built(C.pdir, C.src, C.bundles, C.refs)


@shared
def _all_bases(C) -> dict:
    """The place's bases with those of every room's refs as built."""
    bases = dict(C.bases)
    for room, rrefs in C.built.items():
        if room != "exterior":
            bases.update(io.catalogue_bases({r["base"] for r in rrefs if r.get("base")} - set(bases)))
    return bases


@shared
def _rooms_said(C) -> dict[str, str]:
    """What each room says it is a copy of ("<source>/<cell>", or "")."""
    return {d.name: str((json.loads((d / "space.json").read_text()) if (d / "space.json").exists() else {}).get("copy_of") or "")
            for d in sorted((C.pdir / "spaces").glob("*"))}


# ---- the promises ----------------------------------------------------------------------------------------------------
@rule("promises", part="promises")
def _promises(C):
    from tools.places import promises as promise_list     # the promise list, met at plan time, not at hand-over
    return promise_list.faults(C.place_id, C.pdir)


# ---- the place's rules, in the order their findings are said ---------------------------------------------------------
@rule("source refs")
def _source_refs(C):
    """1. Every source ref accounted for."""
    bad = []
    seen = {(r["space"], r["src"]) for r in C.ledger}
    for sid, sp in C.src.spaces.items():
        whole = (sid, "*") in seen
        for r in sp.refs:
            if (sid, r["id"]) not in seen and not (whole and r.get("kind") != "actor"):
                bad.append(f"unaccounted source ref {sid}/{r['id']}")
    return bad


@rule("plan")
def _plan(C):
    """The record is the brief: a plan against it, and nothing of the source's it does not bring."""
    return plan_checks(C.place, C.refs)


@rule("unplaceable")
def _unplaceable(C):
    return unplaceable(C.refs)


@rule("paint")
def _paint(C):
    return unknown_paint(C.pdir)


@rule("unnamed use")
def _unnamed(C):
    return unnamed_use(C.refs, C.bases)


@rule("leftovers")
def _leftovers(C):
    from tools.places import leftovers                      # no source actor, dead, blood or note left in a room
    return leftovers.faults(C.place_id, C.places, C.bundles)


@rule("unresolved")
def _unresolved(C):
    return unresolved(C.pdir, C.bases)


@rule("design table")
def _design(C):
    from tools.places import design_table            # the place's design table names buildings and doors that stand
    return [f"design table: {b}" for b in design_table.faults(C.place_id, C.pdir)]


@rule("serves")
def _serves(C):
    from tools.places import serves                  # every building gives the player something; homes and shut doors few
    return serves.faults(C.place_id, C.places)


@rule("record", part="answer")
def _record(C):
    from tools.places.draft import promised
    return promised.record(C.place_id)


@rule("unwanted", takes=("record",))
def _unwanted(C, record):
    from tools.places.draft import promised
    unwanted = promised.drops(C.src.exterior.refs, C.bases, record, (C.place.get("draft") or {}).get("add"))
    return [f"{r['id']} ({(C.bases.get(r['base']) or {}).get('edid')}) stands: {unwanted[r['src']]}"
            for r in C.refs if r.get("src") in unwanted]


@rule("hanging lanterns")
def _hanging(C):
    from tools.places.draft import hang
    if any(r.get("base") in hang.LANTERNS for r in C.refs):   # each hanging lantern on a limb of the tree it hangs from
        return hang.faults(C.refs, C.bases, *hang.measurers(C.bases))
    return []


@rule("sap")
def _sap(C):
    from tools.places.draft import sap                     # every living Hist stands in its sap pool
    return sap.faults(C.refs, C.bases, (C.place.get("sap") or {}).get("none"))


@rule("torchbugs")
def _torchbugs(C):
    from tools.places.draft import torchbugs              # torchbugs at every living Hist and sap pool, past findings owed
    return torchbugs.faults(C.refs, C.bases, C.pdir)


@rule("floating")
def _floating(C):
    from tools.places.draft import obvious                 # no stand-in box, nothing floating, no bridge on one leg
    from tools.places.look import piecekeep               # each piece's grounding kept by exactly what it read
    with piecekeep.kept():
        return obvious.faults(C.refs, {**io.catalogue_bases({r["base"] for r in C.refs + C.world} - set(C.bases)), **C.bases},
                              C.ground, C.world, (C.place.get("draft") or {}).get("accepted_faults") or [])


@rule("falls")
def _falls(C):
    from tools.places.draft import falls                   # nothing set to stay put drops at cell load
    from tools.places.look import piecekeep
    bad = []
    for spf in sorted((C.pdir / "spaces").glob("*/refs.jsonl")):
        sp_refs, sup = io.read_jsonl(spf), falls.carried(C.pdir, spf.parent.name)
        known, out = falls.bases_of(sp_refs + sup), spf.parent.name == "exterior"
        ask = functools.partial(falls.faults, sp_refs, known, ground=C.ground if out else None, support=sup)
        bad += _kept(C, "falls", spf.parent.name, ask, sp_refs, known, sup, piecekeep.ground_about(C.ground, sp_refs) if out else None,
                     models=[b.get("model") for b in known.values()])
    return bad


@rule("overlap")
def _overlap(C):
    from tools.places import check as build_check          # one overlap rule and one accepted list with the build's check
    from tools.places import states as quest_states
    from tools.places.draft import overlap as ovl
    found = build_check.overlap_lines([ovl.thing(r, C.bases) for r in C.refs], quest_states.load(C.pdir))
    fails, _acc = build_check.apply_accepted({"overlap": found}, [a for a in build_check.accepted_checks({"place_dir": C.pdir})
                                                                  if a.get("check") == "overlap"   # the rows it reads
                                                                  and set(map(str, a.get("ids") or [])) <= {r["id"] for r in C.refs}])
    return [f"overlap: {f}" for f in fast_overlap_fails(fails.get("overlap", []))]


@rule("companions")
def _companions(C):
    from tools.places.draft import companions              # a thing its source makes of two models stays one thing
    srcs = [C.src.exterior.refs if C.src.exterior else []]
    for sid in sorted({copy_of.split("/")[0] for copy_of in C.rooms_said.values()} - {""}):
        if (C.bundles / f"src.{sid}").exists():
            other = io.load(f"src.{sid}", C.bundles)
            srcs.append(other.exterior.refs if other.exterior else [])
    return companions.faults(C.refs, srcs)


@rule("plan and record")
def _plan_record(C):
    if C.places != io.PLACES:
        return []
    from tools.places.draft import plan                    # the plan answers the record and the source's structures
    return [f"draft.plan: {c}: {d}" for c, d in plan.for_place(C.place_id)[1] if c != plan.MISSING]


@rule("differs")
def _differs(C):
    if C.places != io.PLACES:
        return []
    from tools.places.draft import differs             # a later place on a shared source says how it differs
    return differs.faults(C.place_id, C.places)


@rule("outdoors rows", part="answer")
def _outdoors_rows(C):
    """The outdoors' rows whole, and which rooms there are: what a rule of the outdoors alone takes of `spaces`, whose files the
    place's loader opens all of."""
    sj = _exterior(C) / "space.json"
    return rulerows.sha([io.read_jsonl(_exterior(C) / "refs.jsonl"), sj.read_text() if sj.exists() else None,
                         sorted(d.name for d in (C.pdir / "spaces").iterdir())])


@rule("units", takes=("outdoors rows",), unread=lambda C: C.pdir / "spaces")
def _units(C, _outdoors):
    if C.places != io.PLACES:
        return []
    from tools.places import units                     # a house stays on its platform; a tree is not moved with it
    return units.check_faults(C.place_id)


@rule("ledger")
def _ledger_rows(C):
    bad = []
    for r in C.ledger:
        if r["status"] not in ("placed", "adapted", "replaced", "dropped"):
            bad.append(f"ledger {r['src']}: unknown status {r['status']}")
        if r["status"] == "dropped" and not r.get("why"):
            bad.append(f"ledger {r['src']}: dropped without a reason")
    return bad


@rule("seat")
def _seat(C):
    """2. Seated as the rule says."""
    want = [dict(r, pos=list(r["pos"])) for r in C.refs]
    seat_all(want, C.ground)
    return [f"{r['id']} ({r['base']}) not seated: z {r['pos'][2]:.1f}, its rule gives {w['pos'][2]:.1f}"
            for r, w in zip(C.refs, want) if abs(r["pos"][2] - w["pos"][2]) > SEAT_TOL]


@rule("steep ground")
def _steep(C):
    """3. Buildings on ground no steeper than the source's (or patched)."""
    bad = []
    patched = {tuple(p["cell"]) for p in C.land}
    for r in C.refs:
        if r.get("kind") != "building" or not r["seat"].get("foot"):
            continue
        f = r["seat"]["foot"]
        s = C.src_by.get(r.get("src"))
        src_rel = foot_relief(C.src.ground, s["pos"][0], s["pos"][1], s["rot"][2], f) if s else 0.0
        rel = foot_relief(C.ground, r["pos"][0], r["pos"][1], r["rot"][2], f)
        allow = relief_allowed(src_rel, r["seat"], C.place["fit"].get("relief_norm", 64.0))
        if allow is not None and rel > allow + 1:
            cell = (math.floor(r["pos"][0] / 4096), math.floor(r["pos"][1] / 4096))
            bad.append(f"{r['id']} on ground rising {rel:.0f} (source {src_rel:.0f})"
                       f"{' despite a patch' if cell in patched else ' with no patch'}")
    return bad


@rule("water")
def _water(C):
    """4. Water where the source had water, land where it had land."""
    bad = []
    for r in C.refs:
        s = C.src_by.get(r.get("src"))
        if not s or r["seat"].get("mode") in ("on", "free", "above"):
            continue
        sw, ow = C.src.ground.wet(s["pos"][0], s["pos"][1], 16), C.ground.wet(r["pos"][0], r["pos"][1], 16)
        if r.get("kind") in ("building", "static", "furniture", "container", "door") and sw != ow:
            bad.append(f"{r['id']} ({r['kind']}) {'in water' if ow else 'on land'}; the source had it "
                       f"{'in water' if sw else 'on land'}")
    return bad


@rule("ways to doors")
def _ways_to_doors(C):
    """5. Every door reached by a path, one network."""
    bad = []
    ends = {}
    for p in C.paths:
        ends.setdefault(p.get("from"), p["points"][0])
        ends.setdefault(p.get("to"), p["points"][-1])
    for d in C.doors:
        p = door_end(d, ends)
        if C.place.get("kit") and not C.paths:
            continue        # a kit's streets are its own paving, never paths of ours: `places reach` proves each door on the walking mesh
        if C.ground.swum_to(d["pos"]):
            continue        # a drowned door is swum to
        if p is None or dist_to_paths(p, C.paths) > DOOR_REACH:
            bad.append(f"door {d['id']} reached by no path")
    if not connected(C.paths):
        bad.append("the paths are not one network")
    for d in C.doors:
        sid = d["door"]["to_space"]
        if not (C.pdir / "spaces" / sid / "space.json").exists():
            bad.append(f"door {d['id']} leads to {sid}, which is not drafted")
    return bad


@rule("land")
def _land_rows(C):
    """8. Land patches: small, bounded, never across the waterline (kit_land.crossings, the rule the kit's ground tools
    write by); one value per vertex across places; the kit edge's feather."""
    from tools.places import kit_land
    from tools.places.draft import landshare
    bad, say = [], []
    G0 = Ground.load(C.grd.path)
    points = 0
    for p in C.land:
        bound = land_bound(p, C.place)
        for row, col, dz in p["verts"]:
            points += 1
            if abs(dz) > bound + 0.5:
                bad.append(f"land patch at cell {p['cell']} ({row},{col}) changes the ground by {dz:.0f} (bound {bound:.0f})")
    # at a kit place each vertex with all its rows, which are written over one another; elsewhere each row on its own
    crossed = []
    for rows in [C.land] if C.place.get("kit") else [[p] for p in C.land]:
        crossed += kit_land.crossings(rows, G0.vertex, lambda x, y: G0.water(x * 128.0, y * 128.0), bool(C.place.get("kit")))
    said, owes = kit_land.owed(C.place_id, C.pdir, crossed)
    bad += said
    if owes:
        say.append(f"  land (8): {owes} vertices taken across the waterline are owed ({kit_land.OWED})")
    others = landshare.neighbours(C.place_id, C.places, C.land)
    mine, intake = landshare.clashes(C.place_id, C.land, others)
    bad += mine + landshare.feather_faults(C.land, others)
    # two places' kit rows disagree: the intake's finding, each place's agent cures it
    return {"bad": bad, "say": say, "measures": {
        "land_kit_clashes": intake, "patch_cells": len(C.land), "patch_points": points,
        "patch_largest": max((abs(v[2]) for p in C.land for v in p["verts"]), default=0.0)}}


@rule("streets")
def _streets(C):
    """9. Streets: never through a building, never over open water without a walkway."""
    bad = []
    walk = [r for r in C.refs if paths_mod.walked(C.bases.get(r["base"]))
            or "street" in str(r.get("why", ""))]
    solid_b = [r for r in C.refs if r.get("kind") == "building" and r not in walk and r["seat"].get("foot")
               and not geom.underfoot(r, C.bases, C.ground)]
    total = 0.0
    for p in C.paths:
        pts = p["points"]
        # a link walks the building an end of it stands in (a ship's hatch is on its ship), and no other
        own = {r["id"] for r in solid_b for e in (pts[0], pts[-1]) if geom.contains_xy(r, C.bases, e[0], e[1], 64)}
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) // 128))
            total += math.dist(a[:2], b[:2])
            for k in range(1, n):
                q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                if min(math.dist(q, pts[0][:2]), math.dist(q, pts[-1][:2])) < DOOR_REACH:
                    continue      # the step up to a door
                if any(geom.contains_xy(r, C.bases, q[0], q[1], -48) for r in solid_b if r["id"] not in own):
                    bad.append(f"street {p['id']} runs through a building at {q[0]:.0f},{q[1]:.0f}")
                    break
                if C.ground.wet(q[0], q[1], WADE) and not any(geom.contains_xy(r, C.bases, q[0], q[1], 96) for r in walk):
                    bad.append(f"street {p['id']} crosses open water at {q[0]:.0f},{q[1]:.0f} with no walkway")
                    break
    return {"bad": bad, "measures": {"streets": len(C.paths), "street_length_m": round(total / 70.0)}}


@rule("aligned")
def _aligned(C):
    """11. A replaced door or directional piece lies in the original's plane."""
    bad, aligned = [], 0
    for r in C.refs:
        al = r.get("align")
        if not al:
            continue
        old, new = geom.plane(C.bases.get(al["of"]) or {}), geom.plane(C.bases.get(r["base"]) or {})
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
        aligned += 1
    return {"bad": bad, "measures": {"aligned": aligned} if aligned else {}}


@rule("floats or buried")
def _gaps(C):
    """12. Nothing floating or buried: the gap between a thing's underside along its true outline and the ground, against
    how it sat in the source."""
    bad = []
    for r in C.refs:
        f = (r.get("seat") or {}).get("foot")
        s_ = C.src_by.get(r.get("src"))
        if not f or not s_ or r["seat"].get("mode") not in ("ground", "clear") or r.get("base") != s_.get("base") \
                or r.get("kind") not in SOLID:
            continue
        b = geom.bounds(r, C.bases)
        if not b:
            continue

        def gaps(g_, x, y, z, rot):
            hs = [g_.height(px, py) for px, py in foot_points(x, y, rot[2], f, 5)]
            return [z + geom.z_span(b, rot)[0] - h for h in hs if h is not None]
        go = gaps(C.ground, r["pos"][0], r["pos"][1], r["pos"][2], r["rot"])
        gs = gaps(C.src.ground, s_["pos"][0], s_["pos"][1], s_["pos"][2], s_["rot"])
        if not go or not gs:
            continue
        if r["seat"]["mode"] == "ground" and max(go) > max(max(gs), 0.0) + 16:
            bad.append(f"{r['id']} ({r['kind']}) floats {max(go):.0f} above our ground (source {max(gs):.0f})")
        lo_z, hi_z = (r["pos"][2] + v for v in geom.z_span(b, r["rot"]))
        part = lookgeom.is_part({"kind": r["kind"], "edid": (C.bases.get(r.get("base")) or {}).get("edid")})
        if lookgeom.is_buried(lo_z, hi_z, lo_z - max(go), False, part):
            bad.append(f"{r['id']} ({r['kind']}) buried: most of it is under our ground (lowest ground {-max(go):.0f} over its foot)")
    return bad


@rule("ground under adds")
def _under_adds(C):
    """12b. A thing we added on the ground has ground under its whole footprint: no slope beyond the source's builders'
    (it would float over the low side or sink into the high), no water under any of it."""
    from tools.places.draft import adds as adds_mod
    bad = []
    norm = C.place.get("fit", {}).get("relief_norm", 64.0)
    for r in C.refs:
        if r.get("src") or r.get("kind") not in adds_mod.STAND or (r.get("seat") or {}).get("mode") != "ground":
            continue
        if not adds_mod.ground_ok(r, C.ground, norm):
            f = r["seat"].get("foot")
            rel = foot_relief(C.ground, r["pos"][0], r["pos"][1], r["rot"][2], f) if f else 0.0
            bad.append(f"{r['id']} ({r['kind']}) has no ground under its whole footprint: the ground under it rises "
                       f"{rel:.0f} (at most {norm:.0f}) or water lies under part of it")
    return bad


@rule("ways out")
def _ways_out(C):
    """13. Every door opens the way out: its arrival on our ground, clear of collision, its plane across the way out."""
    bad = []
    G, bases = C.ground, C.bases
    for d in C.doors:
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
    return bad


@rule("arrivals read", part="answer")
def _arrivals_read(C):
    """13b. One stepping through a door faces away from it: out of a house down its lane, into a room with the door behind
    (tools/places/draft/arrivals.py)."""
    from tools.places.draft import arrivals
    return arrivals.faults(arrivals.rows_of(C.pdir))


@rule("arrivals", takes=("arrivals read",), live=True)      # it asks git what this change moved; seconds, no input made
def _arrivals(C, found):
    from tools.places.draft import doors
    bad, owes = doors.owed_split(found, C.pdir)
    return {"bad": bad, "say": [f"  arrivals (13b): {len(owes)} finding(s) owed to open fault rows ({doors.OWED})"] if owes else []}


@rule("nordic")
def _nordic(C):
    """7. Nothing Nordic among what we add from elsewhere (the source place's own pieces are accepted as they come:
    io.place_bases), and no levelled base placed."""
    bad = []
    review, barred = io.nordic_review(), io.barred()
    for r in C.refs:
        b = C.bases.get(r["base"]) or {}
        if r["base"] in barred:
            bad.append(f"{r['id']} places {r['base']}, which no place may carry: {barred[r['base']]['why']}; place {barred[r['base']]['instead']} instead")
        why = added_nordic(r["base"], b, review)
        if why:
            bad.append(f"{r['id']} places a Nordic base {r['base']}{why}")
        if str(b.get("type")) in LEVELLED:
            bad.append(f"{r['id']} places a levelled base {r['base']}")
    return bad


@rule("nordic in rooms")
def _nordic_rooms(C):
    return nordic_in_copies(C.pdir, C.src, C.bases, C.bundles)


@rule("lights")
def _lights(C):
    return light_checks(C.pdir, C.place, C.src, C.bases, C.refs)


@rule("texture swaps")
def _swaps(C):
    """13b. No carried base's texture swap lands on another shape in the mesh the game loads (F131: a mod of ours ships
    the mesh with its shapes in another order); cured by `python -m tools.places.own_bases moved --write`."""
    from tools.places import own_bases
    say = []
    try:
        moved = own_bases.moved_audit([C.place_id])
    except (OSError, ValueError) as e:   # no asset stack on this machine: the shared test reads it where there is one
        moved = []
        say.append(f"draft check: texture swaps not read ({e})")
    return {"bad": [f"texture swap: {m} (python -m tools.places.own_bases moved --write)" for m in moved], "say": say}


@rule("clear")
def _clear(C):
    """14. No world plant left standing in what we placed or on a street (the build's clear check)."""
    from tools.places.draft import clear as clearmod
    rows = io.read_jsonl(C.pdir / "clear.jsonl")
    placed = [r for r in C.refs if r.get("kind") in geom.SOLID_KINDS]
    gone = {c.get("ref") for c in rows}
    hung = clearmod.hung(_wild(C), gone, C.bases, *clearmod.lowered(C.grd.path, C.pdir))
    say = [f"  clear: {len(hung)} plant(s) and rock(s) of the world hang where the place lowered the ground, "
           f"{', '.join(r['ref'] for r in hung[:3])} among them (python -m tools.places draft clearance {C.place_id} --whole)"] if hung else []
    return {"bad": clearmod.stray(_wild(C), gone, placed, C.bases, C.paths)
            + clearmod.unfounded(rows, C.refs, C.bases, C.paths), "say": say}


def _wild(C) -> list[dict]:
    """The world's own refs about the place."""
    return [r for r in C.world if r.get("layer", "world") == "world"]


@rule("roadway")
def _roadway(C):
    """14b. Each way in from a road painted grassless from the world road to its threshold, no plant on it."""
    from tools.places.draft import roadway
    return roadway.place_faults(C.place_id, C.places)


@rule("edges")
def _edges(C):
    """14c. Each street's edges dressed and each door's apron dressed as Skyrim's are (tools/places/draft/edges.py)."""
    from tools.places.draft import edges
    dry = [r for r in C.refs if not (r.get("kind") == "door" and r.get("pos") and C.ground.swum_to(r["pos"]))]   # no apron under water
    cleared = {c.get("ref") for c in io.read_jsonl(C.pdir / "clear.jsonl")}
    return edges.ratchet(edges.faults(dry, C.paths, _wild(C), cleared), C.pdir)


# The doors are the check's dearest rule and read the outdoors whole, yet a plant matters to one in three places only:
# over a door that lies flat (a hatch: which floor is topmost at its spot), at the seat where a carried building's maker
# hangs its leaf (a piece standing there closes it), and where its own name says it is a leaf. So the outdoors' rows but
# the plants are one part of the doors' key (`outdoors built`), the plants in those places another (`plants at doors`).
def _exterior(C) -> Path:
    return C.pdir / "spaces" / "exterior"


@rule("outdoors built", part="answer")
def _outdoors_built(C):
    """What the doors read of the outdoors: every row but the plants, and which plants there are."""
    rows = io.read_jsonl(_exterior(C) / "refs.jsonl")
    sj = _exterior(C) / "space.json"
    return rulerows.sha([[r for r in rows if r.get("kind") != "plant"], sorted({str(r.get("base")) for r in rows if r.get("kind") == "plant"}),
                         sj.read_text() if sj.exists() else None])


@rule("plants' places at doors", part="answer", takes=("outdoors built",), unread=_exterior)
def _plant_places(C, _outdoors):
    """Where a plant matters to a door: [[x, y, half the side of the square round it]], and the plants that are leaves."""
    from tools.places import xform
    from tools.places.draft import doors
    refs, bases, _ground = doors.place_inputs(C.place_id, C.places, C.bundles)
    bases = doors.with_catalogue(refs, bases)
    spots = []
    if any(r.get("kind") in doors.BUILT and r.get("src") and not r.get("removed") for r in refs):
        rel = {p["frame"]: p["rel"] for v in doors.maker_placements(C.bundles).values() for p in v}
        for r in refs:
            if r.get("kind") in doors.BUILT and r.get("pos") and r.get("src") in rel:
                at = doors.np.asarray(r["pos"]) + doors.np.asarray(xform.rotation(r.get("rot") or [0, 0, 0]), float) @ (
                    doors.np.asarray(rel[r["src"]]) * float(r.get("scale") or 1.0))
                spots.append([float(at[0]), float(at[1]), doors.SEAT_POS + 1])
    for d in doors.doors_of(refs):
        b = (bases.get(d.get("base")) or {}).get("bounds")
        M = doors.np.array(xform.matrix(d["pos"], d.get("rot") or [0, 0, 0], d.get("scale", 1)), float)
        zs = [float((M @ [x, y, z, 1.0])[2]) for x in (b[0][0], b[1][0]) for y in (b[0][1], b[1][1]) for z in (b[0][2], b[1][2])] if b else [0.0]
        if max(zs) - min(zs) < 2 * doors.HATCH_THIN:      # twice the check's own measure: the two read a door's extent apart
            spots.append([float(d["pos"][0]), float(d["pos"][1]), HATCH_OVER])
    return {"spots": spots, "leaves": sorted({r["base"] for r in refs if r.get("kind") == "plant" and doors._is_leaf(r, bases)})}


HATCH_OVER = 3500.0      # doors.buried_hatches asks the pieces within 3,000 of a hatch's middle, which lies within its extent


@rule("plants at doors", part="answer", takes=("plants' places at doors",))
def _plants_at_doors(C, where):
    leaves = set(where["leaves"])
    return rulerows.sha([r for r in io.read_jsonl(_exterior(C) / "refs.jsonl") if r.get("kind") == "plant" and (
        not r.get("pos") or r.get("door") or r.get("base") in leaves
        or any(abs(r["pos"][0] - x) <= n and abs(r["pos"][1] - y) <= n for x, y, n in where["spots"]))])


@rule("doors read", part="answer", takes=("outdoors built", "plants at doors"), unread=_exterior)
def _doors_read(C, _outdoors, _plants):
    """14d. Every door of every space, outside and in, by the recipe (the skill place-doors, tools/places/draft/doors.py):
    each leaf against a person, its building and its opening, read from the meshes and the ground as built; a frame its
    sources fill standing empty."""
    from tools.places.draft import doors
    from tools.places.look import piecekeep
    try:
        with piecekeep.kept():   # each door's reading kept by exactly what it read (look/piecekeep.py)
            return doors.place_faults(C.place_id, C.places, C.bundles)
    finally:
        doors.release()      # the door check's held meshes and placements, ~1 GB at Helstrom, not read again
        _let_go()


@rule("doors", takes=("doors read", "arrivals read"), live=True)      # it asks git what this change moved; no input made
def _doors_said(C, read, arrivals):
    """A finding a walk's open fault row holds is owed to that row (doors_owed.jsonl); the stale owed rows are judged once,
    over every door finding: the door check's and the arrivals' (13b)."""
    from tools.places.draft import doors
    found, problems = doors.accepted_split(read, C.pdir)
    bad, owes = doors.owed_split(found, C.pdir, stale=True, also=arrivals)
    return {"bad": bad + problems,
            "say": [f"  doors (14d): {len(owes)} finding(s) owed to open fault rows ({doors.OWED})"] if owes else []}


@rule("plants in doorways")
def _doorplants(C):
    """14f. No plant, the place's or the world's, with its leaves in a doorway or its approach, read from its whole drawn
    mesh (tools/places/draft/doorplants.py)."""
    from tools.places.draft import doorplants
    cleared = {c.get("ref") for c in io.read_jsonl(C.pdir / "clear.jsonl")}
    return doorplants.ratchet(doorplants.faults(doorplants.found(C.refs, _wild(C), cleared, C.bases)), C.pdir)


def _source_rows(C) -> list:
    """The size and time of every source's rows, by which their scales are kept in a cache no row can see (scales._index)."""
    return [[str(f), f.stat().st_size, f.stat().st_mtime_ns] for f in sorted(C.bundles.glob("src.*/spaces/*/refs.jsonl"))]


@rule("scales", given=_source_rows)
def _scales(C):
    """14e. Every piece at its source's scale; a building added by hand at the sources' (tools/places/draft/scales.py)."""
    from tools.places.draft import scales
    return scales.ratchet(scales.place_faults(C.place_id, C.places, C.bundles), C.pdir)


def _kept(C, rule_: str, room: str, fn, *said, models=()):
    """A rule's answer of one room, kept by what it is given (look/piecekeep.answer): a change of another room asks it nothing."""
    from tools.places.look import piecekeep
    return piecekeep.answer(f"draft-{rule_}/{C.place_id}.{room}", fn, *said, models=models) if C.keep else fn()


def _let_go() -> None:
    """The meshes a rule read let go of when it ends: none of them is needed to read the next."""
    from tools.places import surfaces
    from tools.places.look import outline
    outline.let_go()
    surfaces._glb.cache_clear()


@rule("fires")
def _fires(C):
    """15. Every fire as the camp fire recipe lays it: a hearth under its flame, never on bare planks nor in the air, its
    pot and spit over it (tools/places/draft/fires.py)."""
    from tools.places.draft import fires
    from tools.places.look import outline
    from tools.places.placing.hung import frames
    fired = fires.faults(C.refs, C.bases, C.ground)
    for room, rrefs in C.built.items():   # what cooks and smiths in each room
        if room != "exterior":
            sj = C.pdir / "spaces" / room / "space.json"
            ship = fires.aboard(json.loads(sj.read_text()) if sj.exists() else None)
            known = {b: C.all_bases.get(b) or {} for b in sorted({r["base"] for r in rrefs if r.get("base")})}
            fired += _kept(C, "fires", room, functools.partial(fires.faults, rrefs, known, None, room=room, on_ship=ship),
                           rrefs, known, ship, sorted(frames()), models=[b.get("model") for b in known.values()])
            outline.let_go(most=5e8)
    _let_go()
    return fires.ratchet(fired, C.pdir)


@rule("plants on paving")
def _plants_on_paving(C):
    """15e. No kit plant with its foot on paving or a floor (tools/places/kit_plants.py)."""
    from tools.places import kit_plants
    return [f for room, rrefs in {**C.built, "exterior": C.refs}.items()
            for f in kit_plants.footing(rrefs, C.all_bases, "" if room == "exterior" else f" ({room})")]


def _models_read(rows: list[dict]) -> None:
    """The kits' models some rows stand on, kept as read: whether one is there, and its key from a cache by size and
    time, are asked without opening it."""
    from tools.places import kit_blocks
    from tools.places.draft import rowcache
    table = kit_blocks.load()
    for m in {str((table.get(r.get("base")) or {}).get("model") or "").removeprefix("meshes/") for r in rows} - {""}:
        if "/" in m:
            rowcache.note(kit_blocks.DERIVED / f"argonia-{m.split('/')[1].lower()}" / "meshes" / m)


@rule("blocks unseen")
def _blocks_unseen(C):
    from tools.places import kit_blocks
    _models_read(C.refs)
    return kit_blocks.unseen(C.refs)


@rule("dark kit lights")
def _kit_dark(C):
    from tools.places import kit_lights
    inside = [r for room, rrefs in C.built.items() if room != "exterior" for r in rrefs]
    _models_read(C.refs + inside)
    return kit_lights.dark(C.refs, inside)         # its lamps and windows glow


@rule("unpictured")
def _unpictured(C):
    from tools.places import kit_intake
    return kit_intake.unpictured(C.refs)           # every sheet its models ask for is made


@rule("kits")
def _kits(C):
    from tools.newworld import place_designs
    return place_designs.unregistered(C.place_id, places=C.places)   # every kit it stands on is in the register of kits


@rule("blocks")
def _blocks(C):
    from tools.places import kit_blocks
    _models_read(C.refs)
    return kit_blocks.stale(C.pdir, C.refs)          # its street blocks, drawn from the pieces and models as they are now


@rule("stalls")
def _stalls(C):
    """15d. Every stall someone's: a service-giver at it by day and goods on it (tools/places/draft/stalls.py)."""
    from tools.places.draft import stalls
    return [f for fn in (stalls.faults, stalls.post_faults, stalls.facing_faults) for f in fn(C.built, C.all_bases, C.folk)]


@rule("signs")
def _signs(C):
    from tools.places import signhang                    # every banner hung clear of its post
    return signhang.faults(C.refs, C.all_bases)


@rule("signs fixed")
def _signs_fixed(C):
    """15a. Every sign and banner fixed to a wall, post or the ground by its real triangles, a blade sign clear of a
    walker's head, a banner's cloth through its sway clear of the ground and of what it does not hang by."""
    from tools.places import signhang
    return signhang.ratchet(signhang.kept_faults(C.place_id, C.refs, C.all_bases, C.ground) if C.keep else
                            signhang.sign_faults(C.refs, C.all_bases, C.ground), C.pdir)


@rule("rest")
def _rest(C):
    """15c. Every loose thing we lay rests as its shape rests (a fish on its side, a jar on its base), from its mesh."""
    from tools.places import rest
    try:
        return rest.place_faults(C.place_id, C.places)
    finally:
        _let_go()


@rule("riders")
def _riders(C):
    """15f. What rested on a carried piece we moved moved with it (a stall's wares, a table's cups), by the meshes."""
    from tools.places import riders
    return riders.place_faults(C.place_id, C.places, bundles=C.bundles)


@rule("displays")
def _displays(C):
    """15g. A trader's goods on show are real items from the trader's own list (tools/places/displays.py)."""
    from tools.places import displays
    return displays.place_faults(C.place_id, C.places, bundles=C.bundles)


@rule("lit spots")
def _lit(C):
    """15h. No spot in a room reached by more lights than Skyrim's rooms let reach one (place-light, A room's light)."""
    from tools.places import interiors as rooms
    ltab = rooms.light_table()
    return [f"room {room}: {b}" for room, rrefs in C.built.items() if room != "exterior" and ltab
            for b in rooms.lit_spots(rrefs, ltab)]


@rule("banners missed")
def _banners_missed(C):
    """15b. No banner the palette replaces left hanging where the place hangs its palette banner (a missed swap)."""
    from tools.places import signhang
    return signhang.palette_missed(C.built)


@rule("banners unlisted")
def _banners_unlisted(C):
    """15e. Every banner hung is a palette piece or a source banner looked at and kept (banners-kept.jsonl)."""
    from tools.places import signhang
    return signhang.banner_unlisted(C.built, C.all_bases)


def _rooms(C):
    """Each room of the place: (its folder, its space.json, its source cell, its source's refs with our rows over them, the
    bases of them all, the rows we added)."""
    bases = C.all_bases
    for sdir in sorted((C.pdir / "spaces").iterdir()):
        sj = sdir / "space.json"
        if sdir.name == "exterior" or not sj.exists():
            continue
        sj = json.loads(sj.read_text())
        copied = io.copied_space(sj["copy_of"], C.src, C.bundles)
        known = {**io.catalogue_bases({r["base"] for r in copied.refs} - set(bases)), **bases} if sj.get("added") and copied else bases
        rows = io.read_jsonl(sdir / "refs.jsonl") if (sdir / "refs.jsonl").exists() else []
        as_built = swapped_in(copied.refs if copied else [], rows)
        known = {**io.catalogue_bases({r["base"] for r in as_built if r.get("base")} - set(known)), **known}
        own = [r for r in rows if not r.get("src") and not r.get("removed")]
        known = {**io.catalogue_bases({r["base"] for r in own} - set(known)), **known}
        yield sdir, sj, copied, as_built, known, own, rows


@rule("signs in rooms")
def _signs_in_rooms(C):
    """15a in a room: its hung signs and banners fixed by their real triangles against the room's own walls."""
    from tools.places import signhang
    bad = []
    for sdir, _sj, copied, _as_built, known, own, rows in _rooms(C):
        if not any(".SIGN" in r["id"] or signhang.is_banner(known.get(r.get("base")) or {}) for r in own):
            continue
        over = {r.get("src") or r["id"]: r for r in rows}   # as stages.room_refs
        room = [{**r, **over.pop(r["id"], {})} for r in (copied.refs if copied else [])] + list(over.values())
        room = [r for r in room if not r.get("removed") and r.get("pos")]
        known = {**io.catalogue_bases({r["base"] for r in room if r.get("base")} - set(known)), **known}
        mine = {r["id"] for r in own}
        found = signhang.kept_faults(f"{C.place_id}.{sdir.name}", room, known, None, mine) if C.keep \
            else signhang.sign_faults(room, known, None, mine)
        bad += signhang.ratchet([f"{f} (in {sdir.name})" for f in found], C.pdir)
    return bad


# ---- what the people's rules take of the place -----------------------------------------------------------------------
@rule("beds", part="answer")
def _beds(C):
    """Every bed of the draft: [[space, ref, how many it sleeps]], and how many they sleep together."""
    total, at = 0, {}
    for sdir, sj, _copied, as_built, known, own, _rows in _rooms(C):
        for b in interiors.beds_in(as_built, known, sj.get("room"), sj["copy_of"], sj.get("cut")):
            total += b["sleeps"]
            at[(sdir.name, b["ref"])] = b["sleeps"]
        for r in own:   # a bed added in the room by hand (a bedroll in a ship's hold)
            if r.get("kind") == "furniture" and interiors.is_bed(known.get(r.get("base")) or {}):
                n = interiors.sleeps(known.get(r["base"]) or {})
                total += n
                at[(sdir.name, r["id"])] = n
    for r in C.refs:   # the guard camp's beds, outdoors
        if r.get("kind") == "furniture" and interiors.is_bed(C.all_bases.get(r.get("base")) or {}):
            n = interiors.sleeps(C.all_bases.get(r["base"]) or {})
            total += n
            at[("exterior", r["id"])] = n
    return {"at": [[a, b, n] for (a, b), n in at.items()], "total": total}


@rule("source names", part="answer")
def _source_names(C):
    """Each room's name in its source: every room a player can enter says what it is."""
    return {sid: (c.meta.get("name") if c else None) for sid, copy_of in C.rooms_said.items()
            if sid != "exterior" for c in [io.copied_space(copy_of, C.src, C.bundles)]}


@rule("evening rooms", part="answer")
def _evening_rooms(C):
    """What every room of the place would hold as the evening's hearth (`stages.venue`): which rooms are hearths is
    the people's (an innkeeper's work room), so the people rules choose among these."""
    from tools.places.draft import stages
    st = stages.Standing(C.place_id, C.places, C.bundles)
    return json.loads(json.dumps({sp: stages.venue(st, sp) for sp in st.files["spaces"] if sp != "exterior"}, default=str))


@rule("gives", part="answer", given=lambda C: C.given)
def _gives(C):
    """What the record promises of the place."""
    if C.given is not None:
        return C.given
    from tools.places.draft.run import place_record
    return place_record(C.place_id)[1]


# ---- the people's rules ----------------------------------------------------------------------------------------------
@rule("names", part="people", takes=("gives", "source names"))
def _names(C, gives, source_names):
    """Every room says what it is: a name on its door, no builder's leftover, no two alike."""
    from tools.places import edits
    from tools.places.draft import names
    files = edits.load_place(C.pdir)
    return names.faults(files, names.room_names(C.place_id, files, C.place, gives, C.places, source_names),
                        people=(C.places.parent / "sources" / "people" / f"{C.place_id}.json").exists())


@rule("services and beds", part="people", takes=("gives", "beds"))
def _services_beds(C, gives, beds):
    """6. Services, beds, people."""
    from tools.places import built_first
    bad: list[str] = []
    folk = C.folk
    bed_refs = {(a, b): n for a, b, n in beds["at"]}
    given = {(g["seq"]) for p in folk for g in p.get("services") or []}
    for g in gives:
        if g["give_kind_id"] in people.PERSON_GIVES and g["seq"] not in given:
            bad.append(f"promised {g['give_kind_id']} ({g.get('detail')}) has nobody giving it")
    bad += trainer_faults(folk)
    sleepers = [p for p in folk if people.needs_bed(p)]   # innkeepers keep the inn all night, a band its post (Skyrim)
    at_once = built_first.asleep(sleepers)      # a day guard and a night guard take one bed between them
    if beds["total"] < at_once:
        bad.append(f"{at_once} people asleep at once for {beds['total']} beds")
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
    return bad


@rule("actor bases", part="people")
def _actor_bases(C):
    from tools.places.demographics import cast_races
    bad = []
    races = cast_races(C.place_id, C.places)      # a person cast as a Nord may stand on a Nord actor
    for p in C.folk:
        if people.needs_patrol(p) and len((p.get("patrol") or {}).get("points") or []) < 2:
            bad.append(f"guard {p['id']} has no patrol")
        if not p.get("base_from"):
            bad.append(f"{p['id']} ({p['role']}) has no actor base")
        elif p["base_from"] in C.src.npcs and not people.usable(C.src.npcs[p["base_from"]], C.src.npcs,
                                                                race_wanted=races.get(p["id"])):
            bad.append(f"{p['id']} built on a Nordic, levelled or beast actor {p['base_from']}")
    return bad


@rule("evenings", part="people", takes=("evening rooms",))
def _evenings(C, venue_of):
    """No hearth sent more people at one hour than its seats and standing spots hold."""
    hearths = [sp for p in C.folk for sp in [(p.get("work") or {}).get("space")]     # as stages.hearths reads them
               if p.get("role") == "innkeeper" and sp not in (None, "exterior")]
    hearths += (C.place.get("draft") or {}).get("hearths") or []
    return people.venue_faults(C.folk, {sp: venue_of[sp] for sp in dict.fromkeys(hearths) if venue_of.get(sp)})


@rule("life", part="people")
def _life(C):
    """How people live there (town-life.md rules 28 to 34): counts, own days, open shops, spots, beds, markers. (The
    floors of idle markers and seats are dressing's, judged by hand after the draft: `life check` at hand-over.)"""
    from tools.places import life
    kind = life.place_kind(C.place_id)[0] if C.places == io.PLACES else None
    return life.split_accepted([f for f in life.faults(life.load(C.place_id, C.places, bases=dict(C.bases)), kind)[0]
                                if not f.startswith(("R33 idle markers", "R33 seats"))], C.pdir)[0]


@rule("voices", part="people")
def _voices(C):
    """Voices dealt so no one voice serves over 35% of a sex's Argonians and no household of three shares one."""
    from tools.places import voices
    rows = voices.rows_of(C.place_id)
    return voices.faults(C.place_id, rows, voices.deal(C.place_id, rows))


@rule("worn gear", part="people", live=True)      # its own cache, by the size and time of the player's plugins
def _worn(C):
    """No person wears or carries a mesh the worn audit fails (tools/places/wornmesh.py)."""
    if C.places != io.PLACES:
        return []
    from tools.places import wornmesh
    return wornmesh.faults(C.place_id)


@rule("stations", part="people")
def _stations(C):
    """10. Every promised crafting station placed and worked by someone: read from what stands, by the keyword the game
    looks for, whoever placed it (a kit city's rooms and yards never pass through the `stations` stage)."""
    from tools.places.draft import run
    st = C.place.get("stations") or {}
    promised_ = {g["give_kind_id"] for g in run.place_record(C.place_id)[1]} if C.places == io.PLACES else set()
    return [f"promised station {s_} is missing" for s_ in st.get("missing") or []] \
        + stations_owed(promised_, (r["base"] for rows in C.built.values() for r in rows if r.get("base")), C.all_bases) \
        + station_faults(st.get("added") or [], C.folk, {r["id"]: r for r in C.refs})


@rule("glaze", part="people")
def _rulings(C):
    from tools.places import rulings     # the place's standing rulings a machine can test (rulings.jsonl)
    return rulings.check_place(C.place_id, C.places)


@rule("demographics", part="people")
def _demographics(C):
    from tools.places import demographics     # its people cast to the record's demographics (place-people)
    return demographics.faults(C.place_id, C.places)


@rule("cast", part="people")
def _cast(C):
    from tools.places import built_first      # the place's built beds given out in the cast's order (place-design)
    return built_first.faults(C.place_id, C.places)


@rule("ties", part="people")
def _ties(C):
    if C.places != io.PLACES:
        return []
    from tools.places import ties             # a person speaking of another place has its tie recorded (place-people)
    return [x for x in ties.unrecorded() if f" of {C.place_id} speaks of " in x]


@rule("runner", part="people")
def _runner(C):
    if C.places != io.PLACES:
        return []
    from tools.places import runner           # who runs it, as the design's call says
    return runner.faults(C.place_id)[0]


@rule("state", part="people")
def _state(C):
    if C.places != io.PLACES:
        return []
    from tools.places import state            # the state and the order here
    return state.faults(C.place_id)


@rule("strangers", part="people")
def _strangers(C):
    return stranger_faults(C.place_id, C.folk) if C.places == io.PLACES else []


@rule("owners", part="people")
def _owners(C):
    if C.places != io.PLACES:
        return []
    from tools.places import owners       # each sign on what its owner runs; an owed row a cure made stale fails here
    return owners.apply_owed(owners.faults(C.place_id, C.places), owners.owed_rows(C.pdir))[0]


@rule("quest bodies", part="people")
def _quest_bodies(C):
    return quest_body_faults(io.read_jsonl(C.pdir / "quests.jsonl"))


@rule("stands at fires", part="people")
def _fire_stands(C):
    from tools.places.draft import fires
    return fires.stand_faults(C.refs, C.bases, fires.stands_of(C.refs, C.bases, C.folk, io.read_jsonl(C.pdir / "quests.jsonl")))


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


def stations_owed(promised_: set, standing, bases: dict) -> list[str]:
    """Each promised kind of station (io.STATION_KEYWORD) that no base in `standing` works as."""
    have = {k for b in set(standing) for k in (bases.get(b) or {}).get("keywords") or []}
    return [f"promised station {k} stands nowhere: no thing in the place carries {io.STATION_KEYWORD[k]} (place-grounds, Stations)"
            for k in sorted(promised_ & set(io.STATION_KEYWORD)) if io.STATION_KEYWORD[k] not in have]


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
    rulerows.watch()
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


SCOPES = ("seat", "life", "doors", "glaze", "floating", "lights", "signs", "ways", "promises", "rooms", "blocks", "kits", "links", "stock", "land", "stations")   # `--only a,b`: seconds


NEAR = 2100.0   # units (30 m): the pieces and world trees that can hold up a changed piece, for `floating` over rows


def scoped(place_id: str, names: set[str], bundles: Path = io.BUNDLES, places: Path = io.PLACES,
           spaces: set[str] | None = None, rows: set[str] | None = None) -> list[str]:
    """The rules named, alone, over the place as it stands, every red at once: seat (each exterior piece at the height
    its seat rule gives), life (people at their work, shops open, R28 to R34), doors (every door of every space),
    glaze (the rooms' plain walls), serves (what each building gives the player), floating (nothing floating, buried or a stand-in), lights (each light with its
    fixture, a hanging lantern on its limb), signs (each sign and post fixed by its triangles, clear of a head),
    ways (every walk clear of solid pieces by their real shapes, tools/places/ways.py), promises (the promise list), stations (each promised crafting
    station stands, by its keyword),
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
    R = rules_of(place_id, bundles, places)      # the rows of the whole check, and its inputs where a rule is asked in part
    C = R.inputs
    if "seat" in names:
        out += [f for f in R.said("seat") if rows is None or f.split(" ", 1)[0] in rows]
    if "floating" in names:
        if rows is None:
            out += R.said("floating")
        else:
            from tools.places.draft import obvious
            from tools.places.look import piecekeep
            mine = [r for r in C.refs if r["id"] in rows]
            near = lambda q: any(math.dist(q["pos"][:2], m["pos"][:2]) < NEAR for m in mine)  # noqa: E731
            frefs, fw = [r for r in C.refs if r["id"] in rows or near(r)], [w for w in C.world if near(w)]
            with piecekeep.kept():
                got = obvious.faults(frefs, {**io.catalogue_bases({r["base"] for r in frefs + fw} - set(C.bases)), **C.bases},
                                     C.ground, fw, (C.place.get("draft") or {}).get("accepted_faults") or [])
            out += [f for f in got if f.split(" ", 1)[0] in rows]
    if "life" in names:
        if places == io.PLACES:
            out += R.said("life")
        else:      # another tree's copy of a real place (the lane check's merge base) is of that place's kind
            from tools.places import life
            out += life.split_accepted([f for f in life.faults(life.load(place_id, places, bases=dict(C.bases)),
                                                               life.place_kind(place_id)[0])[0]
                                        if not f.startswith(("R33 idle markers", "R33 seats"))], pdir)[0]
    if "doors" in names:
        from tools.places.draft import doors
        found = R.said("doors read") if spaces is None else doors.place_faults(place_id, places, bundles, spaces=spaces)
        out += doors.accepted_split(found, pdir)[0]
    if "glaze" in names:
        out += R.said("glaze")
    if "serves" in names:
        out += R.said("serves")
    if "cast" in names:
        out += R.said("cast")
    if "lights" in names:
        out += R.said("lights") + R.said("hanging lanterns")
    if "signs" in names:
        if rows is None:
            out += R.said("signs") + R.said("signs fixed")
        else:
            from tools.places import signhang
            out += signhang.faults(C.refs, C.bases) + signhang.ratchet(signhang.sign_faults(C.refs, C.bases, C.ground, only=rows), pdir)
    if "ways" in names:
        from tools.places import ways
        out += ways.place_faults(place_id, places, bundles, only=rows)
    if "blocks" in names:          # a kit city's streets drawn as they stand (tools/places/kit_blocks.py)
        out += R.said("blocks unseen") + R.said("blocks")
    if "land" in names:            # no step of land the game's record cannot hold: it stops every build beside it
        from tools.places import kit_land
        out += kit_land.place_faults(place_id, places)
    if "links" in names:
        from tools.places import links
        out += links.problems(place_id, places)
    if "kits" in names:
        out += R.said("kits")
    if "promises" in names:
        out += R.said("promises")
    if "stations" in names:
        out += R.said("stations")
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

