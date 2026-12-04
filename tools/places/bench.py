"""The bench: a places plugin made for looking only, and the live change of a running game (docs/design/agent-walks.md, Bench).

    python -m tools.places bench <place> [--room <space> ...] [--tree DIR]          build the bench plugin
    python -m tools.places bench <place> --live [--tree DIR]                     the edit file for the running game

Build: the named place is planned from DIR's place files (a place agent's worktree: DIR is its root, or its
newworld/places; read only, its form ids never written) with no check, its walking mesh the checked build's; every other place keeps the
checked build's plan (out/places/shards). With --room, when each named room already stands in the plan the game holds
(the last bench plan of the place, else the checked one) only those rooms and the exterior doors into them are planned
again and spliced into it; a room new to the plan, or a room whose splice cannot stand, plans the whole place (still
without navmesh). The plugin is written to out/places/bench/plugin/ArgoniaNWPlaces.esp with bench.json beside it,
`"bench": true`: places_deploy.sh refuses it and the machine's own start lays the checked plugin over it. The bench
plugin carries the checked build's walking mesh of the place, so its people walk as in the checked game; a place
with no checked walking mesh is refused a bench until it is built and checked.

Live: the difference between DIR's refs files and the files the running game's places were laid from (recorded with
the plan of the plugin it loaded in ~/.argonia/bench/loaded/, with every live batch applied since), as the hand
plugin's edit file (skse/ArgoniaHandState, `edits=1`): a moved, turned or rescaled ref put where the files say (its 3D
made again there), a deleted one switched off, an added one placed with its position, angles and scale, a swapped
base as the old one off and the new one placed; a record of a mod the game does not load is placed as the places
plugin's copy of it. Written to out/places/bench/live/hand-edit.txt. (The console cannot do this: `setpos` on a
placed static answers "cannot be moved", and `placeatme` sets neither angles nor scale.) What a live batch cannot show is
listed and left to a bench build: a new room or door pair, a light's or any record's own fields, land, navmesh,
people, a ref added live and changed again, a copied source ref put back as the source had it.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from tools.places import build as B

BENCH = B.OUT / "bench"
STATE = Path(os.environ.get("ARGONIA_BENCH_STATE") or Path.home() / ".argonia" / "bench")
TOL_POS, TOL_DEG, TOL_SCALE = 0.5, 0.05, 0.001


def places_root(tree: str | None) -> Path:
    if not tree:
        return B.PLACES
    t = Path(tree).resolve()
    return t / "newworld" / "places" if (t / "newworld" / "places").is_dir() else t


def tree_commit(root: Path) -> str:
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "?"


# ---- build ----------------------------------------------------------------------------------------------------------

def base_plan(pid: str, root: Path) -> Path | None:
    """The plan the game holds for this place: the last bench plan when this same tree made it (the bench folder is
    shared by every lane, so another tree's rows must never be spliced into this one's), else the checked build's."""
    mine = BENCH / "shards" / pid
    if (mine / "plan.json").exists() and (mine / "tree.txt").exists() and (mine / "tree.txt").read_text() == str(root):
        return mine / "plan.json"
    p = B.OUT / "shards" / pid / "plan.json"
    return p if p.exists() else None


def current_others(pid: str, plans: list[Path]) -> list[str]:
    """The other places' built plans laid beside the benched one: only those made against today's world file (a plan
    older than the world clears refs the world no longer holds where it said, and the plugin write refuses it)."""
    world = B.WORLD_ESM.stat().st_mtime if B.WORLD_ESM.exists() else 0
    out = []
    for p in plans:
        if p.parent.name == pid or not p.exists():
            continue
        if p.stat().st_mtime < world:
            print(f"bench: {p.parent.name} left out (its built plan is older than the world file)")
            continue
        out.append(str(p))
    return out


