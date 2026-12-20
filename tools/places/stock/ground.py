"""Every item we sell, set out or hand out shows a model in the menus and on the ground: an armour's world model
(MOD2, the `_go`/`gnd` nif Skyrim.esm gives every ARMO, e.g. ArmorIronCuirass 012E49 cuirasslightgnd.nif), any other
item's MODL, whose file the NewWorld card holds. An item whose own record has none takes the model
newworld/sources/own/ground_models.json gives it (written by tools/ArgoniaPlaces/Build/GroundModels.cs).

A weapon or armour whose mesh carries no inventory marker (BSInvMarker) and whose drawn shapes are all turned half
round about their long axis shows in those menus as a small dark speck high right of centre (the Argonian Sword,
shadowscale/shadowsword.nif, helstrom F136); `inv_defect` finds one, and a mesh so found is listed in
newworld/sources/own/still_models.json "inv", whose copy (tools/newart/still.py) carries the iron sword's marker.

`python -m tools.places.stock.ground` lists every failing item with its plugin, form id, name and where we use it."""
from __future__ import annotations

import functools
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DB = REPO / "newworld" / "story" / "data" / "db"
STOCK = REPO / "newworld" / "sources" / "stock" / "places"
OWN = REPO / "newworld" / "sources" / "own" / "ground_models.json"
CATALOGUE = next((r / "out" / "places" / "catalogue" / "bases.jsonl" for r in (REPO, Path.home() / "skyrim-argonia")
                  if (r / "out" / "places" / "catalogue" / "bases.jsonl").exists()),
                 REPO / "out" / "places" / "catalogue" / "bases.jsonl")
ITEM_TYPES = {"ARMO", "WEAP", "MISC", "BOOK", "INGR", "ALCH", "KEYM", "SCRL", "SLGM", "AMMO", "LIGH"}
KEY = re.compile(r"([\w .'&\[\]-]+\.es[mpl]):([0-9A-Fa-f]{6})")


@functools.lru_cache(maxsize=1)
def catalogue() -> dict[str, dict]:
    out = {}
    with open(CATALOGUE, encoding="utf-8") as f:
        for line in f:
            b = json.loads(line)
            if b.get("type") in ITEM_TYPES:
                out[b["key"]] = b
    return out


def own() -> dict[str, dict]:
    return json.loads(OWN.read_text(encoding="utf-8"))["items"]


