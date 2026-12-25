"""The quests' checks against the places they stand in, from the place and quest files alone (no game).

    python3 -m tools.questform.worldcheck [--forms DIR] [--out DIR]   FAIL lines, exit 1 on any

Hostiles: a hostile a quest stage switches on is judged by its place's spacing rule.
Reach: every quest thing and person of the set's quests at a place is reached on foot over the place's built walking
mesh from its way in (tools/places/reach.py); a thing lies within the player's activation reach (ACT units) of a mesh
point, with nothing solid between a standing eye there and it (the spacing sight line over the place's pieces).

A hostile a quest stage switches on fights whoever is near it when it comes: it stands as far from every friendly
stop of its place (beds, work spots, routine stops, doors, the map marker) as the place's spacing rule asks of any
hostile (tools/places/spacing.py), unless the place is hostile-held.
"""
from __future__ import annotations

import sys
from pathlib import Path

from tools.places import spacing
from tools.places.spacing import PLACES


def staged(places: Path = PLACES, records: list[dict] | None = None) -> dict[str, list[str]]:
    """place id -> the quests.jsonl row ids of the hostiles a quest stage switches on there."""
    from tools.places import quest_spots
    pl = spacing.placements(quest_spots.records() if records is None else records)
    out: dict[str, list[str]] = {}
    for f in sorted(places.glob("*/quests.jsonl")):
        for q in spacing.jsonl(f):
            p = pl.get((q.get("quest"), q.get("ref"))) or {}
            if p.get("hostile") and p.get("enabled") is False and (q.get("space") or "exterior") == "exterior":
                out.setdefault(f.parent.name, []).append(q["id"])
    return out


def findings(places: Path = PLACES, check=spacing.check_place) -> list[str]:
    out = []
    for pid, ids in staged(places).items():
        r = check(pid, sight=False, ecology=False, staged=True)
        out += [f"FAIL {pid}: {f['say']} when its stage switches it on" for f in r["findings"]
                if f.get("check") == "hostile" and f.get("id") in ids]
    return out


ACT = 180.0       # how far the player's activation reaches, units (Skyrim's iActivatePickLength)
STAND = 96.0      # a person stands on the mesh within this (the place checks' stop tolerance)
EYE = 120.0       # a standing eye over the mesh, units
THING_H = 10.0    # a thing is looked at this far over its origin


def judge(rows: list[dict], start, nearest, route, blocker) -> list[str]:
    """rows: {id, kind (person|thing|container), space, pos}. start: the way in's mesh point; nearest(space, pos, r):
    the mesh point (triangle, [x, y, z]) within r of pos, or None; route(a, b): True when b is reached on foot from a;
    blocker(eye, target): what stands between, or None."""
    out = []
    for r in rows:
        person = r["kind"] == "person"
        got = nearest(r["space"], r["pos"], ACT if not person else STAND)
        if got is None:
            out.append(f"FAIL {r['id']}: no walking mesh within {ACT if not person else STAND:.0f} units of its spot"
                       + ("" if person else ": the player cannot stand near enough to take it"))
            continue
        tri, at = got
        if not route(start, tri):
            out.append(f"FAIL {r['id']}: its spot is not reached on foot from the place's way in")
            continue
        if not person:
            eye = [at[0], at[1], at[2] + EYE]
            b = blocker(r["space"], eye, [r["pos"][0], r["pos"][1], r["pos"][2] + THING_H])
            if b:
                out.append(f"FAIL {r['id']}: from the nearest standing point {[round(v) for v in at]} {b} stands "
                           "between the eye and it")
    return out


