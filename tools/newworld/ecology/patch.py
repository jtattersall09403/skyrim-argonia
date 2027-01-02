"""The world's creatures as a fixed base with local patches (the skill world-build, section "The fixed base").

The ecology stage's output as it stood when pinned (out/newworld/plugin/placed/ecology: creatures, critters,
harvestables) is never placed again unless the owner asks. A change reaches the world only through a row of
newworld/sources/ecology_patches.jsonl; this stage writes the patched ecology (out/newworld/plugin/ecology), which
everything after it reads. A row is one of:

- {"op": "swap", "from": SRC, "to": SRC[, "kind": K]}: every creature of base SRC (plugin:editor id) becomes the other
  record, in place: position, rotation, identity and form id kept; its band actor copied with the new record's own
  toughness. `kind` where the other record is another kind of animal: the thing is then of that kind and size;
- {"op": "relabel", "kind": K, "hostile": true|false[, "base": SRC]}: every creature of kind K (of record SRC only,
  when named) counted hostile or calm, as its
  author made it (a kind the plan called calm whose records attack);
- {"op": "remove", "base": SRC}: every creature of that record, or every critter spawner of that base with its landing
  markers, taken out (ids freed, nothing put in its place); a row that takes nothing out says so, and fails the lane
  when the row is new;
- {"op": "replace", "cells": [[cx, cy], ...]}: those cells placed again by today's rules (a place change's cells);
  a thing the rules put where the base had it keeps its form id, a new one takes a free one;
- {"op": "landing", "marker": SRC, "spawners": [SRC, ...], "per": N, "ring": [near, far], "lift": U}: N of Skyrim's
  critter landing markers round every critter spawner of those bases, in the `landing` folder. A torchbug or moth
  goes to a plant of Skyrim's moth plant list (AAAMothPlantTypes, the marker its first entry) within 1000 units of
  its spawner and deletes itself ten seconds after it finds none (FireFly.psc, critterMoth.psc); our world's plants
  are not on the list, so each spawner gets the markers Skyrim places beside its own (2,427 in Tamriel);
- {"op": "swarm", "per": 4, "hist": 5, "ring": [3, 14], "cap": 12}: every torchbug spot of the wilds grown to a
  swarm of `per` spawners (a Hist's `hist`) within the night spawner's leash (tools/newworld/ecology/swarm.py);
- {"op": "unhide"}: each small calm animal (its kind's bindings row gives `stands`) standing in grass taller than itself
  moved to open ground of its habitat nearby, same identity and form id (tools/newworld/ecology/seen.py);
- {"op": "thicken"}: the countryside's calm animals at the province's own density, each cell short of Skyrim's calm
  animals per cell of its like class times its habitat's ratio given groups of its region's own calm kinds
  (tools/newworld/ecology/thicken.py; docs/design/ecology.md, The countryside's density). A region's shortfall runs on
  from cell to cell, so nothing added later is read by it: neither a remove row below it nor a place held since the
  creatures were laid (place.laid_places);
- {"op": "approach", "places": "built"}: insects and birds (critter spawners, no actor) round every built place's ways in and
  along the roads near it, and no hostile near a way in, at Skyrim's numbers round its villages
  (tools/newworld/ecology/approach.py);
- {"op": "relook"}: each placed hostile person drawn from a look that never attacks (winning record Unaggressive) or
  is a test actor of Skyrim's takes a look of its region's group as bindings.json now gives them, place, tier, gear
  and form id kept (tools/newworld/ecology/looks.py);
- {"op": "foes"}: hostile encounters (a ford, a pair crossing, the dead, a nest) within reach of every way of the main
  quest's routes through bands D1 and D2, at Skyrim's number a km along its roads, never near a built place
  (tools/newworld/ecology/foes.py; docs/design/ecology.md, Encounters on the ways).
- {"op": "foes", "mode": "spacing"}: hostile groups on every road and path of the world, one every `lay_gap_m` of
  wild way, and over the open land at `open_groups_per_km2`, by band D1 to D5 (newworld/sources/
  encounter_spacing.json; tools/newworld/ecology/foes.py; docs/design/ecology.md, Encounter spacing).
- {"op": "place", "id": NAME, "base": SRC, "kind": K, "size": S, "at": [{"id": ID, "x": X, "y": Y, "z": Z, "rz": R}, ...]}: a
  creature of that record set at each given spot, as a hostile of its cell's band, its id `set/NAME/ID`. The spots are chosen by
  a plan that proves them (newworld/proposals/issue-169/lake_monsters.py is one); a spot that the placer's own test fails stops the row.

`swap` and `remove` may name "cells" to act there only. Every row names "why" and "by". With no rows the patched
ecology is the base, byte for byte.

    python3 -m tools.newworld.ecology.patch adopt    # the ecology stage's fresh output becomes the base (owner's ask only)
    python3 -m tools.newworld.ecology.patch plan     # per row: refs swapped, removed; per replaced cell kept/added/removed
    python3 -m tools.newworld.ecology.patch apply    # prints the plan, then writes the patched ecology
    python3 -m tools.newworld.ecology.patch check    # untouched rows the base's to the byte; form ids given once
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile
from collections import Counter
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PLUGIN = REPO / "out/newworld/plugin"
BASE = PLUGIN / "placed/ecology"
OUT = PLUGIN / "ecology"
PATCHES = REPO / "newworld/sources/ecology_patches.jsonl"
SHARDS = ("", "critters", "harvest", "landing")     # the folders of cy*.jsonl rows, relative to the ecology folder
BODY = 100.0      # a creature this far under the ground at its x, y is inside it
OPS = ("swap", "remove", "replace", "landing", "approach", "swarm", "relabel", "unhide", "thicken", "foes", "relook", "place")
SINGLE = ("swap", "remove", "place")     # rows that speak of single things: laid over what stands, nothing shared out again


def filled(r: dict) -> dict | None:
    """A row as the patch reads it: "relief" for its cells is the relief layer's changed cells while it is on
    (relief_read.cells); None when it has none."""
    if r.get("cells") == "relief":
        from tools.newworld.world import relief_read
        r = {**r, "cells": [list(c) for c in relief_read.cells(PLUGIN.parent)]}
        return r if r["cells"] else None
    return r


def rows(path: Path | None = None) -> list[dict]:
    p = Path(path or PATCHES)
    if not p.exists():
        return []
    out = []
    for n, ln in enumerate(p.read_text().splitlines(), 1):
        if not ln.strip():
            continue
        if not (r := filled(json.loads(ln))):
            continue
        if r.get("op") not in OPS or not r.get("why") or not r.get("by"):
            raise SystemExit(f"{p.name} row {n}: a patch names its op ({', '.join(OPS)}), why and by whom")
        if r["op"] == "swap" and not (r.get("from") and r.get("to")):
            raise SystemExit(f"{p.name} row {n}: a swap names from and to")
        if r["op"] == "remove" and not r.get("base"):
            raise SystemExit(f"{p.name} row {n}: a remove names its base")
        if r["op"] == "landing" and not (r.get("marker") and r.get("spawners") and r.get("per")):
            raise SystemExit(f"{p.name} row {n}: a landing names its marker, spawners and per")
        if r["op"] == "relabel" and not (r.get("kind") and isinstance(r.get("hostile"), bool)):
            raise SystemExit(f"{p.name} row {n}: a relabel names its kind and hostile true or false")
        if r["op"] == "replace" and not r.get("cells"):
            raise SystemExit(f"{p.name} row {n}: a replace names its cells")
        if r["op"] == "place" and not (all(r.get(k) for k in ("id", "base", "kind", "size", "at"))
                                       and all({"id", "x", "y", "z", "rz"} <= set(a) for a in r["at"])):
            raise SystemExit(f"{p.name} row {n}: a place names its id, base, kind, size and the spots (id, x, y, z, rz)")
        out.append(r)
    return out


def _cells(r: dict) -> set | None:
    return {(int(c[0]), int(c[1])) for c in r["cells"]} if r.get("cells") else None


def src_of(actor: str) -> str:
    """The source record of a band actor's name (`plugin:edid@band[/size...]`, a kit `~` or cast `+` tag kept off)."""
    return actor.rsplit("@", 1)[0].split("~")[0].split("+")[0]