def uses(place: str | None = None) -> dict[str, set[str]]:
    """{item id: {where we use it}} from the db's sold, held, stocked and issued rows, the stock sources and the
    quest and scene files."""
    u: dict[str, set[str]] = defaultdict(set)
    for table, what in (("trader_item", "sold"), ("person_item", "carried"), ("stock_container_item", "in a container"),
                        ("stock_loose", "set out")):
        for line in (DB / f"{table}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            pid = r.get("place_id") or str(r.get("person_id", "")).split(".")[0]
            if place in (None, pid):
                u[r["item_id"]].add(f"{pid}: {what}")
    for f in sorted(STOCK.glob("*.json")):
        if place in (None, f.stem):
            from tools.places.stock.reach import stock_rows   # what the place holds, never its `taken_out`
            for r in stock_rows(json.loads(f.read_text(encoding="utf-8"))):
                u[r["item"]].add(f"{f.stem}: {r['holder']}")
    if place is None:
        for f in sorted((REPO / "newworld" / "story").glob("[qs]*/**/*.yaml")):
            for m in KEY.finditer(f.read_text(encoding="utf-8")):
                u[f"{m[1].strip()}:{m[2].upper()}"].add(f"{f.relative_to(REPO)}")
    return u


def model_of(key: str) -> tuple[str | None, str]:
    """(the model the menus show, where it comes from)."""
    if key in own():
        return own()[key]["model"], "ground_models.json"
    b = catalogue().get(key)
    if b is None:   # a plugin the catalogue never indexed (the spell mods' tomes): its record's own MODL
        return record_model(key), "its record"
    return b.get("model"), "its record"


@functools.lru_cache(maxsize=None)
def _plugin_records(plugin: str) -> dict:
    from tools.places.stock.records import Records
    try:
        return Records.load([plugin]).raw
    except FileNotFoundError:
        return {}


@functools.lru_cache(maxsize=None)
def record_model(key: str) -> str | None:
    """The world model of an item the catalogue lacks, read from its plugin (MODL; an armour's ground model is MOD2,
    which this does not read, so an armour stays unjudged here and fails as having none)."""
    rec = _plugin_records(key.rsplit(":", 1)[0]).get(key)
    if rec is None or rec.sig == "ARMO":
        return None
    return (rec.zstr("MODL") or "").lower() or None


def inv_defect(data: bytes) -> str | None:
    """Why the menus would show this mesh as a speck, or None: no BSInvMarker on its root and every drawn shape turned
    half round about its long axis (its rotation's x and z diagonals negative)."""
    import struct
    from tools.newart.still import _blocks, marker_of
    if marker_of(data) is not None:
        return None
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    turned = []
    for i, t in enumerate(idx):
        if types[t] not in ("BSTriShape", "NiTriShape", "BSDynamicTriShape"):
            continue
        b = blocks[i]
        ne = struct.unpack_from("<I", b, 4)[0]
        o = 8 + 4 * ne + 4                              # name, extra data, controller, then the flags
        if struct.unpack_from("<I", b, o)[0] & 1:       # hidden
            continue
        rot = struct.unpack_from("<9f", b, o + 4 + 12)  # after the flags: translation, then the rotation
        turned.append(rot[0] < 0 and rot[8] < 0)
    if turned and all(turned):
        return "no inventory marker and every drawn shape turned half round: the menus show a speck"
    return None


def _read_mesh(m: str) -> bytes | None:
    try:
        from tools.places.assets.resolve import default, norm
        return default().read(norm(m, "meshes"))
    except Exception:   # no held meshes on this machine
        return None


def faults(place: str | None = None, exists=None, read=_read_mesh) -> list[str]:
    """One line per item we use with no model whose file exists, or a weapon or armour whose mesh the menus show as
    a speck (`inv_defect`) and still_models.json "inv" does not mark. `exists(model)` defaults to the NewWorld card,
    `read(model)` to the held file (None: not judged)."""
    from tools.newart import still
    marked = {m.replace("\\", "/").lower() for m in still.marks()}
    if exists is None:
        from tools.places.assets.resolve import default, norm
        exists = lambda m: default().where(norm(m, "meshes")) is not None  # noqa: E731
    items = {json.loads(x)["id"] for x in (DB / "item.jsonl").read_text(encoding="utf-8").splitlines()}
    cat = catalogue()
    bad = []
    for key, where in sorted(uses(place).items()):
        b = cat.get(key)
        if key not in items and (b is None or key not in own() and b.get("type") not in ITEM_TYPES):
            continue   # not an item (a person, a static, a door) named in a quest or scene
        m, src = model_of(key)
        if m and exists(m):
            kind = (cat.get(key) or {}).get("type")
            if kind in ("WEAP", "ARMO") and m.replace("\\", "/").lower() not in marked:
                data = read(m)
                why = data and inv_defect(data)
                if why:
                    bad.append(f"inventory speck: {key} {(cat.get(key) or {}).get('edid', '?')} \"{(cat.get(key) or {}).get('name', '?')}\" "
                               f"mesh {m}: {why}; mark it in newworld/sources/own/still_models.json \"inv\" "
                               f"(tools/newart/still.py); used: {'; '.join(sorted(where)[:6])}")
            continue
        name = (own().get(key) or b or {}).get("name") or "?"
        edid = (own().get(key) or b or {}).get("edid") or "?"
        why = f"model {m} ({src}) is not on the NewWorld card" if m else "no world model in its record, none in ground_models.json"
        bad.append(f"ground model: {key} {edid} \"{name}\": {why}; used: {'; '.join(sorted(where)[:6])}"
                   f"{f' (+{len(where) - 6} more)' if len(where) > 6 else ''}")
    return bad


def main(argv: list[str]) -> int:
    bad = faults(argv[0] if argv else None)
    for b in bad:
        print(b)
    print(f"{len(bad)} item(s) we use with no model in the menus or on the ground")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