def reach_findings(forms: Path, out: Path, places: Path = PLACES, only: list[str] | None = None) -> list[str]:
    import json


    from tools.places import check as C
    from tools.places import quest_spots
    from tools.places import reach as R
    from tools.newworld import teleports
    from tools.places.look.scene import Scene
    quests = {json.loads(f.read_text())["quest"]["id"] for f in forms.glob("*.json")}
    pl = spacing.placements(quest_spots.records())
    found = []
    for qf in sorted(places.glob("*/quests.jsonl")):
        pid = qf.parent.name
        if "@" in pid or not (qf.parent / "place.json").exists() or (only and pid not in only):
            continue                                  # a place's variant folder, not a place, or a place not asked for
        rows = []
        for q in spacing.jsonl(qf):
            p = pl.get((q.get("quest"), q.get("ref"))) or {}
            if q.get("quest") in quests and q.get("pos") and p.get("kind") in ("person", "thing", "container"):
                rows.append({"id": q["id"], "kind": p["kind"], "space": q.get("space") or "exterior",
                             "pos": [float(v) for v in q["pos"][:3]]})
        if not rows:
            continue
        ctx = C.load(pid, out)
        navs, pairs = ctx["navs"], C.door_pairs(ctx)
        cen = R.centroids(navs)
        spaces = {n.space for n in navs.values()}
        by_space: dict = {}
        for (fk, i), c in cen.items():
            by_space.setdefault(navs_space(navs, fk), []).append(((fk, i), c))

        def mesh_space(sp):
            return sp if sp in spaces else next((x for x in sorted(spaces) if x.endswith(sp)), sp)

        idx = C.nav_index(ctx)

        def nearest(sp, pos, r):
            """The mesh triangle a person stands on (the check's stop tolerance), or one a thing is within r of."""
            hit = idx.at(mesh_space(sp), pos) if r <= C.STOP_PLAN_TOL else idx.at(mesh_space(sp), pos, plan_tol=r, z_tol=r)
            return None if hit is None else (hit, cen[hit].tolist())

        # the place's way in as travel lands the player (teleports.arrival: its drafter's arrival.json, else its
        # landing or road end); a kit-built place may have none yet: said, never a crash
        arr = teleports.arrival(places, pid)
        if arr is None:
            found.append(f"{pid}: no way in to walk from (no arrival.json, landing or road end): its quest spots' reach "
                         "is not judged until the place's agent writes newworld/places/<place>/arrival.json")
            continue
        level = C.water_level(ctx)
        rows = [r for r in rows if not (r["kind"] == "person" and swims(r["space"], r["pos"], level))]
        ext = by_space.get("exterior") or []
        start = min(ext, key=lambda t: (t[1][0] - arr["x"]) ** 2 + (t[1][1] - arr["y"]) ** 2)[0] if ext else None
        scenes: dict = {}

        def blocker(sp, eye, tgt):
            if sp not in scenes:
                try:
                    sc = Scene(pid, places=places, space=sp)
                    scenes[sp] = spacing.Sight(sc.ground, sc.pieces + getattr(sc, "world", []))
                except Exception as e:      # a room whose bundle is not built: say so
                    scenes[sp] = str(e)
            S = scenes[sp]
            return None if isinstance(S, str) else S.blocker(eye, tgt)
        reached = joined_from(start, R.neighbours(navs, pairs), joins(ctx, cen, navs) + swum(start, ctx, cen, navs, level)) if start is not None else set()
        found += judge(rows, start, nearest, lambda a, b: b in reached, blocker)
    return found


def swims(space: str, pos, level) -> bool:
    """More than 50 under the open water: a creature there swims, and a player reaches a door there by swimming."""
    w = level(pos[0], pos[1]) if space == "exterior" else None
    return w is not None and pos[2] < w - 50


def swum(start, ctx: dict, cen: dict, navs: dict, level) -> list[set]:
    """The way in joined to the inside of every outdoor load door that stands under the water: the player swims to it,
    over no mesh (the Pale Harvest's deck door, 10 m down)."""
    out = []
    for o in ctx["dump"]["refs"]:
        d, p = o.get("door"), o.get("pos")
        if not d or not p or o.get("space") != "exterior" or not swims("exterior", p, level):
            continue
        to = next((r for r in ctx["dump"]["refs"] if r.get("fk") == d.get("to_ref")), None)
        if to is None or not to.get("pos") or to.get("space") == "exterior":
            continue
        g = {k for k, c in cen.items() if str(navs_space(navs, k[0])).endswith(str(to["space"]))
             and sum((c[i] - to["pos"][i]) ** 2 for i in (0, 1)) ** 0.5 <= JOIN and abs(c[2] - to["pos"][2]) <= JOIN}
        if g:
            out.append(g | {start})
    return out