def plan_rooms(pid: str, pdir: Path, rooms: list[str], base: dict, out: Path) -> dict | None:
    """Plan only the named rooms and the exterior doors into them, spliced into `base`; None when they cannot be."""
    have = {I["space"] for I in base["interiors"]}
    if not set(rooms) <= have:
        return None
    full = B.read_place
    def reduced(d: Path) -> dict:
        P = full(d)
        ext = P["spaces"].get("exterior", {"space": {}, "refs": []})
        doors = [r for r in ext["refs"] if (r.get("door") or {}).get("to_space") in rooms]
        into = {(r.get("door") or {}).get("to_ref") for sid in rooms for r in P["spaces"].get(sid, {}).get("refs", [])}
        doors += [r for r in ext["refs"] if r.get("id") in into and r not in doors]
        P["spaces"] = {"exterior": {"space": ext["space"], "refs": doors},
                       **{s: P["spaces"][s] for s in rooms if s in P["spaces"]}}
        for k in ("people", "clear", "land", "paths", "walk", "paint"):
            P[k] = []
        return P
    B.read_place = reduced
    try:
        B.PROBLEMS.clear()
        fresh = B.plan_place(pid, pdir, out, True, plan_only=True)
    finally:
        B.read_place = full
    mine = [m for m in B.PROBLEMS if any(s in m for s in rooms)]
    for m in mine:
        print(f"{pid}: {m}")
    fresh = same_ids(fresh, base)
    door_fks = {r["fk"] for r in fresh["refs"] if r["space"] == "exterior"}
    keep = [r for r in base["refs"] if r["space"] not in rooms and r["fk"] not in door_fks]
    new = [r for r in fresh["refs"] if r["space"] in rooms or r["fk"] in door_fks]
    plan = dict(base)
    plan["refs"] = keep + new
    plan["interiors"] = [I for I in base["interiors"] if I["space"] not in rooms] + \
                        [I for I in fresh["interiors"] if I["space"] in rooms]
    held = {r["fk"] for r in plan["refs"]}
    st = dict(base.get("stock") or {})
    if isinstance(st.get("containers"), list):   # a container the room no longer holds keeps nothing
        st["containers"] = [c for c in st["containers"] if not isinstance(c, dict) or c.get("ref", c.get("fk")) in held
                            or c.get("ref", c.get("fk")) is None]
    plan["stock"] = st
    plan["notes"] = [f"bench: rooms {', '.join(rooms)} planned again and spliced"]
    return plan


def same_ids(fresh: dict, base: dict) -> dict:
    """The room plan's form ids made the base plan's: a ref or room the base holds keeps the base's id, and a key the
    place's form ids do not list yet (a bench never writes them) takes an id above every id of the base, so no two
    records of the spliced plan share one."""
    import re
    by_id = {r["id"]: r["fk"] for r in base["refs"] if r.get("id")}
    by_space = {I["space"]: I["fk"] for I in base["interiors"]}
    held = set(re.findall(r'"(ArgoniaNWPlaces\.esp:[0-9A-F]{6})"', json.dumps(base)))
    top = max((int(k.rsplit(":", 1)[1], 16) for k in held), default=0)
    m: dict[str, str] = {}
    for r in fresh["refs"]:
        if r.get("id") in by_id:
            m[r["fk"]] = by_id[r["id"]]
    for I in fresh["interiors"]:
        if I["space"] in by_space:
            m[I["fk"]] = by_space[I["space"]]
    taken = held | set(m.values())
    def fk(mt):
        k = mt.group(1)
        if k not in m:
            if k in taken:   # the same id given to another record by the base: a new one
                nonlocal top
                top += 1
                m[k] = f"{B.PLUGIN}:{top:06X}"
            else:
                m[k] = k
        return f'"{m[k]}"'
    return json.loads(re.sub(r'"(ArgoniaNWPlaces\.esp:[0-9A-F]{6})"', fk, json.dumps(fresh)))


def navm_rows(plan: dict) -> int:
    return len(((plan or {}).get("navmesh") or {}).get("navm") or [])


def with_checked_navmesh(pid: str, plan: dict, how: str, checked: Path | None = None) -> tuple[dict | None, str]:
    """The bench plan with the checked build's walking mesh of the place (out/places/shards/<pid>/plan.json), so people
    in a bench game walk as in the checked game. Refused (None) when the checked build has none to give but the place
    needs one: a bench where nobody can walk judges no one."""
    checked = B.OUT / "shards" / pid / "plan.json" if checked is None else checked
    try:
        nav = json.loads(checked.read_text()).get("navmesh") or {}
    except (OSError, ValueError):
        nav = {}
    if navm_rows({"navmesh": nav}):
        plan = {**plan, "navmesh": nav}
        return plan, how.replace("no navmesh", "the checked build's navmesh")
    print(f"bench: refused: {pid} has no checked walking mesh to lay ({checked}); build and check it first "
          f"(python -m tools.places refresh {pid}), then bench", file=sys.stderr)
    return None, how


