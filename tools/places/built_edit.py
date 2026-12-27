"""A change of a place's files made into what is built of it, and of nothing else (python -m tools.places built edit).

What the change does is what the place's files say now against what they said when they were built: both are read by the same
code on the same day, the files as they were from a copy of the tree beside this one, and a thing alike in both keeps what is
built of it, whatever today's code, a table of all places or the world would now make of it. A thing that differs is taken
as it is now. From the things that differ follow the walking meshes that are made again (their rooms, their cells) and the
squares that are joined again; the cells beside them are joined to them edge for edge.

`take` moves the records: the place's, and a neighbour's where a cell of it was reached (one ground and one mesh a cell)."""
from __future__ import annotations

import json
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

from tools.places import build as B, built as T, outdoor

OURS = re.compile(rf"{re.escape(B.PLUGIN)}:[0-9A-F]{{6}}")
GEOMETRY = ("base", "kind", "pos", "rot", "scale", "disabled", "primitive", "cell")     # what of a thing a walker or a wall meets


# ---- the place as it was --------------------------------------------------------------------------------------------

def _link_but(src: Path, dst: Path, own: set[str]) -> None:
    """`dst` a folder of links to everything in `src` but what is `own`."""
    dst.mkdir(parents=True, exist_ok=True)
    for e in src.iterdir():
        if e.name not in own:
            (dst / e.name).symlink_to(e)


def without_the_new(db: Path, lines: dict[str, str], pid: str) -> dict[str, list[str]]:
    """{table: its rows} of each table that tells of somebody the place did not have yet (a note, a tie, a sheet), without those rows: `lines` are the
    place's rows of the tables as they were, and a row about a person who is in no table is a broken database."""
    if "person.jsonl" not in lines:
        return {}
    word = re.compile(rf'"{re.escape(pid)}[".]')
    then, now_ = ({json.loads(ln)["id"] for ln in text.splitlines() if word.search(ln)} for text in (lines["person.jsonl"], (db / "person.jsonl").read_text(encoding="utf-8")))
    out = {}
    for f in db.glob("*.jsonl") if now_ - then else ():
        rows = f.read_text(encoding="utf-8").splitlines() if f.name not in lines else []
        rest = [ln for ln in rows if not any(f'"{i}"' in ln for i in now_ - then)]
        if len(rest) < len(rows):
            out[f.name] = rest
    return out


def tree_as_it_was(pid: str, rec: dict, places: Path, at: Path) -> Path:
    """A copy of this tree at `at` that holds the place's files as they were when they were built, everything else as it is:
    its tools are this tree's own files (hard links), the rest is linked."""
    root, nw = B.ROOT, Path(places).parent
    files = T.files_of(rec)
    _link_but(root, at, {".git", "tools", "newworld", "out", ".claude"})
    git = root / ".git"
    (at / ".git").write_text(git.read_text() if git.is_file() else f"gitdir: {git}/worktrees/as-it-was\n")
    subprocess.run(["cp", "-al", str(root / "tools"), str(at / "tools")], check=True)
    _link_but(nw, at / "newworld", {"places", "sources", "story"})
    _link_but(Path(places), at / "newworld/places", {pid, "formid_blocks.json"})
    shutil.copyfile(Path(places) / "formid_blocks.json", at / "newworld/places/formid_blocks.json")
    pdir = at / "newworld/places" / pid
    for p in (Path(places) / pid).rglob("*"):          # what the build does not read, and the form ids, as they are
        rel = str(p.relative_to(Path(places) / pid))
        if p.is_file() and not B.built_name(rel):
            (pdir / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, pdir / rel)
    for rel, text in files.items():
        if not rel.startswith("@"):
            (pdir / rel).parent.mkdir(parents=True, exist_ok=True)
            (pdir / rel).write_bytes(text)
    src = nw / "sources"
    if src.is_dir():
        _link_but(src, at / "newworld/sources", {"people", "own"})
    if (src / "people").is_dir():
        _link_but(src / "people", at / "newworld/sources/people", {f"{pid}.json"})
    if "@people" in files:
        (at / "newworld/sources/people").mkdir(parents=True, exist_ok=True)
        (at / "newworld/sources/people" / f"{pid}.json").write_bytes(files["@people"])
    if (src / "own").is_dir():
        _link_but(src / "own", at / "newworld/sources/own", {"kit_statics"})
        from tools.places import kit_table
        was, now_ = json.loads(files.get("@pieces") or b"{}"), kit_table.read(src / "own/kit_statics") if (src / "own/kit_statics").exists() else {}
        kit_table.write({**now_, **was}, at / "newworld/sources/own/kit_statics")
    story = nw / "story"
    if story.is_dir():
        _link_but(story, at / "newworld/story", {"data", "scenes"})
        if (story / "data").is_dir():
            _link_but(story / "data", at / "newworld/story/data", {"db"})
        lines, same = {}, T.sha(T.own_files(pid, places).get("@stock", b"")) == rec["files"].get("@stock", T.sha(b""))
        if (story / "data/db").is_dir():
            if not same:
                lines = {k.removeprefix("db/"): T.get(d).decode() for k, d in rec["beside"].items() if k.startswith("db/")}
            fewer = without_the_new(story / "data/db", lines, pid)
            _link_but(story / "data/db", at / "newworld/story/data/db", {*lines, *fewer})
            for name, rest in fewer.items():
                (at / "newworld/story/data/db" / name).write_text("\n".join(rest) + "\n", encoding="utf-8")
        word = re.compile(rf'"{re.escape(pid)}[".]')
        for name, mine in lines.items():
            others = [ln for ln in (story / "data/db" / name).read_text(encoding="utf-8").splitlines() if not word.search(ln)]
            (at / "newworld/story/data/db" / name).write_text("\n".join([*others, *mine.splitlines()]) + "\n", encoding="utf-8")
        if (story / "scenes").is_dir():
            _link_but(story / "scenes", at / "newworld/story/scenes", {f"{pid}.yaml"})
        if "@scenes" in files:
            (at / "newworld/story/scenes").mkdir(parents=True, exist_ok=True)
            (at / "newworld/story/scenes" / f"{pid}.yaml").write_text(json.dumps({"scenes": [
                {"id": g["scene"], "outcome": {"effects": [{"stock": g["who"], "item": g["item"], "count": g["count"], "now": g["now"]}]}}
                for g in json.loads(files["@scenes"])]}))
    return at


