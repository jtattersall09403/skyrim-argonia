"""An edit of the built world: the one way anything built changes (the skill world-build).

    tools/newworld/edit.sh state                                   # what is built, what the files written out owe
    tools/newworld/edit.sh <kind> --why "..." --cells 12,30 13,30 [--place <id>] [--road <id>] [--also LAYER] [--not LAYER] [--trial]
    tools/newworld/edit.sh undo                                    # the open edit taken back whole
    tools/newworld/edit.sh finish                                  # an edit whose writing went red, written again once mended
    tools/newworld/edit.sh write | check | fetch | settled | small
    tools/newworld/edit.sh faults [LAYER ...]                      # the faults standing before any edit, written down

Kinds (KINDS) and what follows from each where it is made: `ground`, `hills`, `road`, `plants`, `thing`, `creatures`,
`signpost`, `cache`, `dressing`, `mist`, `paint`, `mesh`. First change the source the thing is made from (a row of
newworld/sources/..., named in the skill), then run the edit over the cells it lies in.

What an edit does: it copies the layers it touches as they stand; runs each layer's tool over the edit's cells or roads; puts
every unit outside them back, byte for byte (built.keep_outside); runs the layers' checks; records the layers as they now
are, with a line in newworld/sources/world_edits.jsonl; then writes the game's files (worldfile.write). A red layer puts
everything back as it was. `--trial` says what would change and puts everything back.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from tools.newworld import built
from tools.newworld import worldfile as W

LEDGER = "newworld/sources/world_edits.jsonl"
MESH = ("navmesh",)
OVER_GROUND = ("ground-patch", "relief-paint", "road-paint", "mist", *MESH)
KINDS = {
    "road": ("road-lines", "road-levels", "ground-patch", "flora-patch", "relief-paint", "road-pieces", "road-kit", "edits", "road-verge",
             "road-paint", "signposts", *MESH),
    "ground": OVER_GROUND,
    "hills": ("relief-layer", *OVER_GROUND),
    "plants": ("flora-patch", "edits", *MESH),
    "thing": ("edits", *MESH),
    "creatures": ("ecology-patch",),
    "signpost": ("signposts", *MESH),
    "cache": ("caches", *MESH),
    "dressing": ("dressing",),
    "mist": ("mist",),
    "paint": ("relief-paint", "road-paint"),
    "mesh": MESH,
}
# what stands on the ground beside the layers a change of ground lays: nothing of it is made again, each thing rides with its spot
STANDS_ON_GROUND = ("flora-patch", "edits", "signposts", "caches", "road-verge", "dressing", "ecology-patch")
KIT_ROAD = ("road-levels", "road-kit", "road-verge")     # the Imperial main roads' own steps (tools/newworld/roadkit.py)
NEEDS_ROADS = ("road-lines", "road-levels", "road-kit", "road-verge")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def road_cells(road: str, tree: W.Tree) -> set:
    """The cells a road's line crosses, and those its laid pieces stand in now."""
    got, line = set(), sorted((v for v in _jsonl(tree.db / "road_vertex.jsonl") if str(v["road_id"]) == road), key=lambda v: v["seq"])
    for a, b in zip(line, line[1:] or line):
        n = max(int(max(abs(a["world_x"] - b["world_x"]), abs(a["world_y"] - b["world_y"])) // 512), 1)
        got |= {(int((a["world_x"] + (b["world_x"] - a["world_x"]) * i / n) // built.UNITS),
                 int((a["world_y"] + (b["world_y"] - a["world_y"]) * i / n) // built.UNITS)) for i in range(n + 1)}
    from tools.newworld import road_move
    was = road_move.densify(road_move.standing(tree.out / "newworld").get(road), 512.0)      # where it stands, before it moves
    got |= {(int(x // built.UNITS), int(y // built.UNITS)) for x, y in was}
    for d in ("roads", "roadkit", "roadverge"):
        for f in (tree.out / "newworld/plugin/refs" / d).glob("cy*.jsonl"):
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln and built._road_of(ln) == road:
                    got.add(tuple(int(v) for v in built.cell_of(ln).split(",")))
    if not got:
        raise SystemExit(f"no road {road!r}: neither in the road table nor laid")
    return got


def place_cells(place: str, tree: W.Tree) -> set:
    from tools.newworld.world import place_ground
    v = place_ground.under(tree.repo / "newworld/places" / place)
    if not v:
        raise SystemExit(f"no built place {place!r}")
    return {(a // 32, b // 32) for a, b in v}


def area_of(cells, place, roads, tree: W.Tree) -> built.Area:
    a = built.Area(roads=set(map(str, roads or ())))
    for c in cells or ():
        m = re.fullmatch(r"(-?\d+),(-?\d+)(?::(-?\d+),(-?\d+))?", c.strip())
        if not m:
            raise SystemExit(f"a cell is x,y and a block x0,y0:x1,y1: {c!r}")
        x0, y0, x1, y1 = int(m[1]), int(m[2]), int(m[3] or m[1]), int(m[4] or m[2])
        a.cells |= {(x, y) for x in range(min(x0, x1), max(x0, x1) + 1) for y in range(min(y0, y1), max(y0, y1) + 1)}
    for p in place or ():
        a.cells |= place_cells(p, tree)
    for r in a.roads:
        a.cells |= road_cells(r, tree)
    return a


class Edit:
    """One edit in hand: its area, its layers, the copy of them as they were."""
    def __init__(self, tree: W.Tree, doc: dict):
        self.tree, self.doc = tree, doc
        self.out = tree.out / "newworld"
        self.dir = self.out / built.RECORDS
        self.before = self.dir / "before"
        self.file = self.dir / "open.json"
        self.area = built.Area({tuple(c) for c in doc["cells"]}, set(doc["roads"]))
        self.changed: dict = {}
        self.layers = list(dict.fromkeys([*doc["layers"], *doc.get("carried", [])]))
        self.ground = None                  # the land's heights before the edit, while things may ride with it

    def open(self) -> None:
        shutil.rmtree(self.before, ignore_errors=True)
        if self.doc.get("carried"):
            from tools.newworld.world import place_ground
            self.ground = place_ground.heights(self.out) * place_ground.STEP
        for n in self.layers:
            built.copy_before(n, self.out, self.before, self.area)
            shutil.copy2(built.record_path(n, self.out), self.before / f"{n}.record.json")
        for f in (built.PIN, LEDGER):
            if (self.tree.repo / f).exists():
                shutil.copy2(self.tree.repo / f, self.before / Path(f).name)
        # last, and whole or not at all: an edit is open only once what it may change is copied
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.doc))
        tmp.replace(self.file)

    def settle(self, name: str) -> str:
        """After a layer's tool: everything outside the edit put back; what the edit changed, counted."""
        about = self.about(name)
        if about is not None:
            built.keep_things(name, self.out, self.stood_at(name), self.area, about)
            back = {}
        else:
            back = built.keep_outside(name, self.out, self.before, self.area)
        m = built.moved(built.read(name, self.out), built.units(name, self.out))
        self.changed[name] = {k: len(v) for k, v in m.items() if v != ["the file"]}
        things = built.things_changed(name, self.out, self.before)
        if things:
            self.changed[name]["things"] = things
        if name == "ground-patch" and self.ground is not None:
            from tools.newworld.world import place_ground
            now, g = place_ground.heights(self.out) * place_ground.STEP, built.grid(self.out)
            for n in self.doc["carried"]:
                k = built.carry(n, self.out, self.area, self.ground, now, g)
                if n in self.doc["layers"]:              # its own tool runs later: what stands now is what its neighbours stay as
                    for p in built.LAYERS[n].parts:
                        shutil.copytree(self.out / p.path, self.dir / "carried" / n / p.path, dirs_exist_ok=True)
                self.changed[n] = {"things carried with the ground": k} if k else {}
            self.ground = None
        return f"changed: {self.changed[name] or 'nothing'}; everything outside it as built" + (" (put back)" if back else "")

    def stood_at(self, name: str) -> Path:
        c = self.dir / "carried" / name
        return c if c.is_dir() else self.before / name

    def about(self, name: str):
        """Which things of the plants' final layer the edit is about, as a test of a row; None where it is about whole cells. A
        `thing` edit: the things its new rows speak of. A `road` edit: those the road took up, cleared, laid or gave back."""
        if name == "ecology-patch" and self.doc["kind"] == "creatures":
            return self.about_creatures()
        if name != "edits" or self.doc["kind"] not in ("thing", "road"):
            return None
        if self.doc["kind"] == "road":
            def rows(root: Path) -> dict:
                return {o["id"]: {k: v for k, v in o.items() if k not in ("z", "pos")} for f in (root / "plugin/patch/flora").glob("cy*.jsonl")
                        for ln in f.read_text(encoding="utf-8").splitlines() if ln for o in [json.loads(ln)]}
            a, b = rows(self.before / "flora-patch"), rows(self.out)
            ids = {i for i in a.keys() | b.keys() if a.get(i) != b.get(i)}
            for root in (self.before / "road-pieces", self.out):
                f = root / "plugin/refs/roads/clear.json"
                for r, held in (json.loads(f.read_text())["roads"] if f.exists() else {}).items():
                    ids |= set(held) if r in self.area.roads else set()
            return lambda o: o["id"] in ids
        fresh = new_rows(self.tree)
        ids, bases = {r["id"] for r in fresh if r.get("id")}, {r["base"] for r in fresh if r["op"] in ("seat", "drop")}
        fams = {r["family"] for r in fresh if r["op"] == "water"}
        dbs = {b["id"] for b in _jsonl(self.tree.db / "flora_base.jsonl") if b.get("flora_family_id") in fams} if fams else set()
        rec = json.loads((self.out / "plugin/refs/flora/edits.json").read_text()) if (self.out / "plugin/refs/flora/edits.json").exists() else {}
        for r in rec.get("rows", []):                    # a row whose thing the rules gave another identity
            m = re.search(r"re-anchored to ([^,]+),", str(r.get("detail") or ""))
            if m and r.get("id") in ids:
                ids.add(m[1])
        return lambda o: o["id"] in ids or (o["base"] in bases or o.get("db") in dbs) and self.area.holds("{},{}".format(*o["cell"]))

    def about_creatures(self):
        """The creatures the new rows swap, take out or place, with a spawner's landing markers; None where a row is about whole cells or
        the way creatures are shared out over them."""
        fresh = new_creature_rows(self.tree)
        if not fresh or any(r["op"] not in ("swap", "remove", "place") for r in fresh):
            return None
        mine = tuple(f"set/{r['id']}/" for r in fresh if r["op"] == "place")
        srcs = {s for r in fresh if r["op"] != "place" for s in (r.get("from"), r.get("to"), r.get("base")) if s}

        def hit(o: dict) -> bool:
            if mine and o["id"].startswith(mine):
                return True
            a = o.get("actor") or o.get("base") or ""
            return any(a == s or a.startswith((s + "@", s + "~")) for s in srcs)
        spawners = {o["id"] for p in built.LAYERS["ecology-patch"].parts for f in (self.before / "ecology-patch" / p.path).glob("cy*.jsonl")
                    for ln in f.read_text(encoding="utf-8").splitlines() if ln for o in [json.loads(ln)] if hit(o)}
        return lambda o: self.area.holds("{},{}".format(*o["cell"])) and (hit(o) or o["id"].split("/landing/")[0] in spawners)

    def stood(self, argv: tuple, tail: list[str]) -> str | None:
        """Where every fault a red check names stood before this edit, a line saying so: an edit answers for its own. A check that
        names just as many as it ever prints may have more: there its totals have to be the same."""
        known = json.loads((self.dir / "faults.json").read_text()) if (self.dir / "faults.json").exists() else {}
        held, now = known.get(json.dumps(list(argv))) or {"faults": [], "totals": []}, built.fault_lines(tail)
        same = set(now) <= set(held["faults"]) and (len(now) not in (20, 300) or built.totals(tail) == held["totals"])
        return f"{len(now)} faults named, all of them there before this edit" if now and same else None

    def undo(self) -> None:
        for n in self.layers:
            built.put_back(n, self.out, self.before, self.area)
            shutil.copy2(self.before / f"{n}.record.json", built.record_path(n, self.out))
        for f in (built.PIN, LEDGER):
            src = self.before / Path(f).name
            if src.exists():
                shutil.copy2(src, self.tree.repo / f)
        self.derive()
        self.close()

    def derive(self) -> None:
        """The heights every reader takes from the ground as it now stands (worked out from it, never built)."""
        if {"relief-layer", "ground-patch"} & set(self.doc["layers"]) and self.tree.stages is W.STAGES:
            from tools.newworld.world import relief_derive
            relief_derive.derive(self.out)

    def close(self) -> None:
        self.file.unlink(missing_ok=True)
        shutil.rmtree(self.before, ignore_errors=True)
        shutil.rmtree(self.dir / "carried", ignore_errors=True)

    def accept(self) -> None:
        if self.doc["kind"] == "creatures":
            with open(self.out / built.LAID_CREATURES, "a", encoding="utf-8") as f:
                f.write("".join(json.dumps(r) + "\n" for r in new_creature_rows(self.tree)))
        if self.doc["kind"] == "thing":
            laid = self.out / built.LAID_EDITS
            with open(laid, "a", encoding="utf-8") as f:
                f.write("".join(json.dumps(r) + "\n" for r in new_rows(self.tree)))
        for n in self.layers:
            built.write(n, self.out, built.units(n, self.out), self.doc["id"])
        built.write_pin(self.tree.repo, self.out, self.layers, self.doc["id"])
        row = {**{k: self.doc[k] for k in ("id", "kind", "why", "layers", "roads")}, "cells": sorted(map(list, self.area.cells)),
               "changed": self.changed}
        with open(self.tree.repo / LEDGER, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, separators=(",", ":")) + "\n")


def new_rows(tree: W.Tree) -> list[dict]:
    """The rows of single things (placed_edits.jsonl) that no edit has laid yet."""
    laid = {json.dumps(r, sort_keys=True) for r in _jsonl(tree.out / "newworld" / built.LAID_EDITS)}
    return [r for r in _jsonl(tree.repo / W.EDITS_FILE) if json.dumps(r, sort_keys=True) not in laid]


def new_creature_rows(tree: W.Tree) -> list[dict]:
    """The rows of creatures (ecology_patches.jsonl) that no edit has laid yet."""
    laid = {json.dumps(r, sort_keys=True) for r in _jsonl(tree.out / "newworld" / built.LAID_CREATURES)}
    return [r for r in _jsonl(tree.repo / W.ECOLOGY_PATCHES) if json.dumps(r, sort_keys=True) not in laid]


def cells_of_rows(rows: list[dict]) -> set:
    """The cells the new rows' things stand in, before and after."""
    from tools.newworld.place import edits as P
    got = set()
    for r in rows:
        if r.get("id"):
            got.add(tuple(P.id_cell(r["id"])))
        for q in (r.get("origin"), (r.get("to") or {}).get("pos")):
            if q:
                got.add((int(q[0] // built.UNITS), int(q[1] // built.UNITS)))
    return got


def opened(tree: W.Tree) -> Edit | None:
    p = tree.out / "newworld" / built.RECORDS / "open.json"
    return Edit(tree, json.loads(p.read_text())) if p.exists() else None


def refuse(*why) -> int:
    print("refused: " + " ".join(map(str, why)), file=sys.stderr)
    return 2


def layers_of(kind: str, area: built.Area, also=(), without=()) -> list[str]:
    names = [n for n in dict.fromkeys((*KINDS[kind], *also)) if n not in without]
    if not area.roads:
        names = [n for n in names if n not in NEEDS_ROADS]
    return [n for n in W.order(W.STAGES) if n in names]


def kit_roads(tree: W.Tree, roads) -> set:
    """Of these roads, those the city kit's roadway lays, or has laid."""
    b = {str(r["road_id"]): r for r in _jsonl(tree.repo / "newworld/sources/roads/builders.jsonl")}
    return {r for r in roads if b.get(r, {}).get("builder") == "imperial" and b[r].get("class") == "main"
            or (tree.out / "newworld/roadkit" / r / "done.json").exists()}


def make(tree: W.Tree, kind: str, why: str, area: built.Area, also=(), without=(), trial: bool = False, writes: bool = True) -> int:
    if not why.strip():
        return refuse("an edit says why it is made and who asked for it (--why)")
    if not area.cells:
        return refuse("an edit names its cells, its place or its road")
    if opened(tree):
        return refuse(f"an edit is open ({opened(tree).doc['id']}): tools/newworld/edit.sh finish, or undo")
    if W.not_the_writer(tree):
        return refuse(f"this is {W.not_the_writer(tree)}; the main tree is the one writer of out/")
    unknown = [n for n in (*also, *without) if n not in built.LAYERS]
    if unknown:
        return refuse(f"no built layer {', '.join(unknown)}: {', '.join(built.LAYERS)}")
    layers = [n for n in layers_of(kind, area, also, without) if n in tree.by_name]
    if area.roads and not kit_roads(tree, area.roads):
        layers = [n for n in layers if n not in KIT_ROAD]
    held = W.take_lock(tree.state / "run.pid")
    if held:
        return refuse(held)
    own = ("flora-patch", "edits") if kind == "road" else ()       # carried first, then worked on by the road's own steps
    carried = [n for n in STANDS_ON_GROUND if n in tree.by_name and (n not in layers or n in own) and n not in without] if "ground-patch" in layers else []
    lines = {}
    if "road-lines" in layers:
        from tools.newworld import road_move
        lines = road_move.moved_lines(tree.out / "newworld", tree.db, area.roads)
    e = Edit(tree, {"carried": carried, "lines": lines, "id": f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{kind}", "kind": kind, "why": why.strip(), "layers": layers,
                    "cells": sorted(map(list, area.cells)), "roads": sorted(area.roads)})
    print(f"edit {e.doc['id']}: {len(area.cells)} cells" + (f", roads {', '.join(e.doc['roads'])}" if area.roads else "") + f"; {', '.join(layers)}")
    done = {}
    if W.trial(tree):                        # a trial's road models stay in the trial, never in the folder every tree ships from
        os.environ["ARGONIA_ROADS_DERIVED"] = str(tree.out / "derived/argonia-roads")

    def ended(*_):
        raise SystemExit("stopped from outside")
    was = signal.signal(signal.SIGTERM, ended) if threading.current_thread() is threading.main_thread() else None
    try:
        with W.admitted(tree, max(tree.by_name[n].gb for n in layers), "write"):
            bad = built.check(e.out, tree.repo, e.layers)      # held first: nothing else writes between this and the copy
            if bad:
                return refuse("the world is not as built, so no edit starts from it")
            e.open()
            tree.edit, tree.fresh = e, True
            runs = W.Run(tree, layers, max(W.mem_available_gb() - W.RESERVE_GB, 1.0))
            try:
                done = runs.go(tuple(layers))
            except BaseException:
                runs.stop()                 # its tools end before anything is put back
                raise
            finally:
                tree.edit = None
            red = [n for n in layers if done.get(n, {}).get("result") != "green"]
            for n in e.layers:
                print(f"  {n}: {e.changed.get(n) or 'nothing changed'}")
            if red or trial:
                e.undo()
                print("everything is back as it was" + (f": {', '.join(red)} red" if red else " (a trial)"))
                return 1 if red else 0
            e.accept()
    except BaseException:
        if e.file.exists():
            e.undo()
            print("stopped: everything is back as it was", file=sys.stderr)
        raise
    finally:
        if was is not None:
            signal.signal(signal.SIGTERM, was)
        (tree.state / "run.pid").unlink(missing_ok=True)
    return finish(tree) if writes else 0


def finish(tree: W.Tree) -> int:
    e = opened(tree)
    if not e:
        return refuse("no edit is open")
    rc = W.write(tree)
    if rc:
        print(f"the edit {e.doc['id']} is laid and recorded, and the game's files are not written: mend what is red, then "
              "tools/newworld/edit.sh finish; or tools/newworld/edit.sh undo", file=sys.stderr)
        return rc
    e.close()
    print(f"edit {e.doc['id']}: done")
    return 0


def undo(tree: W.Tree) -> int:
    e = opened(tree)
    if not e:
        return refuse("no edit is open")
    if W.not_the_writer(tree):
        return refuse(f"this is {W.not_the_writer(tree)}")
    held = W.take_lock(tree.state / "run.pid")
    if held:
        return refuse(held)
    try:
        with W.admitted(tree, 1.0, "write"):
            e.undo()
    finally:
        (tree.state / "run.pid").unlink(missing_ok=True)
    print(f"edit {e.doc['id']} taken back; the game's files are written from what is built: tools/newworld/edit.sh write")
    return W.write(tree)


def standing_faults(tree: W.Tree, names=(), log=print) -> int:
    """Each built layer's checks run on the world as built, and the faults they name written down (`built/faults.json`): an
    edit's check is red only for a fault not among them. Only a layer's new checks, or a mended fault, ask for this again."""
    f = tree.out / "newworld" / built.RECORDS / "faults.json"
    got = json.loads(f.read_text()) if f.exists() else {}
    for s in tree.stages:
        for argv in s.checks if s.built and (not names or s.name in names) else ():
            r = subprocess.run([tree.py if a == W.PY else a for a in argv], cwd=tree.repo, env=W._env(), capture_output=True, text=True)
            said = (r.stdout + r.stderr).splitlines() if r.returncode else []
            lines = built.fault_lines(said)
            got[json.dumps(list(argv))] = {"faults": sorted(set(lines)), "totals": built.totals(said)}
            log(f"{s.name}: {' '.join(argv[2:5])}: {'green' if not r.returncode else f'{len(lines)} faults stand'}", flush=True)
            f.write_text(json.dumps(got, indent=1))
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] and argv[0] in ("state", "write", "preflight", "settled", "restore-copy", "pin-base"):
        if argv[0] == "write" and opened(W.Tree()):
            return refuse("an edit is open: tools/newworld/edit.sh finish, or undo")
        return W.main(argv)
    if argv[:1] and argv[0] in ("check", "accept", "fetch", "store"):
        return built.main(argv)
    if argv[:1] == ["faults"]:
        return standing_faults(W.Tree(), argv[1:])
    if argv == ["undo"]:
        return undo(W.Tree())
    if argv == ["finish"]:
        return finish(W.Tree())
    ap = argparse.ArgumentParser(prog="tools/newworld/edit.sh", description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=sorted(KINDS))
    ap.add_argument("--why", required=True, help="what the edit is for, and who asked for it")
    ap.add_argument("--cells", nargs="+", default=[], help="x,y or a block x0,y0:x1,y1")
    ap.add_argument("--place", action="append", default=[], help="the cells a built place stands on")
    ap.add_argument("--road", action="append", default=[], help="a road's cells, and its own pieces alone")
    ap.add_argument("--also", action="append", default=[], help="a further layer the edit reaches")
    ap.add_argument("--not", dest="without", action="append", default=[], help="a layer the edit leaves alone")
    ap.add_argument("--trial", action="store_true", help="say what would change, then put everything back")
    a = ap.parse_args([" " + x if re.match(r"-\d", x) else x for x in argv])      # a cell west or south of the origin is no option
    tree = W.Tree()
    if a.kind == "thing" and not (a.cells or a.place):
        a.cells = [f"{x},{y}" for x, y in sorted(cells_of_rows(new_rows(tree)))]
        if not a.cells:
            return refuse("no new row of newworld/sources/placed_edits.jsonl names a thing: python3 -m tools.newworld.place edit ...")
    return make(tree, a.kind, a.why, area_of(a.cells, a.place, a.road, tree), a.also, a.without, a.trial)


if __name__ == "__main__":
    sys.exit(main())