def build(pid: str, rooms: list[str], tree: str | None) -> int:
    t0 = time.time()
    root = places_root(tree)
    pdir = root / pid
    if not (pdir / "place.json").exists():
        print(f"no place {pid} at {root}", file=sys.stderr)
        return 2
    B.build_tool()
    shard = BENCH / "shards" / pid
    shard.mkdir(parents=True, exist_ok=True)
    plan, how = None, "whole place, no navmesh"
    bp = base_plan(pid, root) if rooms else None
    if bp is not None:
        plan = plan_rooms(pid, pdir, rooms, json.loads(bp.read_text()), BENCH)
        if plan is not None:
            how = f"rooms {', '.join(rooms)} spliced into {bp.relative_to(B.ROOT) if bp.is_relative_to(B.ROOT) else bp}"
    if plan is None:
        B.PROBLEMS.clear()
        plan = B.plan_place(pid, pdir, BENCH, True, plan_only=True)
        for m in B.PROBLEMS:
            print(f"{pid}: {m}")
    t_plan = time.time() - t0
    plan, how = with_checked_navmesh(pid, plan, how)
    if plan is None:
        return 2
    nxt = shard / "plan.next.json"   # the plan the game will hold only once its plugin is written
    B.atomic_json(nxt, plan)
    from tools.places import variant
    others = current_others(pid, [B.OUT / "shards" / p / "plan.json" for p in variant.game_places(B.PLACES)])
    esp = BENCH / "plugin" / B.PLUGIN
    esp.parent.mkdir(parents=True, exist_ok=True)
    from tools.newworld.world import smithing
    B.atomic_json(esp.parent / "items.json", smithing.records())
    (esp.parent / "bench.json").unlink(missing_ok=True)   # the stamp is written only by the build that made the output
    t1 = time.time()
    B.tool("write", str(esp), str(B.WORLD_ESM), *sorted(others + [str(nxt)]))
    os.replace(nxt, shard / "plan.json")
    (shard / "tree.txt").write_text(str(root))
    stamp = {"bench": True, "place": pid, "rooms": rooms, "how": how, "tree": str(root), "commit": tree_commit(root),
             "esp_sha256": B.sha256(esp), "plan_s": round(t_plan, 1), "write_s": round(time.time() - t1, 1),
             "total_s": round(time.time() - t0, 1), "made": time.strftime("%Y-%m-%dT%H:%M:%S")}
    B.atomic_json(esp.parent / "bench.json", stamp)
    # every bench build is kept in one ledger by its plugin's hash, so a still stamped with it is known by the
    # commit it was built from long after the bench is rebuilt (tools/ingame/faults.py build_of)
    ledger_add({**stamp, "world_sha256": B.sha256(Path(B.WORLD_ESM))})
    print(json.dumps(stamp))
    return 0


def ledger() -> Path:
    return Path(os.environ.get("ARGONIA_BENCH_BUILDS", Path.home() / ".argonia" / "state" / "bench-builds.jsonl"))


def ledger_add(row: dict) -> bool:
    """Append one bench build to the ledger, under a lock; never rewrites it. A row of a plugin already there is not
    added twice. True when added."""
    import fcntl
    led = ledger()
    led.parent.mkdir(parents=True, exist_ok=True)
    with led.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        if any(json.loads(ln).get("esp_sha256") == row.get("esp_sha256") and json.loads(ln).get("place") == row.get("place")
               for ln in f.read().splitlines() if ln.strip()):
            return False
        f.seek(0, os.SEEK_END)
        f.write(json.dumps(row) + "\n")
        f.flush()
    return True


def ledger_from_log(log: Path, world: str | None = None) -> list[dict]:
    """Add the bench builds a job log printed (a build made before the ledger existed, or by a tree whose bench did not
    write it); world: the world file's sha256 its stills carry, when the log does not name it."""
    added = []
    for ln in log.read_text(errors="replace").splitlines():
        if not ln.startswith('{"bench": true'):
            continue
        row = json.loads(ln)
        row.setdefault("world_sha256", world)
        row["from_log"] = str(log)
        if ledger_add(row):
            added.append(row)
    return added


# ---- live -------------------------------------------------------------------------------------------------------------

def our_id(sid: str, row: dict) -> str:
    """The id the build gives a row of the place files (plan_spaces): a copied source ref's change row under its
    space and source ref unless it names its own id."""
    if sid != "exterior" and row.get("src") and row.get("id") in (None, row["src"]):
        return f"{sid}/{row['src']}"
    return row["id"]


def runtime_id(key: str, order: dict, copies: dict | None = None) -> str:
    """`Plugin.esp:XXXXXX` as the running game numbers it, from the load order the game read ({name: [index, light]});
    a record of a plugin the game does not load (an asset-only mod) by the copy of it the places plugin carries."""
    plugin, local = key.rsplit(":", 1)
    got = order.get(plugin.lower())
    if got is None and copies and key in copies:
        return runtime_id(copies[key], order)
    if got is None:
        raise KeyError(f"{key}: its plugin is not in the game's load order and the places plugin holds no copy of it")
    idx, light = got
    n = int(local, 16)
    return f"FE{idx:03X}{n & 0xFFF:03X}" if light else f"{idx:02X}{n & 0xFFFFFF:06X}"