def as_it_was(pid: str, rec: dict, places: Path) -> dict:
    """{plan, rooms, ids, problems} of the place's files as they were, by today's code."""
    (B.OUT / "tmp").mkdir(parents=True, exist_ok=True)
    at = Path(tempfile.mkdtemp(prefix=f"was.{pid}.", dir=B.OUT / "tmp"))
    try:
        root = tree_as_it_was(pid, rec, places, at / "tree")
        got = at / "was.pkl"
        r = subprocess.run([sys.executable, "-m", "tools.places.built_edit", pid, str(got)], cwd=root,
                           env={**os.environ, "ARGONIA_TREE": str(B.ROOT), "PYTHONPATH": str(root)}, capture_output=True, text=True)
        if r.returncode or not got.exists():
            raise SystemExit(f"built edit: {pid}'s files as they were could not be read again:\n{(r.stderr or r.stdout)[-3000:]}")
        return pickle.loads(got.read_bytes())
    finally:
        shutil.rmtree(at, ignore_errors=True)


def main(argv: list[str]) -> int:
    """In the copy of the tree: read the place and leave what it says."""
    pid, dest = argv
    B.PROBLEMS.clear()
    plan = B.plan_place(pid, B.PLACES / pid, B.OUT, lambda rooms: set(), plan_only=True)
    Path(dest).write_bytes(pickle.dumps({"plan": clean(plan), "rooms": plan["_rooms"], "ids": plan["_ids"].ids, "problems": list(B.PROBLEMS)}))
    return 0


def clean(plan: dict) -> dict:
    return json.loads(json.dumps({k: v for k, v in plan.items() if not k.startswith("_")}))


# ---- what differs ---------------------------------------------------------------------------------------------------