def takes(r: dict, o: dict) -> bool:
    """Whether remove row `r` takes thing `o`: a creature by its source record, a critter spawner (a thing with no
    actor) by its own base."""
    where = _cells(r)
    return (src_of(o["actor"]) if "actor" in o else o.get("base")) == r["base"] and (not where or tuple(o["cell"]) in where)


def unland(shards: dict, gone: set, taken: set | None = None) -> int:
    """The landing markers of the spawners `gone` (ids) taken out with them, their form ids freed."""
    n = 0
    for rel in [k for k in shards if k.startswith("landing/")]:
        keep = []
        for ln in shards[rel]:
            o = json.loads(ln) if ln else {}
            if o and o["id"].rsplit("/landing/", 1)[0] in gone:
                n += 1
                if taken is not None:
                    taken.discard(o["fid"])
            else:
                keep.append(ln)
        shards[rel] = keep
    return n


def _shard_files(root: Path) -> list[Path]:
    return sorted(f for s in SHARDS for f in (root / s if s else root).glob("cy*.jsonl"))


_FRESH: dict = {}


def _fresh(base: Path, want: set) -> dict:
    """Today's rules' rows in the wanted cells, and its actors by name: the ecology stage's placing run whole once a
    run (every replace row of the run takes its cells from the one placing)."""
    import copy
    if "whole" not in _FRESH:
        _FRESH["whole"] = _fresh_whole(base)
    whole = _FRESH["whole"]
    return {"rows": {rel: [dict(o) for o in rows if tuple(o["cell"]) in want] for rel, rows in whole["rows"].items()},
            "actors": copy.deepcopy(whole["actors"])}


def _fresh_whole(base: Path) -> dict:
    """The ecology stage run whole into a scratch copy of the plugin folder (every other folder linked)."""
    from tools.newworld.ecology import harvest as H, place as P
    with tempfile.TemporaryDirectory(dir=PLUGIN.parent) as tmp:
        root = Path(tmp)
        for d in PLUGIN.iterdir():
            if d.name not in ("ecology", "placed"):
                os.symlink(d, root / d.name)
        (root / "placed").mkdir()
        for d in (PLUGIN / "placed").iterdir():
            if d.name != "ecology":
                os.symlink(d, root / "placed" / d.name)
        P.build(root)
        H.build(root)
        got: dict = {}
        for f in _shard_files(root / "ecology"):
            rel = str(f.relative_to(root / "ecology"))
            got[rel] = [json.loads(ln) for ln in f.read_text().splitlines() if ln]
        acts = {a["name"]: a for a in json.loads((root / "ecology/actors.json").read_text())["actors"]}
    return {"rows": got, "actors": acts}


def _bonus(src: str, a: dict) -> int:
    from tools.newworld.ecology import toughness
    return toughness.bonus(src, a["size"], a["band"], toughness.load())


def _landing(shards: dict, r: dict, taken: set, ground=None) -> int:
    """Add r["per"] landing markers round every critter row of r["spawners"], each at a fixed spot from its spawner's
    identity (a ring of r["ring"] units), r["lift"] above the ground at that spot (`ground(x, y)`; over water, the
    surface at 0, as the placer sets an insect over water) or, with no ground given, above the spawner, into the shard
    of the same name under landing/. A spot 600 units off on a 30-degree bank is 350 units above or below its
    spawner: a marker set from the spawner's height alone is buried or floats."""
    from tools.newworld.ecology.place import ECO_FIRST, ECO_LAST, fid_of
    want, near, far = set(r["spawners"]), *r.get("ring", (150.0, 600.0))
    lift, given, added = float(r.get("lift", 40.0)), {int(f, 16) for f in taken}, 0
    for rel in sorted(k for k in shards if k.startswith("critters/")):
        out = shards.setdefault("landing/" + rel.split("/", 1)[1], [])
        for ln in shards[rel]:
            if not ln:
                continue
            o = json.loads(ln)
            if o.get("base") not in want:
                continue
            for k in range(int(r["per"])):
                ident = f"{o['id']}/landing/{k}"
                d = hashlib.sha256(ident.encode()).digest()
                ang = (k + d[0] / 256.0) * 2 * math.pi / int(r["per"])
                rad = near + (far - near) * d[1] / 255.0
                x, y = o["x"] + rad * math.cos(ang), o["y"] + rad * math.sin(ang)
                fid = fid_of(ident, given)
                assert ECO_FIRST <= fid <= ECO_LAST
                taken.add(f"{fid:06X}")
                out.append(json.dumps({"base": r["marker"], "cell": [math.floor(x / 4096), math.floor(y / 4096)],
                                       "fid": f"{fid:06X}", "fn": "landing", "id": ident, "kind": "landing-marker",
                                       "region": o.get("region"), "rz": 0.0, "x": round(x, 1), "y": round(y, 1),
                                       "z": round((max(float(ground(x, y)), 0.0) if ground else o["z"]) + lift, 1)}, sort_keys=True))
                added += 1
    return added