def file_rows(pdir: Path) -> dict[str, dict]:
    """Every ref row of the place files by the id the build gives it, as the files say it (a copied ref's row only what
    it changes)."""
    out = {}
    for sid, S in B.read_place(pdir)["spaces"].items():
        for r in S["refs"]:
            out[our_id(sid, r)] = {"space": sid, **{k: r[k] for k in ("base", "pos", "rot", "scale", "removed", "flags",
                                                                       "disabled", "src", "door") if k in r}}
    return out


def plan_rows(plan: dict) -> dict[str, dict]:
    return {r["id"]: {"fk": r["fk"], "base": r.get("base"), "pos": [float(v) for v in r.get("pos") or [0, 0, 0]],
                      "rot": [float(v) for v in r.get("rot") or [0, 0, 0]], "scale": float(r.get("scale") or 1.0),
                      "disabled": bool(r.get("disabled")), "space": r["space"]} for r in plan["refs"] if r.get("id")}


def snapshot(pid: str, tree: str | None, plan_path: Path) -> int:
    """Record what the game now holds of the place: the plan of the plugin laid and the place files it was made from."""
    d = STATE / "loaded"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(plan_path, d / f"{pid}.plan.json")
    cp = plan_path.resolve().parents[2] / "plugin" / f"{B.PLUGIN}.copies.json"   # source record -> our copy of it
    B.atomic_json(d / "copies.json", {v: k for k, v in json.loads(cp.read_text()).items()} if cp.exists() else {})
    (d / f"{pid}.live.json").unlink(missing_ok=True)
    B.atomic_json(d / f"{pid}.files.json", file_rows(places_root(tree) / pid))
    print(f"bench: the game holds {pid} as {plan_path}")
    return 0