def adopt(stood: dict, was: dict, now: dict, again: set[str]) -> tuple[dict, set, set]:
    """(the rows as they are to be built, the keys taken from the files as they are now, the keys gone). Each argument is a
    plan's rows (built.flat); `again`: parts taken whole."""
    out = dict(stood)
    last: dict[str, int] = defaultdict(lambda: -1)
    for (path, _), (i, _) in stood.items():
        last[path] = max(last[path], i)
    taken, gone = set(), set()

    def put(k):
        path = k[0]
        if k in stood:
            i = stood[k][0]
        elif k[1] == "#":
            i = -1
        else:
            last[path] += 1
            i = last[path]
        row = now[k][1]
        if path == "interiors" and k in stood and k in was:        # what the walking mesh found of the room stays with its mesh
            row = {**stood[k][1], **{q: v for q, v in row.items() if v != was[k][1].get(q) or q not in stood[k][1]}}
            for q in was[k][1].keys() - now[k][1].keys():
                row.pop(q, None)
        out[k] = (i, row)
        taken.add(k)
    special = {("world", "#"), ("stats", "#")}
    for k in sorted(was.keys() | now.keys()):
        if k in special or k[0] in ("cells", "navmesh.navm"):
            continue
        a, b = was.get(k), now.get(k)
        if (a and a[1]) != (b and b[1]) or (a is None) != (b is None):
            if b is not None:
                put(k)
            elif k in out:
                del out[k]
                gone.add(k)
    if again:
        for rows, parts in ((now, T.split(now)), (out, T.split(out))):
            for part in again & parts.keys():
                for path, name, _, _ in parts[part]:
                    k = (path, name)
                    if k in special or path in ("cells", "navmesh.navm") or ".block.joined." in name:
                        continue
                    if k in now:
                        put(k)
                    elif path != "own" and not _joined(out[k][1]):
                        del out[k]
                        gone.add(k)
    # the world's cells are only ever added to
    if ("world", "#") in now:
        w = dict(stood.get(("world", "#"), now["world", "#"])[1])
        w["asked"] = sorted(map(list, {tuple(c) for c in w["asked"]} | ({tuple(c) for c in now["world", "#"][1]["asked"]}
                                                                        - {tuple(c) for c in (was.get(("world", "#")) or (0, {"asked": []}))[1]["asked"]})))
        out["world", "#"] = (-1, w)
        asked = {f"{c[0]},{c[1]}" for c in w["asked"]}
        cells = {k: v[1] for k, v in {**now, **stood}.items() if k[0] == "cells" and k[1] in asked}
        for k in [k for k in out if k[0] == "cells" and k[1] != "#"]:
            del out[k]
        for i, (k, r) in enumerate(sorted(cells.items(), key=lambda x: (x[1]["x"], x[1]["y"]))):
            out[k] = (i, r)
    follow(out, stood, now, taken, gone)
    return out, taken, gone


def _joined(row) -> bool:
    return isinstance(row, dict) and ".block.joined." in str(row.get("id"))


def _defines(rows: dict) -> dict[str, tuple]:
    return {r["fk"]: k for k, (_, r) in rows.items() if isinstance(r, dict) and isinstance(r.get("fk"), str)}


def follow(out: dict, stood: dict, now: dict, taken: set, gone: set) -> None:
    """What a taken thing points at comes with it; what still points at a thing that is gone is taken as it is now."""
    have, new = _defines(out), _defines(now)
    last: dict[str, int] = defaultdict(lambda: -1)
    for (path, _), (i, _) in out.items():
        last[path] = max(last[path], i)
    todo = list(taken)
    while todo:
        k = todo.pop()
        if k not in out:
            continue
        for fk in set(OURS.findall(json.dumps(out[k][1]))):
            if fk not in have and fk in new:
                q = new[fk]
                last[q[0]] += 1
                out[q] = (last[q[0]], now[q][1])
                have[fk] = q
                taken.add(q)
                todo.append(q)
    left = {r["fk"] for k in gone if isinstance(r := stood[k][1], dict) and isinstance(r.get("fk"), str)} - have.keys() if gone else set()
    while left:
        hit = {k for k, (_, r) in out.items() if k[1] != "#" and left & set(OURS.findall(json.dumps(r)))}
        if not hit:
            return
        for k in hit:
            if k in now and not left & set(OURS.findall(json.dumps(now[k][1]))):
                out[k] = (out[k][0], now[k][1])
                taken.add(k)
            else:
                del out[k]
                gone.add(k)
        left = {r["fk"] for k in hit if k not in out and isinstance(r := stood.get(k, (0, None))[1], dict) and isinstance(r.get("fk"), str)}


# ---- the squares joined again ---------------------------------------------------------------------------------------

def original_bases(ids) -> dict[str, str]:
    """{our collision-only copy: the base it was made of} (joined.apply's ids)."""
    return {B.key_of(B.PLUGIN, v): k.removeprefix("stat:bare:") for k, v in ids.ids.items() if k.startswith("stat:bare:")}


