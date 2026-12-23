"""The items that appear in our world, and the cooking-pot recipes that need one that never does (owner, #131 item 21:
"delete recipes from the game if they require ingredients that won't ever appear in our world").

An item appears in the world when it is the base of a placed reference (world file and places file), is in a placed
container, a harvestable plant or tree, a creature's or person's inventory, death item or outfit, a levelled list's
entry, or a row of the database's stock and trader tables; and an item a recipe makes from items that appear. The
closure reads the built files, so it is the world as it stands.

    python -m tools.newworld.world.reachable          # prints each cooking-pot recipe with an ingredient outside the set

`unobtainable_cookpot(cobjs, items)` is the pure part: the smithing stage writes its result as `held_off` and the
writer holds those recipes off as Loading.cs holds the loading screens off.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PLUGIN = REPO / "out" / "newworld" / "plugin"
WORLD = PLUGIN / "ArgoniaNewWorld.esm"
PLACES = REPO / "out" / "places" / "plugin" / "ArgoniaNWPlaces.esp"
if not PLACES.exists() and REPO.parent.name == "worktrees":      # a lane's worktree holds the world's file, the main tree's out/ the places'
    PLACES = REPO.parents[2] / "out" / "places" / "plugin" / "ArgoniaNWPlaces.esp"
DB = REPO / "newworld" / "story" / "data" / "db"
VANILLA = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
ITEM = {"INGR", "ALCH", "MISC", "BOOK", "WEAP", "ARMO", "AMMO", "SLGM", "KEYM", "SCRL", "LIGH"}
HOLDERS = {"CONT", "NPC_", "LVLI", "OTFT", "FLOR", "TREE", "LVLN", "ACTI", "MSTT", "FURN"}
DB_ITEMS = (("stock_container_item", "item_id"), ("stock_loose", "item_id"), ("trader_item", "item_id"),
            ("person_item", "item_id"))
GET_GLOBAL_VALUE = 74
COOKPOT = "CraftingCookpot"


def _u32(d: bytes | None, o: int = 0) -> int:
    return struct.unpack_from("<I", d, o)[0] if d and len(d) >= o + 4 else 0


def _plugins(world: Path, places: Path | None) -> list[tuple[str, str, bool]]:
    """(name, path, is ours) in load order: the masters, the active mods found on this machine, then our two files."""
    from tools.places.extract import find_plugin, search_dirs
    dirs = search_dirs()
    dep = json.loads((REPO / "mods" / "dependencies.json").read_text())
    names = VANILLA + [p for m in dep["mods"] if not m.get("asset_only") for p in (m.get("plugins") or [])]
    out = []
    for n in dict.fromkeys(names):
        try:
            out.append((n, str(find_plugin(n, dirs)), False))
        except Exception:
            continue                      # a mod not on this machine contributes nothing here
    out.append((world.name, str(world), True))
    if places and places.exists():
        out.append((places.name, str(places), True))
    return out


def _read(path: str, ours: bool, sigs: set[str]):
    from tools.argonia_world import esm
    return (esm.Plugin.stream if ours else esm.Plugin.read)(path, sigs)


def _holder(r, R) -> dict:
    d = {"sig": r.sig}
    if r.sig in ("CONT", "NPC_"):
        d["items"] = [R(_u32(x)) for x in r.all("CNTO")]
    if r.sig == "NPC_":
        for s, n in (("INAM", "death"), ("DOFT", "outfit"), ("SOFT", "outfit2"), ("TPLT", "tplt")):
            b = r.sub(s)
            if b and _u32(b):
                d[n] = R(_u32(b))
    elif r.sig in ("LVLI", "LVLN"):
        d["items"] = [R(_u32(x, 4)) for x in r.all("LVLO") if len(x) >= 8]
    elif r.sig == "OTFT":
        b = r.sub("INAM") or b""
        d["items"] = [R(_u32(b, i)) for i in range(0, len(b) - 3, 4)]
    elif r.sig in ("FLOR", "TREE", "ACTI", "MSTT", "FURN"):
        b = r.sub("PFIG")
        d["items"] = [R(_u32(b))] if b and _u32(b) else []
    return d


def closure(seeds, records: dict) -> set[str]:
    """The item keys reached from `seeds` (record keys) through `records` (key -> {sig, items, death, outfit, ...})."""
    out, seen, todo = set(), set(), [k for k in seeds if k]
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        r = records.get(k)
        if r is None or r["sig"] in ITEM:
            out.add(k)
            continue
        for key in ("items", "death", "outfit", "outfit2", "tplt"):
            v = r.get(key)
            todo.extend(x for x in (v if isinstance(v, list) else [v]) if x)
    return out


def made(items: set[str], cobjs: dict) -> set[str]:
    """`items` and what a recipe of them makes, to a fixed point."""
    items = set(items)
    changed = True
    while changed:
        changed = False
        for c in cobjs.values():
            if c["out"] and c["out"] not in items and c["ings"] and all(i in items for i, _ in c["ings"]):
                items.add(c["out"])
                changed = True
    return items


def db_items() -> set[str]:
    out = set()
    for f, fld in DB_ITEMS:
        p = DB / f"{f}.jsonl"
        if p.exists():
            out |= {json.loads(line)[fld] for line in p.read_text().splitlines() if line.strip()}
    return out


def _part(name: str, path: str, ours: bool) -> dict:
    """What one plugin says of the items and recipes: its placed bases, holders, recipes and keywords, by record key."""
    from tools.places.stock.records import place_key
    recs, bases, cobjs, kywd = {}, set(), {}, {}
    extra = {"CELL", "WRLD", "REFR", "ACHR"} if ours else set()
    for r in _read(path, ours, HOLDERS | ITEM | {"COBJ", "KYWD"} | extra).records():
        fk = r.plugin.form_key
        R = lambda v, fk=fk: place_key(fk(v)) if v else None
        k = place_key(r.key)
        if r.sig in ("REFR", "ACHR"):
            b = r.sub("NAME")
            if b:
                bases.add(R(_u32(b)))
        elif r.sig == "KYWD":
            kywd[k] = r.edid
        elif r.sig == "COBJ":
            cobjs[k] = {"plugin": name, "edid": r.edid, "out": R(_u32(r.sub("CNAM"))), "bench": R(_u32(r.sub("BNAM"))),
                        "ings": [(R(_u32(d)), struct.unpack_from("<i", d, 4)[0]) for d in r.all("CNTO")],
                        "never": any(len(c) >= 10 and struct.unpack_from("<H", c, 8)[0] == GET_GLOBAL_VALUE
                                     for c in r.all("CTDA")),
                        "ours": ours}
        elif r.sig in HOLDERS | ITEM:
            recs[k] = _holder(r, R) if r.sig in HOLDERS else {"sig": r.sig}
    return {"recs": recs, "bases": bases, "cobjs": cobjs, "kywd": kywd}


def load(world: Path = WORLD, places: Path | None = PLACES) -> tuple[set[str], dict]:
    """(the item keys appearing in the world, the COBJ winners by key) read from the built files. Each plugin's part is
    kept by its file: an update, which writes the places plugin anew, reads that one again and none of the others."""
    from tools.places.draft import rowcache
    recs, bases, cobjs, kywd = {}, set(), {}, {}
    for name, path, ours in _plugins(world, places):
        part = rowcache.cached(f"item-sources/{name}", lambda name=name, path=path, ours=ours: _part(name, path, ours),
                               args=[name, path, ours], pickled=True)
        recs.update(part["recs"])
        bases |= part["bases"]
        kywd.update(part["kywd"])
        for k, c in part["cobjs"].items():
            if ours and k in cobjs:
                # our override of another plugin's recipe: the winner's plugin and ingredients stay, the condition shows
                cobjs[k]["never"] = cobjs[k]["held"] = c["never"]
            else:
                cobjs[k] = c
    for c in cobjs.values():
        c["cookpot"] = kywd.get(c["bench"]) == COOKPOT
    return made(closure(bases | db_items(), recs), cobjs), cobjs


def unobtainable_cookpot(cobjs: dict, items: set[str], held: bool = False) -> list[str]:
    """The keys of the cooking-pot recipes with an ingredient outside `items`; a recipe with a never-true condition is
    listed only with `held` (the stage's list, which must not forget what the last build already held off)."""
    return sorted(k for k, c in cobjs.items()
                  if c.get("cookpot") and (held or not c.get("never")) and c["ings"]
                  and any(i not in items for i, _ in c["ings"]))


def unobtainable_ours(cobjs: dict, items: set[str]) -> list[str]:
    """The keys of OUR recipes, on every bench (forge, tempering, armour table, cooking pot, ...), with an ingredient
    outside `items`: an ingredient needs a source in the world (a placed thing, stock, a trader's list) before a recipe
    of ours may use it (owner, #131 item 21; ANW_Flint had none)."""
    return sorted(k for k, c in cobjs.items()
                  if c.get("ours") and c["ings"] and any(i not in items for i, _ in c["ings"]))


def held_off(world: Path = WORLD, places: Path | None = PLACES) -> list[dict]:
    """What the smithing stage writes: each vanilla or mod cooking-pot winner to hold off, `key` its record, `plugin`
    the plugin whose copy wins. A recipe of ours is never listed: its source drops it (newworld/sources/stock/cooking.json)."""
    if not world.exists():
        return []
    items, cobjs = load(world, places)
    return [{"key": k, "plugin": cobjs[k]["plugin"], "edid": cobjs[k]["edid"]}
            for k in unobtainable_cookpot(cobjs, items, held=True) if not cobjs[k]["ours"]]


def main() -> int:
    items, cobjs = load()
    for k in unobtainable_cookpot(cobjs, items):
        print(k, cobjs[k]["edid"], "ours" if cobjs[k]["ours"] else "")
    bad = unobtainable_ours(cobjs, items)
    for k in bad:
        print("OURS, ingredient with no source:", k, cobjs[k]["edid"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
