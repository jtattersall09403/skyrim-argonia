"""Every item we sell, set out or hand out shows a model in the menus and on the ground: an armour's world model
(MOD2, the `_go`/`gnd` nif Skyrim.esm gives every ARMO, e.g. ArmorIronCuirass 012E49 cuirasslightgnd.nif), any other
item's MODL, whose file the NewWorld card holds. An item whose own record has none takes the model
newworld/sources/own/ground_models.json gives it (written by tools/ArgoniaPlaces/Build/GroundModels.cs).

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
    if own().get(key, {}).get("model"):
        return own()[key]["model"], "ground_models.json"
    b = catalogue().get(key)
    return (b or {}).get("model"), "its record"


def faults(place: str | None = None, exists=None) -> list[str]:
    """One line per item we use with no model whose file exists. `exists(model)` defaults to the NewWorld card."""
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