def _place(shards: dict, actors: dict, taken: set, r: dict, root: Path, ids: dict) -> int:
    """A creature set at each of row r's spots: an actor of its cell's band, tried by the placer's own test, within the cell's cap.
    `ids` (the ledger) gives a spot laid before its own form id again, and no id once given to another thing."""
    from tools.newworld.ecology import place as P, toughness
    judge, n = P.RowJudge(root), 0
    stand = [json.loads(ln) for rel, ls in shards.items() if "/" not in rel for ln in ls if ln]
    here, full = {o["id"] for o in stand}, Counter(tuple(o["cell"]) for o in stand)
    given, shown = {int(f, 16) for f in taken | set(ids.values())}, {c["id"]: c for c in P.jsonl("region")}
    for a in r["at"]:
        ident, cell = f"set/{r['id']}/{a['id']}", (math.floor(a["x"] / 4096), math.floor(a["y"] / 4096))
        if ident in here:
            continue
        c = judge.cells.get((cell[0] // 2, cell[1] // 2), {})
        band, rel = c.get("danger_band_id"), f"cy{cell[1]:+04d}.jsonl"
        name = f"{r['base']}@{band}"
        level = P.band_level(band, r["size"], judge.foe) if band in judge.foe else None
        if name in actors and actors[name]["level"] != level:
            name += f"/{r['size']}"
        if name in actors and not actors[name]["hostile"]:
            name += ("-" if "/" in name else "/") + "hostile"
        fid = ids.get(key_of(rel, {"id": ident})) or f"{P.fid_of(ident, given):06X}"
        o = {"actor": name, "band": band, "cell": list(cell), "cls": "water" if r.get("hab", "").startswith("water") else r.get("cls", "shore"),
             "fid": fid, "hab": r.get("hab", "water-fresh"), "hostile": True, "id": ident, "kind": r["kind"], "people": False,
             "region": c.get("region_id"), "rz": a["rz"], "size": r["size"], "x": a["x"], "y": a["y"], "z": a["z"]}
        act = actors.get(name) or {"name": name, "src": r["base"], "band": band, "level": level, "edid_suffix": P.edid_suffix(name, band),
                                   "health_mult": P.BAND_HEALTH[band], "kind": r["kind"], "size": r["size"], "hostile": True,
                                   "damage_bonus": toughness.bonus(r["base"], r["size"], band, toughness.load())}
        full[cell] += 1
        bad = judge(o, {name: act}) + ([f"{ident}: its cell holds more than {P.CAP[band]}"] if full[cell] > P.CAP[band] else [])
        bad += [f"{ident}: no region here"] if o["region"] not in shown else []
        if bad:
            raise SystemExit("ecology patch: place: " + "; ".join(bad))
        actors[name] = act
        taken.add(fid)
        shards.setdefault(rel, []).append(json.dumps(o, sort_keys=True))
        n += 1
    return n


def world_ground():
    """The ground height at (x, y) from the placement's own reader of the world's land (place.py, World)."""
    from tools.newworld.place.place import World
    return World().ground


def patch(base: Path, pats: list[dict], log=print, ground=None, prefix_key: str | None = None,
          ids: dict | None = None) -> dict:
    """The patched shards ({relative path: [line]}), actors and per-row tallies; nothing written. With `prefix_key`
    (prefix_key_of), the state after the rows before the first `foes` row is read from the prefix cache when that key
    holds it, else made and stored there, so a change to the foes rows or their numbers reruns only those rows."""
    from tools.newworld.ecology.place import edid_suffix
    shards = {str(f.relative_to(base)): f.read_text().splitlines() for f in _shard_files(base)}
    actors = {a["name"]: a for a in json.loads((base / "actors.json").read_text())["actors"]}
    taken = {json.loads(ln)["fid"] for lines in shards.values() for ln in lines if ln}
    tally = []
    state = {"actors": actors}
    shared = next((i for i, r in enumerate(pats) if r["op"] == "thicken"), 0)     # a remove row below it is not its to read

    def again(r: dict, cells: set) -> None:
        """Row r applied again after a replace placed `cells` anew: inside them whatever it does; outside them only
        what it adds that was not there (a way's encounter or a place's animals the replaced cells took away), never a
        change to a thing that stands, so the rest of the world stays as it was."""
        before = {rel: [ln for ln in lines if ln] for rel, lines in shards.items()}
        ids = {json.loads(ln)["id"] for lines in before.values() for ln in lines}
        one(dict(r, cells=None) if r["op"] not in ("swap", "remove") else dict(r, cells=[list(c) for c in cells]),
            Counter(), quiet=True)
        olds = {rel: [ln for ln in before.get(rel, []) if tuple(json.loads(ln)["cell"]) not in cells]
                for rel in set(before) | set(shards)}
        standing = {key_of(rel, json.loads(ln)) for rel, ls in olds.items() for ln in ls}   # outside: never changed
        for rel in olds:
            new = []
            for ln in shards.get(rel, []):
                if ln:
                    o = json.loads(ln)
                    if (tuple(o["cell"]) in cells or o["id"] not in ids) and key_of(rel, o) not in standing:
                        new.append(ln)
            shards[rel] = olds[rel] + new

    def one(r: dict, n: Counter, quiet: bool = False) -> None:
        actors = state["actors"]
        where = _cells(r)
        say = (lambda *a, **k: None) if quiet else log
        if r["op"] == "relabel":
            def hit(kind, actor):
                return kind == r["kind"] and (not r.get("base") or src_of(actor) == r["base"])
            for a in actors.values():
                if hit(a.get("kind"), a["name"]):
                    a["hostile"] = r["hostile"]
            for rel, lines in shards.items():
                out = []
                for ln in lines:
                    o = json.loads(ln) if ln and f'"kind": "{r["kind"]}"' in ln else None
                    if o and "actor" in o and hit(o["kind"], o["actor"]) and o.get("hostile") != r["hostile"]:
                        o["hostile"] = r["hostile"]
                        ln = json.dumps(o, sort_keys=True)
                        n["relabelled"] += 1
                    out.append(ln)
                shards[rel] = out
            say(f"ecology patch: relabel {r['kind']}{' ' + r['base'] if r.get('base') else ''} "
                f"{'hostile' if r['hostile'] else 'calm'}: {n['relabelled']} creatures")
        elif r["op"] == "swarm":
            from tools.newworld.ecology import swarm
            n.update(swarm.grow(shards, r, taken, Path(base).parents[1], ground, say))
        elif r["op"] == "approach":
            from tools.newworld.ecology import approach
            from tools.newworld.ecology import place as _PL
            names = sorted(_PL.ONLY_PLACES) if _PL.ONLY_PLACES is not None else None
            for name, t in approach.lay(shards, actors, taken, Path(base).parents[1], say, names=names).items():
                n.update({f"{name}:{k}": v for k, v in t.items()})
        elif r["op"] == "unhide":
            from tools.newworld.ecology import seen
            n.update(seen.unhide(shards, actors, Path(base).parents[1], say, taken))
        elif r["op"] == "thicken":
            from tools.newworld.ecology import thicken
            n.update({f"{k}:added": v for k, v in thicken.lay(shards, actors, taken, Path(base).parents[1], say,
                                                                     [(x["base"], _cells(x)) for x in pats[:shared]
                                                                      if x["op"] == "remove"]).items()})
        elif r["op"] == "relook":
            from tools.newworld.ecology import looks, place as _PL
            n["relooked"] = looks.relook(shards, actors, json.loads((_PL.SRC / "bindings.json").read_text()), src_of,
                                         edid_suffix, say)
        elif r["op"] == "foes":
            from tools.newworld.ecology import waylay

            def sunk(o, g=ground):
                return bool(g) and "z" in o and o["z"] < float(g(o["x"], o["y"])) - BODY
            n.update({f"{k}:added": v for k, v in waylay.lay(shards, actors, taken, Path(base).parents[1], say,
                                                                      r.get("mode", "main"), sunk).items()})
        elif r["op"] == "place":
            n["placed"] = _place(shards, actors, taken, r, Path(base).parents[1 if Path(base).parent.name == "placed" else 0], ids or {})
            say(f"ecology patch: place {r['id']}: {n['placed']} of {r['base']}")
        elif r["op"] == "landing":
            n["added"] = _landing(shards, r, taken, ground)
            say(f"ecology patch: landing {r['marker']}: {n['added']} markers round {len(r['spawners'])} spawner kinds")
        elif r["op"] == "replace":
            from tools.newworld.ecology import place as _PL
            if _PL.ONLY is not None:
                where = where & _PL.ONLY       # a window run places again only its window's cells
                if not where:
                    say("ecology patch: replace: none of its cells in the window")
                    return
            fresh = _fresh(base, where)
            for rel, lines in shards.items():
                old = [json.loads(ln) for ln in lines if ln and tuple(json.loads(ln)["cell"]) in where]
                keep = [ln for ln in lines if ln and tuple(json.loads(ln)["cell"]) not in where]
                fid_of = {o["id"]: o["fid"] for o in old}
                for o in old:
                    taken.discard(o["fid"])
                new = fresh["rows"].get(rel, [])
                for o in new:
                    if o["id"] in fid_of and fid_of[o["id"]] not in taken:
                        o["fid"] = fid_of[o["id"]]
                    else:
                        i = int(o["fid"], 16)
                        while f"{i:06X}" in taken:
                            i += 1
                        o["fid"] = f"{i:06X}"
                    taken.add(o["fid"])
                    if "actor" in o and o["actor"] not in actors:
                        actors[o["actor"]] = fresh["actors"][o["actor"]]
                    keep.append(json.dumps(o, sort_keys=True))
                ids_old, ids_new = set(fid_of), {o["id"] for o in new}
                n["kept"] += len(ids_old & ids_new)
                n["added"] += len(ids_new - ids_old)
                n["removed"] += len(ids_old - ids_new)
                shards[rel] = keep
            say(f"ecology patch: replace {len(where)} cells: {n['kept']} kept, {n['added']} added, {n['removed']} removed")
        else:
            src = r["from"] if r["op"] == "swap" else r["base"]
            gone: set = set()
            for rel, lines in shards.items():
                out = []
                for ln in lines:
                    if not ln:
                        continue
                    o = json.loads(ln)
                    if not (takes(r, o) if r["op"] == "remove" else "actor" in o and src_of(o["actor"]) == src
                            and (not where or tuple(o["cell"]) in where)):
                        out.append(ln)
                        continue
                    if r["op"] == "remove":
                        taken.discard(o["fid"])
                        gone.add(o["id"])
                        n["removed"] += 1
                        continue
                    old = actors[o["actor"]]
                    name = r["to"] + o["actor"][len(src):]
                    if r.get("kind"):                 # another kind of animal: that kind's own actor of the band, where one stands
                        o["kind"], old = r["kind"], dict(old, kind=r["kind"])
                        plain = f"{r['to']}@{old['band']}"
                        if plain in actors and actors[plain]["hostile"] == old["hostile"]:
                            name, old = plain, actors[plain]
                            o["size"] = old["size"]
                    if name in actors and actors[name]["level"] != old["level"]:   # the new record already an actor
                        name += ("_" if "/" in name else "/") + old["size"]                  # at another size (place.py)
                    if name in actors and actors[name]["hostile"] != old["hostile"]:
                        name += ("-" if "/" in name else "/") + ("hostile" if old["hostile"] else "calm")
                    if name not in actors:
                        actors[name] = dict(old, name=name, src=r["to"], edid_suffix=edid_suffix(name, old["band"]),
                                            damage_bonus=_bonus(r["to"], old))
                    o["actor"] = name
                    n["swapped"] += 1
                    out.append(json.dumps(o, sort_keys=True))
                shards[rel] = out
            if gone:
                unland(shards, gone, taken)
            say(f"ecology patch: {r['op']} {src}{' -> ' + r['to'] if r['op'] == 'swap' else ''}: "
                f"{n['swapped'] or n['removed']} creatures{' in ' + str(len(where)) + ' cells' if where else ''}"
                + (": THE ROW TAKES NOTHING OUT" if r["op"] == "remove" and not n["removed"] else ""))
        if r["op"] == "replace":
            # the rows before it are applied again inside its cells: today's rules' rows carry none of their work
            for q in done:
                if q["op"] != "replace":
                    again(q, where)
        state["actors"] = actors

    done: list[dict] = []
    import time
    first = next((i for i, r in enumerate(pats) if r["op"] == "foes"), len(pats))
    key = prefix_key and hashlib.sha256(json.dumps([prefix_key, pats[:first], ground is not None],
                                                   sort_keys=True).encode()).hexdigest()[:20]
    got = prefix_load(key) if key else None
    if got:
        shards.clear()
        shards.update(got["shards"])
        state["actors"] = got["actors"]
        taken.clear()               # the rows before may have freed ids of the base: the cache's set, exactly
        taken |= set(got["taken"])
        tally += got["tally"]
        done += pats[:first]
        log(f"ecology patch: rows 1-{first} as the prefix cache holds them ({key}); rows {first + 1}-{len(pats)} run")
    for r in (pats[first:] if got else pats):
        n, t0 = Counter(), time.time()
        one(r, n)
        done.append(r)
        n["seconds"] = round(time.time() - t0, 1)
        tally.append(dict(n))
        if key and not got and len(done) == first:
            prefix_store(key, {"shards": shards, "actors": state["actors"], "tally": tally,
                                "taken": sorted(taken)})
    actors = state["actors"]
    used = {json.loads(ln)["actor"] for lines in shards.values() for ln in lines if ln and '"actor"' in ln}
    actors = {k: v for k, v in actors.items() if k in used}
    behave(actors)
    return {"shards": shards, "actors": actors, "tally": tally}


PREFIX = PLUGIN.parent / "ecology-prefix"   # the state after the rows before the first foes row, by key: one file


def prefix_key_of() -> str | None:
    """The key of everything the rows before the first foes row read: the ecology-patch stage's reads (worldfile.py),
    less the rows file (the rows themselves go into the key) and what only the foes rows read (waylay.py, spacing.py,
    newworld/sources/encounter_spacing.json): a foes row comes after every other row, so they never read it. None when the stage's reads cannot be read (no cache then)."""
    try:
        from tools.newworld import worldfile as RB
        tree = RB.Tree()
        stage = next(s for s in tree.stages if s.name == "ecology-patch")
        skip = {f"src:{RB.ECOLOGY_PATCHES}", "src:newworld/sources/encounter_spacing.json", "checks",
                "src:tools/newworld/ecology/waylay.py", "src:tools/newworld/ecology/spacing.py"}
        return tree.key_of({k: v for k, v in tree.inputs(stage).items() if k not in skip})
    except Exception as e:      # noqa: BLE001 - a key we cannot take only costs the cache
        print(f"ecology patch: no prefix cache ({type(e).__name__}: {e})")
        return None


def prefix_load(key: str) -> dict | None:
    import gzip
    f = PREFIX / f"{key}.json.gz"
    return json.loads(gzip.decompress(f.read_bytes())) if f.exists() else None


def prefix_store(key: str, state: dict) -> None:
    """The one prefix state kept: an older key's file is deleted."""
    import gzip
    PREFIX.mkdir(parents=True, exist_ok=True)
    for old in PREFIX.glob("*.json.gz"):
        old.unlink()
    tmp = PREFIX / f"{key}.tmp"
    tmp.write_bytes(gzip.compress(json.dumps(state).encode(), 3))
    tmp.rename(PREFIX / f"{key}.json.gz")


def behave(actors: dict) -> None:
    """Each creature behaves as its author made it: its kind's bindings row may override that (`behaviour.override`:
    aggression, confidence, ring, with its `why`), which the world writer applies as the actor's `ai`; nothing else
    changes a creature's behaviour. The kind's `shown_name` is laid here too, as the base is never placed again: a
    kind renamed after the base gets its name on its band copies only by this stage."""
    from tools.newworld.ecology import place as _P
    kinds = json.loads((_P.SRC / "bindings.json").read_text())["kinds"]
    for a in actors.values():
        a.pop("flees", None)
        a.pop("ai", None)
        a.pop("shown", None)
        row = kinds.get(a.get("kind")) or {}
        ov = row.get("behaviour", {}).get("override")
        if ov:
            a["ai"] = ov
        if row.get("shown_name"):
            a["shown"] = row["shown_name"]


FIDS = PLUGIN.parent / "ecology-fids.json"   # every ecology thing's form id as the world file was given it, by its id
ECO_SPAN = (0xF00000, 0xFDFFFF)


def last_output(out: Path) -> dict:
    """The ledger's first filling: each thing of the last run's output, its identity (key_of) beside its form id."""
    led = {}
    for f in (_shard_files(out) if Path(out).exists() else []):
        rel = str(f.relative_to(out))
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                led[key_of(rel, o)] = o["fid"]
    return led


def key_of(rel: str, o: dict) -> str:
    """A thing's identity in the ledger: its id within its kind of shard (an actor's, a critter spawner's, a landing
    marker's), as one id may name a spawner and the marker round it."""
    return f"{rel.rpartition('/')[0]}|{o['id']}"


def stabilize(shards: dict, prior: dict, by_pos: dict | None = None) -> Counter:
    """Each thing that stands in the ledger (`prior`, id -> form id; else, first, at its spot in the world file,
    `by_pos`) keeps its form id; a new thing whose id is taken by one of those, or was ever given, takes the next id
    never given. A form id in a save names the same thing from run to run."""
    n = Counter()
    lines = [(rel, i, json.loads(ln)) for rel, ls in shards.items() for i, ln in enumerate(ls) if ln]
    want, held = {}, set()
    for rel, _i, o in lines:
        k = key_of(rel, o)
        f = prior.get(k) or ((by_pos or {}).get((round(o["x"]), round(o["y"]))) if "x" in o and "y" in o else None)
        if f and f not in held and k not in want:
            want[k] = f
            held.add(f)
    used = set(want.values()) | set(prior.values())
    nxt = ECO_SPAN[0]
    for rel, i, o in lines:
        f = want.get(key_of(rel, o))
        if f is None:
            f = o["fid"]
            if f in used:
                while f"{nxt:06X}" in used:
                    nxt += 1
                f = f"{nxt:06X}"
                n["new id given"] += 1
            used.add(f)
        if f != o["fid"]:
            n["kept as before" if key_of(rel, o) in want else "moved off a taken id"] += 1
            o["fid"] = f
            shards[rel][i] = json.dumps(o, sort_keys=True)
    return n


def apply(base: Path | None = None, out: Path | None = None, patches: Path | None = None, log=print, ground=None) -> dict:
    base, out = Path(base or BASE), Path(out or OUT)
    pats = rows(patches)
    if (new := over_standing(pats)) is not None and Path(out) == OUT and Path(out).exists():
        return lay_over(out, new, log)
    fids = Path(out).parent / FIDS.name if Path(out) != OUT else FIDS
    # the ledger: id -> form id; first filled from the last run's own output, which records each id beside its form id
    prior = json.loads(fids.read_text()) if fids.exists() else (last_output(out) or (last_output(OUT) if out != OUT else {}))
    from tools.newworld.ecology import window as W
    digests = place_digests()
    cells_rec = PLUGIN.parent / W.NAME
    now = W.take(PLUGIN.parent, pats) if Path(out) == OUT else None     # a trial into another folder records nothing
    win = window_of(out, digests, log, json.loads(cells_rec.read_text()) if now and cells_rec.exists() else None, now)
    old = {str(f.relative_to(out)): f.read_text().splitlines() for f in _shard_files(out)} if win else None
    old_actors = json.loads((out / "actors.json").read_text())["actors"] if win else None
    places_rec = Path(out).parent / "ecology-places.json" if Path(out) != OUT else PLUGIN.parent / "ecology-places.json"
    if win and not win["cells"]:
        places_rec.write_text(json.dumps(digests))
        cells_rec.write_text(json.dumps(now))
        log("ecology patch: nothing the creatures' laying reads changed in any cell: the last run's output stands")
        return {"rows": 0}
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(base, out)
    if not pats:
        log("ecology patch: no rows; the patched ecology is the base, byte for byte")
        return {"rows": 0}
    from tools.newworld.ecology import place as _PL
    _PL.ONLY, _PL.ONLY_PLACES = (win["cells"], win["places"]) if win else (None, None)
    try:
        if win:
            with started(base, old, old_actors, win["cells"]) as begin:
                got = patch(begin, pats, log, ground)
        else:
            got = patch(base, pats, log, ground, prefix_key_of())
    finally:
        _PL.ONLY, _PL.ONLY_PLACES = None, None
    if win:
        got = merged(old, old_actors, got, win["cells"])
        log(f"ecology patch: {len(win['cells'])} cells laid again, every other cell as the last run left it")
    log(f"ecology patch: form ids kept: {dict(stabilize(got['shards'], prior))} ({len(prior)} ids in the ledger)")
    ledger = dict(prior)
    ledger.update({key_of(rel, json.loads(ln)): json.loads(ln)["fid"] for rel, ls in got["shards"].items() for ln in ls if ln})
    fids.write_text(json.dumps(ledger, sort_keys=True))
    for rel, lines in got["shards"].items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    doc = json.loads((base / "actors.json").read_text())
    order = [a["name"] for a in doc["actors"] if a["name"] in got["actors"]]
    order += sorted(k for k in got["actors"] if k not in set(order))
    doc["actors"] = [got["actors"][k] for k in order]
    (out / "actors.json").write_text(json.dumps(doc, indent=1))
    h = hashlib.sha256()
    for f in sorted((out).glob("cy*.jsonl")):
        h.update(f.read_bytes())
    man = json.loads((base / "manifest.json").read_text())
    man.update(shard_sha256=h.hexdigest(), refs=sum(len(got["shards"][str(f.relative_to(out))]) for f in out.glob("cy*.jsonl")),
               patches_sha256=hashlib.sha256(Path(patches or PATCHES).read_bytes()).hexdigest()[:16], patched=got["tally"],
               )
    (out / "manifest.json").write_text(json.dumps(man, indent=1))
    places_rec.write_text(json.dumps(digests))        # last: a run stopped before here is no run to start from
    if now:
        cells_rec.write_text(json.dumps(now))
    return {"rows": len(pats)}


@contextlib.contextmanager
def started(base: Path, old: dict, old_actors: list, cells: set):
    """A folder a window run starts from in the base's place: the base's rows inside the window, the last run's output
    outside it, so every rule that counts what stands near a cell counts what the world holds there."""
    with tempfile.TemporaryDirectory(dir=PLUGIN.parent) as tmp:
        root = Path(tmp)
        for d in PLUGIN.iterdir():
            if d.name not in ("ecology", "placed"):
                os.symlink(d, root / d.name)
        begin = root / "placed/ecology"
        begin.mkdir(parents=True)
        mine = {str(f.relative_to(base)): [ln for ln in f.read_text().splitlines() if ln and tuple(json.loads(ln)["cell"]) in cells]
                for f in _shard_files(base)}
        for rel in set(mine) | set(old):
            (begin / rel).parent.mkdir(parents=True, exist_ok=True)
            keep = [ln for ln in old.get(rel, []) if ln and tuple(json.loads(ln)["cell"]) not in cells]
            (begin / rel).write_text("\n".join(keep + mine.get(rel, [])) + "\n")
        acts = {a["name"]: a for a in [*json.loads((base / "actors.json").read_text())["actors"], *old_actors]}
        (begin / "actors.json").write_text(json.dumps({"actors": list(acts.values())}))
        yield begin


# the stage's reads that are one place's own (tools/newworld/worldfile.py): a change of only these is redone in a window
PLACE_READS = ("src:newworld/places/*/", "out:places/shards/*/")
PLACE_FILES = ("arrival.json", "approaches.json", "paths.jsonl", "land.jsonl", "spaces/exterior/refs.jsonl")
WAYS = ("arrival.json", "approaches.json", "paths.jsonl")   # a place's ways in: the approach rule and the quest legs


def _pts(rows) -> list:
    return sorted({(round(o["pos"][0]), round(o["pos"][1])) for o in rows
                   if isinstance(o, dict) and o.get("pos") and (o.get("space") or "exterior") == "exterior"})


def place_digests() -> dict:
    """place -> {file: digest} of what the stage reads of it, and the spots the creature rules keep clear of: its built
    plan's outdoor things, people and markers (`pts`) and its own outdoor rows (`refs`)."""
    from tools.newworld.ecology import approach as A, place as _PL
    from tools.newworld.ecology.window import LOOSE
    got, critters = {}, A.critter_bases()
    for d in sorted(Path(A.PLACES).iterdir()):
        if not d.is_dir() or "@" in d.name:
            continue
        files = {n: hashlib.sha256((d / n).read_bytes()).hexdigest()[:16] if (d / n).exists() else "-" for n in PLACE_FILES}
        plan = _PL.SHARDS / d.name / "plan.json"
        doc = json.loads(plan.read_text()) if plan.exists() else {}
        ppl = doc.get("people") or {}
        files["plan"] = hashlib.sha256(plan.read_bytes()).hexdigest()[:16] if plan.exists() else "-"
        refs, land = d / "spaces/exterior/refs.jsonl", d / "land.jsonl"
        rows_ = [json.loads(x) for x in refs.read_text().splitlines() if x.strip()] if refs.exists() else []
        lift = defaultdict(list)
        for x in land.read_text().splitlines() if land.exists() else []:
            if x.strip():
                r = json.loads(x)
                lift[f"{r['cell'][0]},{r['cell'][1]}"].append(r["verts"])
        built = [o for o in doc.get("refs", []) if isinstance(o, dict)]
        got[d.name] = {"files": files,
                       "pts": _pts([*(o for o in built if o.get("kind") not in LOOSE), *ppl.get("actors", []), *ppl.get("markers", [])]),
                       "loose": _pts(o for o in built if o.get("kind") in LOOSE),
                       "land": sorted({(c["x"], c["y"]) for c in doc.get("land", [])}),
                       "lift": {c: hashlib.sha256(json.dumps(v).encode()).hexdigest()[:12] for c, v in sorted(lift.items())},
                       "refs": _pts(o for o in rows_ if o.get("base") in critters)}
    return got


def _moved(was: dict, now: dict, k: str) -> set:
    """The spots of `k` in one record alone. A record made before the loose goods stood apart holds them among its
    spots: such a spot is unmoved where the place still has anything there."""
    a, b = {tuple(x) for x in was.get(k, [])}, {tuple(x) for x in now.get(k, [])}
    if was and "loose" not in was:
        return (b - a) | (a - b - {tuple(x) for x in now.get("loose", [])} if k == "pts" else set())
    return a ^ b


def _near(pts, metres: float) -> set:
    """The cells within `metres` of any of the points."""
    r = metres * 70.0
    return {(cx, cy) for x, y in pts for cx in range(math.floor((x - r) / 4096), math.floor((x + r) / 4096) + 1)
            for cy in range(math.floor((y - r) / 4096), math.floor((y + r) / 4096) + 1)}


def reach_of(p: str, pts: list) -> set:
    """The cells the rules of place `p`'s ways reach: the approach rule's rings round it and its ways in, its roads as
    far as that rule reads them from a way in, its walks, and the quest legs that start or end there."""
    from tools.newworld.ecology import approach as A, foes, place as _PL
    keep = _PL.CLEAR_M + _PL.PREY_GAP_M
    reach = max(A.measures(None)["rings"])
    road = json.loads(Path(A.VILLAGES).read_text()).get("road_reach_m", 600.0)
    try:
        ins, routes = A.ways(p)
    except (OSError, ValueError, KeyError):
        ins, routes = [], []
    cells = _near([tuple(x) for x in pts], reach + keep) | _near(ins, reach + keep) | _near(A.walk_points(p), keep)
    for rt in routes:
        cells |= _near([q for q in rt if min(math.dist(q, w) for w in ins) <= road * 70.0], keep)
    for leg in foes.legs():
        if p in (leg["a"], leg["b"]):
            cells |= _near(leg["pts"], keep)
    return cells


def window_of(out: Path, digests: dict, log=print, was_cells: dict | None = None, now_cells: dict | None = None) -> dict | None:
    """The cells a run lays again, sized by what each creature rule reaches from what moved, when the rebuild says which
    reads moved (NW_STAGE_CHANGED) and the last run recorded what it read (window.py, and each place beside it):
    - the ground, the plants and the landings of a cell: that cell (window.moved);
    - a built thing, person or marker of a place that moved: the cells within CLEAR_M + PREY_GAP_M of its old and new
      spot (wildlife keeps clear of it, prey keeps its gap); never a place's loose dressing (window.LOOSE);
    - a critter spawner a place set by hand: the same;
    - a land row: its cells and their neighbours (a carried cell takes nothing; its lift is the rule's);
    - a way in (arrival, approaches, paths): reach_of the place.
    `places`: those, and every place whose own rules reach a cell of the window, which lay their share there again.
    None when anything else moved."""
    from tools.newworld import edited
    if (mine := edited.cells()) is not None and Path(out) == OUT and Path(out).exists():     # an edit lays its own cells and no other
        reach = {p for p in digests if (Path(REPO) / "newworld/places" / p / "arrival.json").exists()
                 and reach_of(p, digests[p].get("pts", [])) & mine}
        return {"places": reach, "cells": set(mine)}
    changed = json.loads(os.environ.get("NW_STAGE_CHANGED", "null"))
    rec = Path(out).parent / "ecology-places.json" if Path(out) != OUT else PLUGIN.parent / "ecology-places.json"
    if not changed or not rec.exists() or not was_cells or not now_cells or not Path(out).exists():
        return None
    from tools.newworld.ecology import place as _PL, window as W
    cells = W.moved(was_cells, now_cells, changed, log)
    if cells is None:
        return None
    was = json.loads(rec.read_text())
    keep = _PL.CLEAR_M + _PL.PREY_GAP_M
    for p in sorted(set(was) | set(digests)):
        a, b = was.get(p, {}), digests.get(p, {})
        if a.get("files") == b.get("files"):
            continue
        mine = set()
        for k in ("pts", "refs"):
            mine |= _near(_moved(a, b, k), keep)
        land = {tuple(x) for x in a.get("land", [])} ^ {tuple(x) for x in b.get("land", [])}
        if "lift" in a:
            land |= {tuple(int(v) for v in c.split(",")) for c in a["lift"].keys() | b.get("lift", {}).keys()
                     if a["lift"].get(c) != b.get("lift", {}).get(c)}
        elif a.get("files", {}).get("land.jsonl") != b.get("files", {}).get("land.jsonl"):
            land |= {tuple(int(v) for v in c.split(",")) for c in b.get("lift", {})}
        mine |= {(c[0] + dx, c[1] + dy) for c in land for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        if any(a.get("files", {}).get(f) != b.get("files", {}).get(f) for f in WAYS):
            mine |= reach_of(p, b.get("pts") or a.get("pts", []))
        if mine:
            log(f"ecology patch: {p}: {len(mine)} cells")
        cells |= mine
    places = {p for p in digests if cells and (Path(REPO) / "newworld/places" / p / "arrival.json").exists()
              and reach_of(p, digests[p].get("pts", [])) & cells}
    return {"places": places, "cells": cells}


def merged(old: dict, old_actors: list, got: dict, cells: set) -> dict:
    """The window's run laid over the last run's output: outside the window every line as it was, inside it the run's,
    a thing that stands outside never given twice."""
    outside = {rel: [ln for ln in ls if ln and tuple(json.loads(ln)["cell"]) not in cells] for rel, ls in old.items()}
    standing = {key_of(rel, json.loads(ln)) for rel, ls in outside.items() for ln in ls}
    shards = {}
    for rel in set(outside) | set(got["shards"]):
        mine = {key_of(rel, json.loads(ln)): ln for ln in outside.get(rel, [])}
        seq, put = [], set()
        for ln in got["shards"].get(rel, []):         # the run's order, which keeps the base's
            if not ln:
                continue
            o = json.loads(ln)
            k = key_of(rel, o)
            if k in put:
                continue
            if k in mine:
                seq.append(mine[k])
                put.add(k)
            elif tuple(o["cell"]) in cells and k not in standing:
                seq.append(ln)
                put.add(k)
        seq += [ln for k, ln in mine.items() if k not in put]
        shards[rel] = seq
    used = {json.loads(ln)["actor"] for ls in shards.values() for ln in ls if ln and '"actor"' in ln}
    actors = {a["name"]: a for a in old_actors if a["name"] in used}
    actors.update({k: v for k, v in got["actors"].items() if k in used})
    return {**got, "shards": shards, "actors": actors}


def check(base: Path | None = None, out: Path | None = None, patches: Path | None = None, log=print, ground=None,
          found: list | None = None) -> int:
    """Every row a patch does not touch is the base's to the byte; every form id given once; every actor a row names
    is in actors.json; with `ground`, every landing marker above the ground (or the water) under it."""
    base, out = Path(base or BASE), Path(out or OUT)
    pats = rows(patches)
    faults = []
    replaced = set().union(*[_cells(r) for r in pats if r["op"] == "replace"] or [set()])
    swaps = [(r["from"], _cells(r)) for r in pats if r["op"] == "swap"]
    removes = [r for r in pats if r["op"] == "remove"]
    gone = None
    if any(r["op"] == "approach" for r in pats):
        from tools.newworld.ecology import approach
        gone = approach.hostile_gone(base)

    relabelled = [(r["kind"], r.get("base")) for r in pats if r["op"] == "relabel"]
    if any(r["op"] == "unhide" for r in pats):     # a small calm kind's rows may have moved to open ground
        from tools.newworld.ecology import seen
        relabelled += [(k, None) for k in seen.stands()]

    unlooked = set()
    if any(r["op"] == "relook" for r in pats):    # a placed person drawn from a failing look is re-drawn by the row
        from tools.newworld.ecology import looks
        unlooked = {a["src"] for a in json.loads((base / "actors.json").read_text())["actors"]
                    if a.get("kind", "").startswith("npc:") and a.get("hostile") and looks.bad(a["src"])}

    def touched(o: dict) -> bool:
        if "actor" in o and src_of(o["actor"]) in unlooked and str(o.get("kind", "")).startswith("npc:"):
            return True
        if tuple(o["cell"]) in replaced or (gone and gone(o)) or any(o.get("kind") == k and "actor" in o and (not b or src_of(o["actor"]) == b) for k, b in relabelled):
            return True
        return any(takes(r, o) for r in removes) or ("actor" in o and any(
            src_of(o["actor"]) == s and (w is None or tuple(o["cell"]) in w) for s, w in swaps))

    fids, names = set(), {a["name"] for a in json.loads((out / "actors.json").read_text())["actors"]}
    for f in _shard_files(base):
        g = out / f.relative_to(base)
        a = [ln for ln in f.read_text().splitlines() if ln and not touched(json.loads(ln))]
        b = [ln for ln in (g.read_text().splitlines() if g.exists() else []) if ln]
        b_keep = [ln for ln in b if ln in set(a)]
        if a != b_keep:
            faults.append(f"{f.relative_to(base)}: rows no patch touches differ from the base's")
        for ln in b:
            o = json.loads(ln)
            if o["fid"] in fids:
                faults.append(f"form id {o['fid']} given twice")
            fids.add(o["fid"])
            if "actor" in o and o["actor"] not in names:
                faults.append(f"{o['id']}: actor {o['actor']} not in actors.json")
            if ground and "actor" in o and "z" in o and o["z"] < float(ground(o["x"], o["y"])) - BODY:
                faults.append(f"{o['id']}: {o.get('kind')} at z {o['z']:.0f}, more than a body under the ground there")
    for g in sorted((out / "landing").glob("cy*.jsonl")) if not (base / "landing").exists() else []:
        for ln in g.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if o["fid"] in fids:
                    faults.append(f"form id {o['fid']} given twice")
                fids.add(o["fid"])
                if ground and o["z"] < max(float(ground(o["x"], o["y"])), 0.0) - 1:
                    faults.append(f"{o['id']}: landing marker at z {o['z']:.0f} under the ground there")
    if not pats:
        for f in sorted(p for p in base.rglob("*") if p.is_file()):
            g = out / f.relative_to(base)
            if not g.exists() or g.read_bytes() != f.read_bytes():
                faults.append(f"{f.relative_to(base)}: not the base's with no patch rows")
    from tools.newworld.ecology import approach, swarm
    faults += approach.faults(Path(out).parents[0])
    for r in pats:
        if r["op"] == "swarm":
            faults += swarm.faults(Path(out), r, Path(out).parents[0])
        if r["op"] == "unhide":
            from tools.newworld.ecology import seen
            faults += seen.faults(out, {a["name"]: a for a in json.loads((out / "actors.json").read_text())["actors"]})
        if r["op"] == "thicken":
            from tools.newworld.ecology import thicken
            acts = {a["name"]: a for a in json.loads((out / "actors.json").read_text())["actors"]}
            faults += thicken.shortfall(out, acts, Path(out).parents[0])
        if r["op"] == "foes":
            from tools.newworld.ecology import foes
            faults += foes.faults(Path(out), Path(out).parents[0])
    if found is not None:
        found += faults
    for x in faults[:300]:
        log(f"FAIL {x}")
    log(f"ecology patch check: {len(pats)} rows, {len(fids)} things: {'FAIL' if faults else 'PASS'}")
    return 1 if faults else 0


def adopt(log=print) -> None:
    """The ecology stage's fresh output (out/newworld/plugin/ecology) becomes the base: run only when the owner asks
    for the creatures to be placed again."""
    if BASE.exists():
        shutil.rmtree(BASE)
    BASE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(OUT, BASE)
    log(f"ecology base adopted: {BASE}")


def over_standing(pats: list[dict]) -> list[dict] | None:
    """In an edit: the rows no edit has laid yet, when each is of SINGLE. Such a row names its own things, so it
    is laid over what stands and nothing is shared out again. None outside an edit, or where a new row is of another op."""
    from tools.newworld import edited
    if edited.cells() is None:
        return None
    f = PLUGIN.parent / edited.LAID_CREATURES
    laid = {json.dumps(filled(json.loads(x)), sort_keys=True) for x in f.read_text().splitlines() if x.strip()} if f.exists() else set()
    new = [r for r in pats if json.dumps(r, sort_keys=True) not in laid]
    return new if new and all(r["op"] in SINGLE for r in new) else None


def rows_over(was: list[dict]) -> list[dict]:
    """This tree's rows that `was` (main's rows) lacks, when main's rows stand unchanged and each new one is a `remove`
    just before the first foes row, or a row of SINGLE after the last row (a `remove` there takes what the foes rows laid): none shares
    anything out, so its result is main's output with those rows laid over it. Anything else raises: it needs its lay."""
    now = rows()
    new = [r for r in now if r not in was]
    at = next((i for i, r in enumerate(was) if r["op"] == "foes"), len(was))
    tail = len(now) - next((i for i, r in enumerate(reversed(now)) if r in was), 0) if was else 0
    outs, last = [r for r in now[:tail] if r not in was], now[tail:]
    if (not new or now != was[:at] + outs + was[at:] + last or any(r["op"] != "remove" for r in outs)
            or any(r["op"] not in SINGLE for r in last)):
        raise SystemExit("ecology patch lane --over: the change is not new remove rows just before the first foes row "
                         "and new swap, place or remove rows after the last row: run the whole lane")
    return new


def _faults(eco: Path) -> dict:
    """The faults the placer's and the harvest's checks last wrote beside an output; each writes its first 500, so an
    output with more cannot be told apart from another and raises."""
    out = {}
    for k, f in (("placer", "check.json"), ("harvest", "harvest/check.json")):
        doc = json.loads((eco / f).read_text())
        if doc["fault_count"] > len(doc["faults"]):
            raise SystemExit(f"ecology patch lane --over: {k}: {doc['fault_count']} faults, more than its record holds")
        out[k] = doc["faults"]
    return out


def lay_over(eco: Path, new: list[dict], log=print) -> dict:
    """New rows of SINGLE laid on a standing output in place, every other line left to the byte. The ledger of form ids beside it (an
    edit's) takes the new things' ids."""
    was = {str(f.relative_to(eco)): f.read_text(encoding="utf-8").splitlines() for f in _shard_files(eco)}
    fids = FIDS if Path(eco) == OUT else Path(eco).parent / FIDS.name
    ids = json.loads((fids if fids.exists() else FIDS).read_text()) if fids.exists() or FIDS.exists() else {}
    got = patch(eco, new, log, ids=ids)
    idle = [r for r, n in zip(new, got["tally"]) if not n.get("removed") and not n.get("swapped") and not n.get("placed")]
    if idle:
        raise SystemExit("ecology patch: the row takes nothing: " + "; ".join(
            f"{r['op']} {r.get('from') or r['base']} in {r.get('cells', 'every cell')}" for r in idle))
    placed = {key_of(rel, o): o["fid"] for rel, ls in got["shards"].items() if "/" not in rel for ln in ls if '"id": "set/' in ln
              for o in [json.loads(ln)]}
    if placed.keys() - ids.keys() and not fids.is_symlink():
        fids.write_text(json.dumps({**ids, **placed}, sort_keys=True))
    for rel, lines in got["shards"].items():
        if lines != was.get(rel):
            (eco / rel).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    doc = json.loads((eco / "actors.json").read_text())
    order = [a["name"] for a in doc["actors"] if a["name"] in got["actors"]]
    stood = {a["name"]: a for a in doc["actors"]}
    doc["actors"] = [stood.get(k) or got["actors"][k] for k in order + sorted(set(got["actors"]) - set(order))]
    (eco / "actors.json").write_text(json.dumps(doc, indent=1))
    if (eco / "manifest.json").exists():
        h = hashlib.sha256()
        for f in sorted(eco.glob("cy*.jsonl")):
            h.update(f.read_bytes())
        man = json.loads((eco / "manifest.json").read_text())
        man.update(shard_sha256=h.hexdigest(), refs=sum(len(got["shards"][f.name]) for f in eco.glob("cy*.jsonl")),
                   patched=[*man.get("patched", []), *got["tally"]])
        (eco / "manifest.json").write_text(json.dumps(man, indent=1))
    log(f"ecology patch: {len(new)} rows laid over what stands: "
        f"{sum(n.get('swapped', 0) for n in got['tally'])} swapped, {sum(n.get('removed', 0) for n in got['tally'])} taken out, "
        f"{sum(n.get('placed', 0) for n in got['tally'])} placed")
    return {"rows": len(new), **{k: sum(n.get(k, 0) for n in got["tally"]) for k in ("swapped", "removed", "placed")}}


def main_rows() -> list[dict]:
    """The patch rows as origin/main has them."""
    import subprocess
    text = subprocess.run(["git", "-C", str(REPO), "show", f"origin/main:{PATCHES.relative_to(REPO)}"],
                          capture_output=True, text=True, check=True).stdout
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        return rows(Path(f.name))      # read as this tree's are: a row of the relief layer's cells filled in alike


def early_rows(now: list[dict], was: list[dict]) -> list[dict]:
    """The remove rows new to main that do not stand below every sharing row, just before the first foes row: above
    one, an animal fewer moves the shares of cells far off."""
    at = max((i for i, r in enumerate(now) if r["op"] not in ("foes", *SINGLE)), default=-1)
    return [r for r in now[:at] if r["op"] == "remove" and r not in was]


def idle_rows(now: list[dict], was: list[dict], tally: list[dict]) -> list[dict]:
    """The remove rows new to main that took nothing out: a wrong base, a wrong cell, or a thing already gone."""
    return [r for r, n in zip(now, tally) if r["op"] == "remove" and r not in was and not n.get("removed")]


def lane(scratch: Path, log=print, over: bool = False) -> int:
    """The patch stage and every check it runs (worldfile.py's ecology-patch: the patch, the placer's, the harvest's,
    the roster's), on this tree's rows, into a scratch plugin folder beside main's (each other entry a link to it), so
    a lane proves its rows pass the stage before they land; main's game files are untouched."""
    from tools.newworld.ecology import harvest, place, roster_check
    import subprocess
    common = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    main = Path(REPO, common.stdout.strip()).resolve().parent if common.returncode == 0 else None
    if main and not place.SHARDS.is_dir():   # the places a lane did not build stand as main's built them
        place.SHARDS = main / "out/places/shards"
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    for e in PLUGIN.iterdir():
        if e.name != "ecology":
            (scratch / e.name).symlink_to(e.resolve())
    land = any(r["op"] in ("landing", "swarm") for r in rows())
    ground = world_ground() if land else None
    if over:      # new rows of SINGLE alone: main's standing output with those rows over it, and every check, with no lay
        new = rows_over(main_rows())
        shutil.copytree((PLUGIN / "ecology").resolve(), scratch / "ecology")
        place.check(scratch), harvest.check(scratch)
        stood = _faults(scratch / "ecology")
        check(out=scratch / "ecology", ground=ground, log=lambda *_: None, found=stood.setdefault("patch", []))
        lay_over(scratch / "ecology", new, log)
    else:
        apply(out=scratch / "ecology", log=log, ground=ground)
        idle = idle_rows(rows(), main_rows(), json.loads((scratch / "ecology/manifest.json").read_text()).get("patched", []))
        for r in idle:
            log(f"FAIL the new row takes nothing out: remove {r['base']} in {r.get('cells', 'every cell')}")
        early = early_rows(rows(), main_rows())
        for r in early:
            log(f"FAIL the new remove row of {r['base']} moves other cells' animals where it stands: put it just before the "
                "first foes row")
    mine: list = []
    rc = {"patch": check(out=scratch / "ecology", log=log, ground=ground, found=mine),
          "placer": place.check(scratch), "harvest": harvest.check(scratch), "roster": roster_check.main([])}
    if not over:
        rc["rows"] = 1 if idle or early else 0
    if over:      # a fault main's output already has is main's: the change is judged by what it adds
        now = dict(_faults(scratch / "ecology"), patch=mine)
        for k in ("patch", "placer", "harvest"):
            more = [x for x in now[k] if x not in stood[k]]
            log(f"ecology patch lane: {k}: {len(now[k])} faults, {len(stood[k])} of them main's own, {len(more)} new")
            for x in more[:20]:
                log(f"FAIL {x}")
            rc[k] = 1 if more else 0
    log(f"ecology patch lane: {', '.join(f'{k} {"PASS" if v == 0 else "FAIL"}' for k, v in rc.items())} ({scratch})")
    return 1 if any(rc.values()) else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.patch")
    ap.add_argument("step", choices=("adopt", "plan", "apply", "check", "lane"))
    ap.add_argument("--scratch", help="lane: the folder the patched plugin is written to (default ~/.argonia/scratch/eco-lane)")
    ap.add_argument("--over", action="store_true", help="lane: the change is new remove rows just before the foes rows "
                    "and new swap, place or remove rows after the last: check main's standing output with those rows over it, laying nothing")
    a = ap.parse_args(argv)
    if a.step == "lane":
        return lane(Path(a.scratch or Path.home() / ".argonia/scratch/eco-lane"), over=a.over)
    if a.step == "adopt":
        adopt()
        return 0
    if a.step == "plan":
        pats = rows()
        if pats:
            patch(BASE, pats, ground=world_ground() if any(r["op"] in ("landing", "swarm") for r in pats) else None)
        else:
            print("ecology patch: no rows")
        return 0
    land = any(r["op"] in ("landing", "swarm") for r in rows())
    if a.step == "apply":
        apply(ground=world_ground() if land else None)
        return 0
    return check(ground=world_ground() if land else None)


if __name__ == "__main__":
    sys.exit(main())
