"""What the scenes and quests builds read of the places plugin, as digests: the key of those steps in place of the
whole plugin's hash, so a change of a place that moves nothing they read never rebuilds them, and a change that moves
what one quest reads names that quest alone.

They read (QuestForm.cs Build and Index, Talk.cs, ServiceGate.cs, CoreHolds.cs, PlaceCheck.cs, scenes.py):
- the records they name, followed through what those name in turn: a person's placed ref and its base, the base's
  inventory, a package's spot, a door's other side (the closure of the form keys their plugins and their forms hold);
- every placed actor whose base is in that closure (a cast person found by base);
- in the cells where they place things, and the exterior squares round each placed thing, every record whole, and the
  bases those records place (the navmesh, ground and statics a placement is settled and checked against);
- every topic and response, quest, branch and scene of the places plugin (the core holds override every earlier
  plugin's player-chosen topics; a service gate finds ServiceTalk);
- which records carry which editor id (a global or package found by editor id), and every cell's header (its grid
  square, editor id and name: the index of cells and worlds).
Nothing else of the places plugin: a thing placed or a form changed outside all of that is read by neither.

    python3 -m tools.questform.places_view <places esp> [<scenes or quests esp>...] [--forms <dir>...] [--per-quest <out>]
    python3 -m tools.questform.places_view --moved <kept per-quest> <per-quest now>
prints the 16-hex digest; --per-quest writes {quest id: digest of what that quest's form names and places} beside it.
"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

from tools.argonia_world.esm import Plugin

PLACED = {"REFR", "ACHR", "PGRE", "PHZD", "NAVM", "LAND"}
TALK = {"DIAL", "INFO", "QUST", "DLBR", "DLVW", "SCEN"}
CELL_GROUPS = (6, 8, 9, 10)
HEADER_SUBS = {"EDID", "XCLC", "FULL", "DATA"}
FORM_KEY = re.compile(r"([0-9A-F]{6}):(ArgoniaNWPlaces\.esp)")


def _cell(r) -> int | None:
    return next((lab for t, lab in reversed(r.parents) if t in CELL_GROUPS), None)


def _grid_of(r) -> set[tuple[int, int]]:
    d = r.sub("DATA")
    if r.sig == "NAVM" or not d or len(d) < 8:
        return set()
    x, y = struct.unpack_from("<2f", d)
    gx, gy = int(x // 4096), int(y // 4096)
    return {(gx + i, gy + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}


def quest_cells(plugins: list[Path]) -> tuple[set[str], set[tuple[int, int]]]:
    """The cells (form keys) the scenes and quests plugins place a thing in, and the exterior grid squares round each
    placed thing (its own and the eight about it: the statics round a spot near a cell's edge)."""
    out, grid = set(), set()
    for p in plugins:
        if not p.exists():
            continue
        pl = Plugin.read(p)
        for r in pl.records():
            if r.sig in PLACED and (c := _cell(r)) is not None:
                out.add(pl.form_key(c))
                grid |= _grid_of(r)
    return out, grid


def cell_grids(pl) -> dict[int, tuple[int, int]]:
    """Each exterior cell record's grid square (XCLC)."""
    return {r.formid: struct.unpack_from("<2i", r.sub("XCLC")) for r in pl.records("CELL") if r.sub("XCLC")}


_TABLES: dict = {}


def _table(pl, keys: set[str]):
    """`keys` as the 32-bit values a record of `pl` writes them with (by its master list), sorted, with their keys."""
    t = _TABLES.get((id(pl), id(keys)))
    if t is None:
        idx = {m: i for i, m in enumerate(pl.masters)}
        idx[pl.name] = len(pl.masters)
        pairs = sorted(((idx[o] << 24) | int(lo, 16), k) for k in keys
                       if (o := k.split(":", 1)[1]) in idx for lo in (k.split(":", 1)[0],))
        t = (np.array([v for v, _ in pairs], dtype=np.uint32), [k for _, k in pairs])
        _TABLES[(id(pl), id(keys))] = t
    return t


def _named(pl, rec, keys: set[str]) -> set[str]:
    """The form keys of `keys` a record's fields hold, read at every byte offset (a field may sit unaligned, as a
    script property's object; a value that only looks like a key widens the view, never narrows it)."""
    vals, names = _table(pl, keys)
    if not len(vals):
        return set()
    # the fields end to end, three zero bytes between, so no value is read across two of them
    buf = b"\0\0\0".join(d for _, d in rec.subs)
    if len(buf) < 4:
        return set()
    a = np.frombuffer(buf, dtype=np.uint8).astype(np.uint32)
    v = a[:-3] | (a[1:-2] << 8) | (a[2:-1] << 16) | (a[3:] << 24)
    pos = np.minimum(np.searchsorted(vals, v), len(vals) - 1)
    return {names[i] for i in pos[vals[pos] == v]}


class View:
    """The places plugin indexed once for the digests."""

    def __init__(self, esp: Path):
        self.pl = Plugin.read(esp)
        self.by_key = {}
        for r in self.pl.records():
            self.by_key.setdefault(r.key, []).append(r)
        self.keys = set(self.by_key)
        self.grids = cell_grids(self.pl)
        self.by_base: dict[str, list] = {}
        for r in self.pl.records("ACHR"):
            if (b := r.ref("NAME")):
                self.by_base.setdefault(b, []).append(r)
        # every placed record with its cell's key and grid square, once
        self.placed = [(r, self.pl.form_key(c), self.grids.get(c)) for r in self.pl.records()
                       if r.sig in PLACED and (c := _cell(r)) is not None]
        self._memo: dict[int, set[str]] = {}

    def closure(self, seeds: set[str]) -> set[str]:
        """The places records the seeds name, followed through what they name; with every placed actor of a base in
        it."""
        seen, todo = set(), [k for k in seeds if k in self.keys]
        while todo:
            k = todo.pop()
            if k in seen:
                continue
            seen.add(k)
            for r in self.by_key[k]:
                todo.extend(self._names(r) - seen)
            todo.extend(a.key for a in self.by_base.get(k, ()) if a.key not in seen)
        return seen

    def _names(self, r) -> set[str]:
        # a navmesh's links to its neighbours are walked by the game, never read by the builds (they read the
        # navmeshes of their own cells and squares, above)
        if r.sig == "NAVM":
            return set()
        if (got := self._memo.get(id(r))) is None:
            got = self._memo[id(r)] = _named(self.pl, r, self.keys)
        return got

    def in_cells(self, cells: set[str], grid: set[tuple[int, int]]) -> list:
        if not cells and not grid:
            return []
        return [r for r, c, g in self.placed if c in cells or g in grid]

    def digest(self, seeds: set[str], cells: set[str], grid: set[tuple[int, int]], shared: bool) -> str:
        h = hashlib.sha256()
        near = self.in_cells(cells, grid)
        keys = self.closure(seeds | {r.key for r in near} | {b for r in near if (b := r.ref("NAME"))})
        for k in sorted(keys):
            for r in self.by_key[k]:
                _whole(h, r)
        if shared:
            for r in self.pl.records():
                if r.sig in TALK:
                    _whole(h, r)
                elif r.sig == "CELL":
                    h.update(f"CELL{r.formid:08X}".encode())
                    for s, d in r.subs:
                        if s in HEADER_SUBS:
                            h.update(s.encode() + len(d).to_bytes(4, "little") + d)
                elif r.sig not in PLACED and (e := r.sub("EDID")):
                    h.update(f"{r.sig}{r.formid:08X}".encode() + e)
        return h.hexdigest()[:16]


def _whole(h, r) -> None:
    h.update(f"{r.sig}{r.formid:08X}{r.flags}".encode())
    for s, d in r.subs:
        h.update(s.encode() + len(d).to_bytes(4, "little") + d)


def built_names(view: View, built: list[Path]) -> set[str]:
    """The places records the scenes and quests plugins name anywhere in their own records."""
    out = set()
    for p in built:
        pl = Plugin.read(p)
        for r in pl.records():
            out |= _named(pl, r, view.keys)
    return out


def form_names(path: Path) -> set[str]:
    return {f"{a}:{b}" for a, b in FORM_KEY.findall(path.read_text(errors="replace"))}


def digest(esp: Path, built: list[Path], forms: list[Path] = (), view: "View | None" = None) -> str:
    h = hashlib.sha256()
    if not all(p.exists() for p in built) or not built:
        h.update(b"whole" + esp.read_bytes())   # no earlier build to scope by: the whole plugin
        return h.hexdigest()[:16]
    view = view or View(esp)
    cells, grid = quest_cells(built)
    seeds = built_names(view, built)
    for d in forms:
        for f in sorted(Path(d).glob("*.json")):
            seeds |= form_names(f)
    return view.digest(seeds, cells, grid, shared=True)


QUEST_IDS = {"ArgoniaQuests.esp": Path("newworld/story/quests/formids.json"),
             "ArgoniaScenes.esp": Path("newworld/story/scenes/formids.json")}
QUEST_OF = re.compile(r"quest\.[a-z0-9.-]+?(?=[:@#]|$)")


def owners(built: Path) -> dict[int, str]:
    """A built plugin's own records by the quest their form id was given to (its formids.json key names the quest);
    a record given to no one quest (a shared ref, a global) is in no slice: the step's whole key holds it."""
    f = QUEST_IDS.get(built.name)
    if not f or not f.exists():
        return {}
    out = {}
    for block in json.loads(f.read_text())["ids"].values():
        for k, v in block.items():
            if (m := QUEST_OF.search(k)):
                out[int(v, 16) & 0xFFFFFF] = m.group(0)
    return out


def per_quest(esp: Path, forms: list[Path], built: list[Path], view: "View | None" = None) -> dict[str, str]:
    """Each form's own slice: the places records its form and its own built records name, followed through, and the
    cells and squares round the things built for it."""
    view = view or View(esp)
    seeds: dict[str, set[str]] = {}
    cells: dict[str, set[str]] = {}
    grid: dict[str, set[tuple[int, int]]] = {}
    for d in forms:
        for f in sorted(Path(d).glob("*.json")):
            seeds[f.stem] = form_names(f)
    for p in built:
        if not p.exists():
            continue
        own = owners(p)
        pl = Plugin.read(p)
        for r in pl.records():
            q = own.get(r.formid & 0xFFFFFF) if r.own else None
            if q is None:
                continue
            seeds.setdefault(q, set()).update(_named(pl, r, view.keys))
            if r.sig in PLACED and (c := _cell(r)) is not None:
                cells.setdefault(q, set()).add(pl.form_key(c))
                grid.setdefault(q, set()).update(_grid_of(r))
    return {q: view.digest(seeds[q], cells.get(q, set()), grid.get(q, set()), shared=False) for q in sorted(seeds)}


def moved(kept: Path, now: Path) -> list[str]:
    """The quests whose own slice differs between two --per-quest files (a new quest counts as moved)."""
    k = json.loads(kept.read_text()) if kept.exists() else {}
    n = json.loads(now.read_text()) if now.exists() else {}
    return sorted(q for q in n if k.get(q) != n[q])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--moved"]:
        m = moved(Path(sys.argv[2]), Path(sys.argv[3]))
        print(f"quests: own slice of the places plugin moved for {len(m)}: {' '.join(m) or 'none'}")
        sys.exit(0)
    args, forms, pq = sys.argv[1:], [], None
    while "--forms" in args:
        i = args.index("--forms")
        forms.append(Path(args[i + 1]))
        del args[i:i + 2]
    if "--per-quest" in args:
        i = args.index("--per-quest")
        pq = Path(args[i + 1])
        del args[i:i + 2]
    esp, built = Path(args[0]), [Path(a) for a in args[1:]]
    view = View(esp)
    print(digest(esp, built, forms, view))
    if pq:
        pq.write_text(json.dumps(per_quest(esp, forms, built, view), indent=1, sort_keys=True) + "\n")