def resolved(row: dict, held: dict | None) -> dict:
    """A file row as the game would show it: its own fields over what the game holds of the ref."""
    base = held or {"base": None, "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "disabled": False}
    r = B.norm_ref(row) if not row.get("src") or row["space"] == "exterior" else row
    st = {"base": r.get("base", base["base"]), "pos": [float(v) for v in r.get("pos", base["pos"])],
          "rot": [float(v) for v in r.get("rot", base["rot"])], "scale": float(r.get("scale", base["scale"])),
          "disabled": B.is_disabled(r) if ("flags" in r or "disabled" in r or not r.get("src")) else base["disabled"]}
    return st


def diff(pid: str, pdir: Path) -> tuple[list[tuple], list[str], dict]:
    """(changes, what a live batch cannot show, the file rows the game will hold after the batch). A change is
    (kind, id, the ref as the game holds it, as the files now say)."""
    d = STATE / "loaded"
    if not (d / f"{pid}.plan.json").exists():
        raise SystemExit(f"no record of what the game holds of {pid}: bench_deploy.sh lays a plugin first")
    held = plan_rows(json.loads((d / f"{pid}.plan.json").read_text()))
    live = json.loads((d / f"{pid}.live.json").read_text()) if (d / f"{pid}.live.json").exists() else {}
    held.update(live)   # the game's state after every live batch since the plugin was laid
    was = json.loads((d / f"{pid}.files.json").read_text())
    now = file_rows(pdir)
    spaces = {v["space"] for v in held.values()}
    changes, cannot, after = [], [], dict(was)
    for oid in sorted(set(was) | set(now)):
        a, b = was.get(oid), now.get(oid)
        if a == b:
            continue
        sp = (b or a)["space"]
        if sp != "exterior" and sp not in spaces:
            cannot.append(f"{oid}: in {sp}, a room the game does not hold (a bench build)")
            continue
        g = held.get(oid)
        if g is not None and g.get("fk") is None:
            cannot.append(f"{oid}: added live and changed again (a bench build)")
            continue
        if b is None or b.get("removed"):
            if b is None and a.get("src") and sp != "exterior":
                cannot.append(f"{oid}: a copied source ref put back as the source had it (a bench build)")
                continue
            if g is not None and not g["disabled"]:
                changes.append(("disable", oid, g, None))
            after[oid] = b
            continue
        if b.get("door") != (a or {}).get("door") and b.get("door"):
            cannot.append(f"{oid}: a door's pairing (a bench build)")
            continue
        new = resolved(b, g)
        if g is None:
            if b.get("src") and sp != "exterior":
                after[oid] = b   # a source ref outside the kept room: the build leaves it out too
                continue
            changes.append(("add", oid, None, {**new, "fk": None, "space": sp}))
        elif new["base"] != g["base"]:
            changes.append(("swap", oid, g, {**new, "fk": None, "space": sp}))
        elif moved(g, new) or new["disabled"] != g["disabled"]:
            changes.append(("set", oid, g, {**g, **new}))
        after[oid] = b
    return changes, cannot, after


def moved(a: dict, b: dict) -> bool:
    return (any(abs(x - y) > TOL_POS for x, y in zip(a["pos"], b["pos"]))
            or any(abs(math.degrees(x - y)) > TOL_DEG for x, y in zip(a["rot"], b["rot"]))
            or abs(a["scale"] - b["scale"]) > TOL_SCALE)


def edit_lines(changes: list[tuple], order: dict, copies: dict | None = None) -> list[str]:
    """The edit file the hand plugin applies in the running game (skse/ArgoniaHandState: set, place, off, on)."""
    out: list[str] = []
    def at(st: dict) -> str:
        return " ".join(f"{v:.4f}" for v in [*st["pos"], *st["rot"], st["scale"]])
    for kind, oid, old, new in changes:
        if kind in ("disable", "swap") and old.get("fk"):
            out.append(f"off {runtime_id(old['fk'], order)}")
        if kind in ("add", "swap"):
            out.append(f"place {runtime_id(new['base'], order, copies)} {at(new)}")
        if kind == "set":
            rid = runtime_id(old["fk"], order)
            if new["disabled"]:
                out.append(f"off {rid}")
                continue
            out.append(f"set {rid} {at(new)}")
    return out


def live(pid: str, tree: str | None, apply: bool) -> int:
    t0 = time.time()
    pdir = places_root(tree) / pid
    order_p = STATE / "loadorder.json"
    if not order_p.exists():
        raise SystemExit(f"no load order of the game at {order_p}: bench_deploy.sh reads it")
    order = {k.lower(): v for k, v in json.loads(order_p.read_text()).items()}
    changes, cannot, after = diff(pid, pdir)
    cp = STATE / "loaded" / "copies.json"
    lines = edit_lines(changes, order, json.loads(cp.read_text()) if cp.exists() else {})
    out = BENCH / "live"
    out.mkdir(parents=True, exist_ok=True)
    if not apply:   # the batch is written once; --applied only records that it ran
        (out / "hand-edit.txt").write_bytes("".join(ln + "\r\n" for ln in lines).encode())
    else:   # the batch ran in the game: it now holds the files' rows, and each change's new state
        d = STATE / "loaded"
        lv = json.loads((d / f"{pid}.live.json").read_text()) if (d / f"{pid}.live.json").exists() else {}
        for kind, oid, old, new in changes:
            lv[oid] = new if kind != "disable" else {**old, "disabled": True}
        B.atomic_json(d / f"{pid}.live.json", lv)
        B.atomic_json(d / f"{pid}.files.json", {k: v for k, v in after.items() if v is not None})
    kinds: dict[str, int] = {}
    for k, *_ in changes:
        kinds[k] = kinds.get(k, 0) + 1
    print(json.dumps({"place": pid, "changes": kinds, "lines": len(lines), "cannot": cannot,
                      "file": str(out / "hand-edit.txt"), "s": round(time.time() - t0, 1)}))
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places bench")
    ap.add_argument("place")
    ap.add_argument("--room", action="append", default=[])
    ap.add_argument("--tree", help="the tree whose place files are benched (a place agent's worktree); default this one")
    ap.add_argument("--live", action="store_true", help="the console batch for the running game, not a plugin")
    ap.add_argument("--applied", action="store_true", help="with --live: record the batch as run in the game")
    ap.add_argument("--snapshot", metavar="PLAN", help="record that the game now holds this plan of the place")
    ap.add_argument("--ledger-from-log", metavar="LOG", help="add the bench builds this job log printed to the ledger")
    ap.add_argument("--world", help="with --ledger-from-log: the world file sha256 the build's stills carry")
    a = ap.parse_args(argv)
    if a.ledger_from_log:
        for r in ledger_from_log(Path(a.ledger_from_log), a.world):
            print(f"added {r['place']} {r['commit']} {r['esp_sha256'][:12]}")
        return 0
    if a.snapshot:
        return snapshot(a.place, a.tree, Path(a.snapshot))
    if a.live:
        return live(a.place, a.tree, a.applied)
    return build(a.place, a.room, a.tree)