def big(x: float, y: float) -> tuple[int, int]:
    from tools.places import joined as J
    w = 2 * J.SIDE * J.UNITS
    return int(x // w), int(y // w)


def join_again(out: dict, stood: dict, changed: set, squares: set, pid: str, ids) -> list[str]:
    """The squares of ground a changed thing stands or stood in, drawn as one model again; every other square stands."""
    from tools.places import joined as J
    bare = original_bases(ids)
    lamps = [r for k in changed if k[0] == "refs" for rows in (stood, out) if k in rows and isinstance(r := rows[k][1], dict) and r.get("kind") == "light"]
    if not squares and not lamps:
        return []
    for x, y, far in J.lamps_of(lamps):
        a, b = big(x - far, y - far), big(x + far, y + far)
        squares |= {(i, j) for i in range(a[0], b[0] + 1) for j in range(a[1], b[1] + 1)}
    if not any(k[0] == "refs" and k[1] != "#" and (r.get("kit") or _joined(r)) for k, (_, r) in out.items()):
        return []
    was_own = {r["fk"]: r for (p, n), (_, r) in out.items() if p == "own" and n != "#"}
    here, lights, cells = {}, [], {}
    for k, (_, r) in list(out.items()):
        if k[0] == "cells" and k[1] != "#":
            cells[r["x"], r["y"]] = r
        if k[0] != "refs" or k[1] == "#" or r["space"] != "exterior":
            continue
        if _joined(r):
            word = r["id"].split(".block.joined.", 1)[1]
            i, j = (int(v) for v in word.removesuffix("_wide").split("_"))
            if (i, j) in squares if word.endswith("_wide") else (i // 2, j // 2) in squares:
                del out[k]
        elif big(*r["pos"][:2]) in squares:
            here[k] = {**r, "base": bare.get(r["base"], r["base"])}
        elif r.get("kind") == "light":
            lights.append(r)
    refs = [*here.values(), *lights]
    own, notes = J.apply(refs, pid, ids, cells, B.cell_of, kit=True)
    for k, r in here.items():
        out[k] = (out[k][0], r)
    end = max((i for (p, _), (i, _) in out.items() if p == "refs"), default=-1)
    for r in refs:
        if _joined(r) and ("refs", r["fk"]) not in out:
            end += 1
            before = stood.get(("refs", r["fk"]))
            out["refs", r["fk"]] = (before[0] if before else end, r)
    n = max([int(m.group(1)) for r in was_own.values() if (m := re.match(r"ArgoniaBare_[0-9a-f]+_(\d+)_", str(r.get("edid"))))], default=0)
    end = max((i for (p, _), (i, _) in out.items() if p == "own"), default=-1)
    for o in own:
        old = was_own.get(o["fk"])
        if old and old.get("model") == o["model"] and old.get("bounds") == o["bounds"]:
            continue
        if str(o["edid"]).startswith("ArgoniaBare_"):
            n += 1
            o = {**o, "edid": re.sub(r"_(\d+)_", f"_{n}_", o["edid"], count=1)}
        if old:
            out["own", o["fk"]] = (out["own", o["fk"]][0], o)
        else:
            end += 1
            out["own", o["fk"]] = (end, o)
    used = {r["base"] for (p, q), (_, r) in out.items() if p == "refs" and q != "#"}
    for fk, o in was_own.items():
        if fk not in used and re.match(r"ArgoniaBare_|ArgoniaJoined_", str(o.get("edid"))):
            out.pop(("own", fk), None)
    return notes


# ---- the edit -------------------------------------------------------------------------------------------------------

def geometry(row: dict) -> dict:
    return {k: row.get(k) for k in GEOMETRY}


def solid(row: dict) -> bool:
    return row["space"] == "exterior" and (row.get("kind") in B.SOLID_KINDS or B.collision_box(row) is not None) and ".block." not in str(row.get("id"))


def cells_reached(pid: str, was: dict, now: dict, out: dict, taken: set, gone: set, rec: dict, files: dict, places: Path,
                  named: set, pieces: set) -> set[tuple[int, int]]:
    """The outdoor cells whose walking mesh the edit reaches."""
    from tools.places.neighbour_land import _line_cells
    W, N = T.whole(was), T.whole(now)
    cells: set = set()
    for plan, rows, other in ((W, was, now), (N, now, was)):
        moved = [r for k, (_, r) in rows.items() if k[0] == "refs" and k[1] != "#" and solid(r)
                 and (k not in other or geometry(other[k][1]) != geometry(r) or r["base"] in pieces or T.part_of("refs", k[1], r, {}) in named)]
        cells |= outdoor.cells_round(outdoor.boxes_of(plan, moved))
    cells |= {tuple(map(int, n[5:].split(","))) for n in named if re.fullmatch(r"mesh:-?\d+,-?\d+", n)}
    for k in taken | gone:
        if k[0] == "land" and k[1] != "#":
            a, b = (rows[k][1].get("heights") if k in rows else None for rows in (was, now))
            if (a or {}).get("deltas") != (b or {}).get("deltas") or (a or {}).get("offset") != (b or {}).get("offset"):
                cells.add(tuple(map(int, k[1].split(","))))
        if k[0] == "clear" and k[1] != "#":
            r = (now.get(k) or was.get(k))[1]
            if not r.get("actor"):
                x, y = r["pos"][:2]
                cells |= outdoor.cells_round([(x, y, x, y)], 512.0)
    d0, d1 = ({d["fk"]: d for d in B.exterior_doors(p)} for p in (W, N))
    for fk in d0.keys() | d1.keys():
        if d0.get(fk) != d1.get(fk):
            cells |= {B.cell_of(*d["at"][:2]) for d in (d0.get(fk), d1.get(fk)) if d}
    raw = {B.nav_fid(fk) for fk in d0.keys() - d1.keys()}
    if raw:
        cells |= {tuple(r["cell"]) for (p, n), (_, r) in out.items() if p == "navmesh.navm" and n != "#" and r["space"] == "exterior" and r["doors"]
                  and raw & {int(x) for x in outdoor.nv(r["record"]).doors["door"]}}
    old = {k: T.rows_in(T.get(rec["files"][k])) if k in rec["files"] else [] for k in ("paths.jsonl", "walk.jsonl", "people.jsonl")}
    new = {k: T.rows_in(files.get(k)) for k in old}
    ways = [[json.dumps([[p[:2] for p in r.get("points") or []], r.get("width"), r.get("style")]) for r in d["paths.jsonl"] if r.get("points")]
            + [json.dumps([[list(p[:2]) for p in w]]) for w in B.drawn_ways(d["people.jsonl"])] for d in (old, new)]
    for w in set(ways[0]) ^ set(ways[1]):
        cells |= _line_cells(json.loads(w)[0], 512.0)
    zones = [{json.dumps(r, sort_keys=True) for r in d["walk.jsonl"] if (r.get("space") or "exterior") == "exterior"} for d in (old, new)]
    cells |= B.walk_cells([json.loads(z) for z in zones[0] ^ zones[1]])
    return cells


def pieces_named(named: set, *plans: dict) -> set[str]:
    """The bases of the kit pieces an edit names (`piece:<its name in the kit>`), as the plans' refs stand on them."""
    want = {n[6:] for n in named if n.startswith("piece:")}
    if not want:
        return set()
    from tools.places.kit_intake import load
    table = load()
    keys = {k for k, v in table.items() if v["kit"] in want or k in want}
    models = {table[k]["model"] for k in keys}
    return keys | {o["fk"] for p in plans for o in p.get("own") or [] if o.get("model") in models or o.get("copy") in keys
                   or str(o.get("model") or "").replace("/solids/", "/") in models}


def made(pid: str, places: Path) -> dict | None:
    """What the place's files say that is not built, made: a draft check's trial of it and the edit after it make it once."""
    f, of = B.OUT / "trial" / f"{pid}.pkl", T.trial_id(pid, places)
    try:
        kept = pickle.loads(f.read_bytes())
        if kept["of"] == of:
            return kept["got"]
    except (OSError, EOFError, KeyError, pickle.UnpicklingError):
        pass
    got = make(pid, sorted({p for p, _ in T.unbuilt(pid, places)}), False, places)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_bytes(pickle.dumps({"of": of, "got": got}, protocol=5))
    tmp.replace(f)
    return got


def make(pid: str, named: list[str], again: bool, places: Path) -> dict | None:
    """What an edit makes: {plan, moved: {neighbour: {cell: row}}, problems, new: the problems it brings, said, files, ids}; None
    when it changes nothing."""
    rec, want = T.record(pid, places), set(named)
    files = T.own_files(pid, places)
    was = as_it_was(pid, rec, places)
    B.IDS_ALSO[pid] = was["ids"]
    B.PROBLEMS.clear()
    stood = T.rows_of(rec)
    pieces: set = set()

    def rooms_to_mesh(rooms: dict) -> set:
        got = {s for s, d in rooms.items() if was["rooms"].get(s) != d or again and {f"room:{s}", f"mesh:{s}"} & want}
        if pieces.update(pieces_named(want, was["plan"])) or pieces:
            got |= {r["space"] for p in (was["plan"],) for r in p["refs"] if r["space"] in rooms and r["base"] in pieces}
        return got
    meshed: set = set()
    try:
        raw = B.plan_place(pid, Path(places) / pid, B.OUT, lambda rooms: meshed.update(rooms_to_mesh(rooms)) or meshed, plan_only=True)
    finally:
        B.IDS_ALSO.pop(pid, None)
    ids, rooms, new = raw["_ids"], raw["_rooms"], clean(raw)
    W, N = T.flat(was["plan"]), T.flat(new)
    pieces |= pieces_named(want, new)
    out, taken, gone = adopt(stood, W, N, want if again else set())
    said = []
    # a person nobody asked to change keeps the face and voice they have, whoever else came or went
    ch = T.changes({k: T.get(d) for k, d in rec["files"].items() if T.sha(files.get(k, b"")) != d}, {k: v for k, v in files.items() if T.sha(v) != rec["files"].get(k)})
    mine = {p for p, _ in ch} | want
    back = [k for k in taken if k[0] == "people.npcs" and k in stood and k in W and (p := T.part_of(k[0], k[1], stood[k][1], {})).startswith("person:") and p not in mine]
    for k in back:
        out[k] = stood[k]
        taken.discard(k)
    if back:
        said.append(f"{len(back)} people outside the edit came out otherwise and stay as they are built")
    # the rooms' meshes
    for k in [k for k in out if k[0] == "navmesh.navm" and k[1] != "#" and (s := out[k][1]["space"]) != "exterior" and (s in meshed or s not in rooms)]:
        gone.add(k)
        del out[k]
    end = max((i for (p, _), (i, _) in out.items() if p == "navmesh.navm"), default=-1)
    for k, (_, r) in N.items():
        if k[0] == "navmesh.navm" and k[1] != "#":
            end += 1
            out[k] = (stood[k][0] if k in stood else end, r)
            gone.discard(k)
            taken.add(k)
    if meshed:
        said.append(f"walking mesh made again in {', '.join(sorted(meshed))}")
    for k in [k for k in out if k[0] == "notes" and k not in N and any(k[1].startswith((f"interior {r}: the source", f"walking zone in {r}:")) for r in meshed)]:
        del out[k]
    # the squares joined
    from tools.places import joined as J
    bare = {r["fk"] for (p, n), (_, r) in stood.items() if p == "own" and str(r.get("edid") if isinstance(r, dict) else "").startswith("ArgoniaBare_")}
    squares: set = set()
    for k in [k for k in taken | gone if k[0] == "refs" and k[1] != "#"]:
        for rows in (stood, out):
            if k in rows and (r := rows[k][1])["space"] == "exterior" and (r["base"] in bare or J.fixed(r)):
                squares.add(big(*r["pos"][:2]))
    if again or pieces:
        for k, (_, r) in out.items():
            if k[0] == "refs" and k[1] != "#" and r["space"] == "exterior" and (_joined(r) and f"joined:{r['id'].split('.block.joined.', 1)[1]}" in want):
                squares.add(big(*r["pos"][:2]))
    said += join_again(out, stood, taken | gone, squares, pid, ids)
    # the outdoor mesh
    cells = cells_reached(pid, W, N, out, taken, gone, rec, files, places, want if again else set(), pieces)
    moved: dict[str, dict] = {}
    if cells:
        plan = T.whole(out)
        plans = {pid: plan, **outdoor.neighbours(pid, cells, places, B.NAV_RING + 4)}
        with tempfile.TemporaryDirectory(prefix=f"mesh.{pid}.", dir=B.OUT / "tmp") as tmp:
            moved, notes = outdoor.again(pid, cells, plans, places, Path(tmp))
            said.append(f"walking mesh made again outdoors in {len(cells)} cells: {' '.join(f'{x},{y}' for x, y in sorted(cells)[:12])}")
            said += notes
            own = moved.pop(pid, {})
            at = {tuple(r["cell"]): k for k, (_, r) in out.items() if k[0] == "navmesh.navm" and k[1] != "#" and r["space"] == "exterior"}
            for c, r in own.items():
                old = out.pop(at[c]) if c in at else None
                if r is not None:
                    end += 1
                    out["navmesh.navm", T.name_of("navmesh.navm", r)] = (old[0] if old else end, r)
            asked = {tuple(c) for c in out["world", "#"][1]["asked"]}
            if beyond := {c for c, r in own.items() if r is not None} - asked:
                facts = B.world_facts(beyond, Path(tmp))
                out["world", "#"] = (-1, {**out["world", "#"][1], "asked": sorted(map(list, asked | beyond))})
                last = max((i for (p, _), (i, _) in out.items() if p == "cells"), default=-1)
                for i, c in enumerate(sorted(beyond), 1):
                    if c in facts["by_cell"]:
                        out["cells", f"{c[0]},{c[1]}"] = (last + i, {"x": c[0], "y": c[1], "cell": facts["by_cell"][c]["fk"]})
    left = sum(1 for k in W.keys() & stood.keys() - taken - gone if k[0] in ("refs", "interiors", "own", "land", "stock.containers", "people.npcs", "people.packages")
               and k[1] != "#" and W[k][1] != stood[k][1] and not (k[0] == "refs" and {**W[k][1], "base": 0} == {**stood[k][1], "base": 0}) and k[0] != "interiors")
    if left:
        said.append(f"{left} other things would come out otherwise today; they stand as they are built")
    new_problems = [m for m in dict.fromkeys(B.PROBLEMS) if m not in was["problems"]]
    before = json.loads(T.get(rec["beside"]["problems"]))
    problems = [m for m in before if m in B.PROBLEMS or m not in was["problems"]] + [m for m in new_problems if m not in before]
    plan = T.whole(out)
    if again is False and T.text_of(plan) == T.text_of(T.whole(stood)) and not moved and T.sha(T.text_of(plan)) and not ch:
        return None
    return {"plan": plan, "moved": moved, "problems": problems, "new": new_problems, "said": said, "files": files, "ids": ids}


def shared(pid: str, plan: dict, moved: dict[str, dict], places: Path) -> tuple[dict, dict[str, dict]]:
    """(the place's plan without the cells a neighbour carries, {neighbour: its plan with each shared cell as it is now}): one ground
    and one mesh a cell."""
    from tools.places import variant
    ground = {(r["x"], r["y"]): r for r in plan["land"]}
    mesh = {tuple(r["cell"]): r for r in plan["navmesh"]["navm"] if r["space"] == "exterior"}
    out, theirs = {}, set()
    for q in variant.game_places(places):
        rec = T.record(q, places) if q != pid else None
        if not rec:
            continue
        parts = rec["parts"].keys()
        land = {c for c in ground if f"ground:{c[0]},{c[1]}" in parts}
        nav = {c for c in mesh if f"mesh:{c[0]},{c[1]}" in parts}
        if not land and not nav and not moved.get(q):
            continue
        p = json.loads(json.dumps(outdoor.plan_of(q, places)))
        was = json.dumps([p["land"], p["navmesh"]["navm"]], sort_keys=True)
        p["land"] = [ground.get((r["x"], r["y"]), r) if (r["x"], r["y"]) in land else r for r in p["land"]]
        rows = {**{c: mesh[c] for c in nav}, **moved.get(q, {})}
        theirs |= nav
        got = []
        for r in p["navmesh"]["navm"]:
            c = tuple(r["cell"]) if r["space"] == "exterior" else None
            if c not in rows:
                got.append(r)
            elif rows[c] is not None:
                got.append(rows[c])
        p["navmesh"]["navm"] = got
        if json.dumps([p["land"], p["navmesh"]["navm"]], sort_keys=True) != was:
            out[q] = p
    if theirs:
        plan = {**plan, "navmesh": {**plan["navmesh"], "navm": [r for r in plan["navmesh"]["navm"] if r["space"] != "exterior" or tuple(r["cell"]) not in theirs]}}
    return plan, out


def take(pid: str, plan: dict, problems: list, why: str, places: Path, named: list[str] | None = None, moved: dict | None = None,
         files: dict | None = None, again: bool = False) -> list[str]:
    """What was made becomes what is built: the place's record moves, and each neighbour's whose cells were reached. Every part
    that moved, by place."""
    plan, others = shared(pid, clean(plan), moved or {}, places)
    before = {q: (T.record(q, places) or {"parts": {}})["parts"] for q in (pid, *others)}
    T.accept(pid, plan, problems, why, places, files=files, named=named, again=again)
    for q, p in others.items():
        T.accept(q, p, [], f"beside {pid}: {why}", places, named=[f"the cells it shares with {pid}"], like=T.record(q, places))
    out = []
    for q in (pid, *others):
        now_ = T.record(q, places)["parts"]
        got = sorted(k for k in now_.keys() | before[q].keys() if now_.get(k) != before[q].get(k))
        out.append(f"{q}: {len(got)} of {len(now_)} parts moved: {', '.join(got[:12])}{' ...' if len(got) > 12 else ''}")
    return out


def refused(pid: str, named: list[str], again: bool, places: Path) -> str | None:
    """Why an edit is not made as it was asked."""
    rec = T.record(pid, places)
    if rec is None:
        return f"{pid} has never been made: python -m tools.places build {pid}"
    ch = T.unbuilt(pid, places)
    if out := [(p, r) for p, r in ch if not T.covered(named, p, r)]:
        return (f"{pid}: its files say more than the edit asks ({', '.join(f'{p} {r}' if p != r else p for p, r in out[:4])}{' ...' if len(out) > 4 else ''}): "
                f"put those back, or make them too: {T.command(pid, ch)}")
    if again and (bad := [n for n in named if n not in rec["parts"] and not n.startswith("piece:")]):
        return f"{pid} has no part {', '.join(bad)}: python -m tools.places built parts {pid}"
    if not ch and not again:
        return f"{pid}: everything its files say is built, nothing to edit" if not any(n.startswith("piece:") for n in named) else None
    return None


def edit(pid: str, named: list[str], why: str, again: bool = False, places: Path = T.PLACES, keep_going: bool = False) -> int:
    with T.alone(pid):
        if said := refused(pid, named, again, places):
            print(said)
            return 0 if said.endswith("nothing to edit") else 1
        blocks_again(pid, named, places)
        again_ = again or any(n.startswith("piece:") for n in named)
        got = make(pid, named, again, places) if again_ else made(pid, places)
        if got is None:
            print(f"{pid}: the change alters nothing that is built")
            return 0
        for m in got["new"]:
            print(f"{pid}: {m}")
        if got["new"] and not keep_going:
            print(f"{pid}: not built: the change brings {len(got['new'])} problems; what is built stands")
            return 1
        got["ids"].save()
        lines = take(pid, got["plan"], got["problems"], why, places, named, got["moved"], got["files"], again=again_)
    if (T.derived() / "argonia-joined").is_dir() and (moved := T.accept_models("argonia-joined", f"{pid}: {why}", places, only=joined_models(got["plan"]))):
        print(f"{pid}: {len(moved)} joined models")
    print("\n".join([*lines, *(f"  {x}" for x in got["said"])]))
    T.send()
    T.send_models(places)
    return 0


def joined_models(plan: dict) -> set[str]:
    """The files in the joined folder a plan's own bases draw."""
    return {f"meshes/{m.removeprefix('meshes/')}" for o in plan.get("own") or [] if (m := str(o.get("model") or "")).removeprefix("meshes/").startswith("Argonia/Joined/")}


def blocks_again(pid: str, named: list[str], places: Path) -> None:
    """The street blocks a changed kit piece stands in, made again before they are taken in; every other block stands."""
    asked = [*named, *(p for p, _ in T.unbuilt(pid, places))]
    if Path(places) != T.PLACES or not any(p == "blocks" or p.startswith(("street:", "piece", "outside")) for p in asked):
        return
    from tools.places import kit_blocks
    pdir = Path(places) / pid
    if (pdir / kit_blocks.FILE).exists() and kit_blocks.owed(pdir, B.jsonl(pdir / "spaces/exterior/refs.jsonl")):
        from tools.kits.economy import blocks
        blocks.main([pid, "--write"])


def trial(pid: str, places: Path, out: Path, keep_going: bool = False) -> dict[str, str] | None:
    """The plans the plugin is written from were the place's unbuilt change made: {place: its plan's file}; nothing is recorded.
    None when the change brings a problem and `keep_going` is not asked."""
    got = made(pid, places)
    if got is None:
        return {}
    for m in got["problems"]:
        print(f"{pid}: {m}")
    if got["new"] and not keep_going:
        return None
    plan, others = shared(pid, clean(got["plan"]), got["moved"], places)
    files = {}
    for q, p in {pid: plan, **others}.items():
        f = Path(out) / "shards" / q / "plan.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        (f.parent / "built.json").unlink(missing_ok=True)
        B.atomic_json(f.parent / "trial.json", {"of": T.trial_id(q, places)})
        B.atomic_json(f, p)
        B.atomic_json(f.parent / "world.json", {"cells": p["world"]["asked"]})
        files[q] = str(f)
    return files


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