JOIN = 160.0      # a door, a ladder or trapdoor, or a room's arrival point joins every mesh triangle this near it
MOVERS = ("door", "ladder", "trapdoor", "hatch", "xmarkerheading")


def joins(ctx: dict, cen: dict, navs: dict) -> list[set]:
    """Groups of triangles a player passes between other than by walking the mesh: every triangle near one load door,
    ladder, trapdoor or hatch (activators that move the player) or arrival marker of a room is joined to the rest."""
    import numpy as np
    by_space: dict = {}
    for k, c in cen.items():
        sp = navs_space(navs, k[0])
        if sp != "exterior":                          # outdoors the mesh and its door pairs join the place already
            by_space.setdefault(sp, []).append((k, c))
    arr = {sp: (list(zip(*v))[0], np.asarray(list(zip(*v))[1], float)) for sp, v in by_space.items()}
    out = []
    for o in ctx["dump"]["refs"]:
        sp = o.get("space")
        if not sp or sp == "exterior" or not o.get("pos"):
            continue
        name = str(o.get("base_edid") or "").lower()
        if not (o.get("door") or any(m in name for m in MOVERS)):
            continue
        key = sp if sp in arr else next((k for k in arr if str(k).endswith(str(sp))), None)
        if key is None:
            continue
        keys, c = arr[key]
        p = np.asarray(o["pos"][:3], float)
        near = (np.linalg.norm(c[:, :2] - p[:2], axis=1) <= JOIN) & (np.abs(c[:, 2] - p[2]) <= JOIN)
        g = {keys[i] for i in np.flatnonzero(near)}
        if len(g) > 1:
            out.append(g)
    return out


def joined_from(start, adj: dict, groups: list[set]) -> set:
    """Every triangle reached from start over the mesh's own joins and the groups."""
    member: dict = {}
    for i, g in enumerate(groups):
        for t in g:
            member.setdefault(t, []).append(i)
    seen, todo = {start}, [start]
    while todo:
        t = todo.pop()
        nxt = list(adj.get(t, {}))
        for i in member.get(t, []):
            nxt += list(groups[i])
        for u in nxt:
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return seen


def navs_space(navs, fk):
    return navs[fk].space if fk in navs else next(n.space for n in navs.values() if n.fk == fk)


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python3 -m tools.questform.worldcheck")
    ap.add_argument("--forms", default="out/questform-nw")
    ap.add_argument("--out", default=None, help="the places build output (default this tree's out/places, else main's)")
    ap.add_argument("--only", choices=("hostiles", "reach"))
    ap.add_argument("--places", nargs="*", help="only these places (a place change's own check)")
    o = ap.parse_args(argv)
    bad = [] if o.only == "reach" else [b for b in findings()
                                        if not o.places or b.split()[1].rstrip(":") in o.places]
    for b in bad:
        print(b)
    if o.only != "reach":
        print(f"hostiles at switch-on: {len(bad)} too near friendly people")
    if o.only == "hostiles":
        return 1 if bad else 0
    out = Path(o.out) if o.out else next(p for p in (Path("out/places"), Path("/home/ubuntu/skyrim-argonia/out/places"))
                                         if (p / "plugin").exists())
    from tools.places.heavy_lock import heavy_lock
    # the reach row loads each place's built mesh, dump and scenes (1.3-1.5 GB measured 2026-12-18): it takes the
    # machine's admission whoever calls it (a quest check, a place check, plugin.sh); inside an admitted job it is that job
    with heavy_lock(" ".join(["questform worldcheck reach", *(o.places or [])[:2]])):
        far = reach_findings(Path(o.forms), out, only=o.places)
    for b in far:
        print(b)
    print(f"reach: {len(far)} quest things or people a player cannot reach, stand by or see")
    return 1 if bad or far else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
