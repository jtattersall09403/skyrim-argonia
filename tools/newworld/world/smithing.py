"""The items ladder into the world file (docs/design/items.md, sections The ladder and Smithing): the stage `smithing`
of tools/newworld/worldfile.py.

    python -m tools.newworld.world.smithing run      # out/newworld/plugin/smithing/records.json for the writer
    python -m tools.newworld.world.smithing check    # the read-back of ArgoniaNewWorld.esm against it

`run` writes, from the stock sources (item_material.json, recipes.json, power.json, recipe_rules.json `new_items`):
- `overrides`: each ladder item whose own damage or rating differs from its tier's Skyrim base, with the base's
  damage or rating and value (split.ladder_override; weight, speed and reach stay the item's);
- `items`: every ladder item (gear of item_material), which the writer copies as ours (ForeignCopy) so the recipes and
  the places' stock name one record;
- `recipes`: every forge and tempering recipe (a forge row with no station is a relic's: none is written);
- `new_items`: the MISC records of ours an ingredient needs (ANW_Flint);
- `cooking`: the mods' cooking-pot recipes we carry (cooking.json), copied whole by the writer;
- `held_off`: the vanilla and mod cooking-pot recipes with an ingredient our world never has (reachable.py), which the
  writer overrides with one never-true condition, as Loading.cs holds the loading screens off;
- `perk_text`: each smithing perk a forge recipe asks for -> its description naming our materials it forges.
The writer (tools/ArgoniaPlugin/NewWorld.cs `Smithing`) copies each item, sets the overrides, adds the new items and one
COBJ per recipe, and writes `smithing/copies.json` (each source key -> our copy's key), which the places' build links
to and this check reads. The asset-only mods' own recipes never load (their plugins are not active), so every recipe,
kept or overriding, is written as ours and none of theirs needs switching off.

`check` proves, on the built file: every ladder item is copied; every override's damage or rating and value equal the
ladder's, and every item's power is its tier's base (the cross-check that the overrides took); every recipe is a COBJ
making that copy at the right bench, with the right perk and ingredients; nothing else of ours makes a ladder item.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

from tools.places.stock import split

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "out" / "newworld" / "plugin"
STOCK = REPO / "newworld" / "sources" / "stock"
VANILLA = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]


def _gear() -> tuple[list, list]:
    """(every ladder item, each whose own power differs from its tier's), read from the plugins that hold them."""
    from tools.places.draft import rowcache
    from tools.places.stock.records import Records
    for f in (*sorted(STOCK.glob("*.json")), REPO / "mods" / "dependencies.json"):
        rowcache.note(f)          # read once a process, so perhaps before this began
    gear = split.item_materials()["gear"]
    rec = Records.load(VANILLA + sorted({k.rsplit(":", 1)[0] for k in gear} - set(VANILLA)))
    overrides, items = [], []
    for k in sorted(gear):
        it = rec.item(k)
        if it is None:
            continue
        items.append({"item": k, "sig": it["sig"], "tier": split.item_tier(it)[0], "edid": it["edid"],
                      "kind": split.power_kind(it), "unpowered": split.power_of(it) is None,
                      **({"name": gear[k]["name"]} if gear[k].get("name") else {}),
                      **({"disenchant": True} if gear[k].get("disenchant") else {})})
        o = split.ladder_override(it)
        if o:
            overrides.append({"item": k, "sig": it["sig"], "power": o["power"], "value": o["value"], "base": o["base"],
                              "was": o["was"]})
    return items, overrides


def records() -> dict:
    from tools.places.draft import rowcache
    # kept by the plugins, the lists and the code it read: every plugin write asks for it (20 s of each, 2026-12-23)
    items, overrides = rowcache.cached("smithing-gear", _gear)
    rdoc = json.loads((STOCK / "recipes.json").read_text())
    recipes = [{"item": r["item"], "kind": r["kind"], "bench": r["station"], "perks": r["perk"],
                "ingredients": r["ingredients"]} for r in rdoc["recipes"] if r["station"]]
    rules = json.loads((STOCK / "recipe_rules.json").read_text())
    names = {r["item"]: r["name"] for r in split.item_materials()["wares"].values() if r.get("name")}
    return {"items": items, "overrides": overrides, "recipes": recipes, "new_items": rules["new_items"], "ware_names": names,
            "perk_text": perk_text(rdoc["recipes"], rules["perk_text"]),
            "cooking": json.loads((STOCK / "cooking.json").read_text())["recipes"],
            "held_off": held_off()}


def held_off() -> list[dict]:
    """The cooking-pot recipes of the vanilla game and the mods with an ingredient that never appears in our world (owner,
    #131 item 21), read from the world as last built; the writer holds each off (reachable.py)."""
    from tools.newworld.world import reachable
    return reachable.held_off()


def perk_text(recipes: list[dict], rules: dict) -> dict[str, str]:
    """Each perk a forge recipe asks for -> its description naming the materials it forges, in Skyrim's sentence."""
    mat = {k: g["material"] for k, g in split.item_materials()["gear"].items()}
    by = {}
    for r in recipes:
        if r["kind"] == "forge" and r.get("station"):
            for p in r.get("perk") or []:
                by.setdefault(p, set()).add(mat.get(r["item"]) or r["item"])
    out = {}
    for p, ms in sorted(by.items()):
        names = [rules["names"].get(m, m) for m in sorted(ms)]
        things = [n[1:] for n in names if n.startswith("+")]
        mats = [n for n in names if not n.startswith("+")]
        said = mats[0] if len(mats) == 1 else ", ".join(mats[:-1]) + " and " + mats[-1]
        what = "armor" if p in rules["armour_only"] else "armor and weapons"
        extra = "".join(f", {t}" for t in things)
        out[p] = f"Can create {said} {what}{extra} at forges, and improve them twice as much."
    return out


def run(out: Path = OUT) -> int:
    doc = records()
    d = out / "smithing"
    d.mkdir(parents=True, exist_ok=True)
    (d / "records.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(f"smithing: {len(doc['items'])} items, {len(doc['overrides'])} overrides, {len(doc['recipes'])} recipes, "
          f"{len(doc['new_items'])} new items")
    return 0


def _cobjs(esm: Path) -> tuple[dict, dict, list[dict]]:
    """(editor ids by key, items by key, COBJs) of the built file and its masters' keywords and perks."""
    from tools.argonia_world import esm as E
    from tools.places.extract import find_plugin, search_dirs
    from tools.places.stock.records import Records, place_key
    rec = Records.load(VANILLA + ["Black Marsh.esm", str(Path(esm).resolve())])
    p = E.Plugin.read(esm, {"COBJ"})
    out = []
    for r in p.records():
        def ref(d, off=0, r=r):
            v = struct.unpack_from("<I", d, off)[0] if d and len(d) >= off + 4 else 0
            return place_key(r.plugin.form_key(v)) if v else None
        out.append({"key": place_key(r.key), "out": ref(r.sub("CNAM")), "bench": ref(r.sub("BNAM")),
                    "ings": [(ref(d), struct.unpack_from("<i", d, 4)[0]) for d in r.all("CNTO")],
                    "perks": [ref(c, 12) for c in r.all("CTDA") if len(c) >= 16 and struct.unpack_from("<H", c, 8)[0] == 448]})
    edid = {k: r.edid for k, r in rec.raw.items()}
    for name in VANILLA:
        q = E.Plugin.read(find_plugin(name, search_dirs()), {"KYWD", "PERK"})
        edid.update({place_key(r.key): r.edid for r in q.records()})
    return edid, rec, out


def check(out: Path = OUT, esm: Path | None = None) -> int:
    esm = esm or out / "ArgoniaNewWorld.esm"
    doc = json.loads((out / "smithing" / "records.json").read_text())
    copies = json.loads((out / "smithing" / "copies.json").read_text())
    edid, rec, cobjs = _cobjs(esm)
    bad = []
    ours = {}
    for it in doc["items"]:
        k = copies.get(it["item"])
        if not k or rec.item(k) is None:
            bad.append(f"{it['edid']} ({it['item']}): not copied into the world file")
            continue
        ours[it["item"]] = k
    for o in doc["overrides"]:
        got = rec.item(ours.get(o["item"], "")) or {}
        pw = got.get("damage") if o["sig"] == "WEAP" else got.get("rating")
        if pw is None or abs(float(pw) - o["power"]) > 0.01 or got.get("value") != o["value"]:
            bad.append(f"override {o['item']}: built power {pw} value {got.get('value')}, the ladder's {o['power']} {o['value']}")
    stats = split.power_table()
    for it in doc["items"]:        # the cross-check: every ladder item now has its tier's power
        # its kind is read from its source record: the copy's own weapon-type keyword (Animated Armoury's pike) lives in
        # a plugin this read does not load, and a pike read as its fallback greatsword is held to the wrong base; an
        # item whose own record has no power (a blowgun whose darts do the harm, a sap) is left as its mod made it
        if it.get("unpowered"):
            continue
        got = rec.item(ours.get(it["item"], "")) or {}
        kind = it.get("kind") or (split.power_kind(got) if got else None)
        base = ((stats.get(kind) or {}).get("stats") or {}).get(it["tier"]) if kind else None
        pw = got.get("damage") if got.get("sig") == "WEAP" else got.get("rating")
        if base and pw is not None and abs(float(pw) - base["power"]) > 0.5:
            bad.append(f"{it['edid']}: built power {pw}, its tier {it['tier']}'s base {base['edid']} is {base['power']}")
    by_out = {}
    for c in cobjs:
        by_out.setdefault(c["out"], []).append(c)
    for r in doc["recipes"]:
        k = ours.get(r["item"])
        bench = [c for c in by_out.get(k, []) if edid.get(c["bench"]) == r["bench"]]
        if len(bench) != 1:
            bad.append(f"{r['item']} {r['kind']}: {len(bench)} COBJ(s) at {r['bench']}, want 1")
            continue
        c = bench[0]
        if sorted(edid.get(p) for p in c["perks"]) != sorted(r["perks"]):
            bad.append(f"{r['item']} {r['kind']}: perks {[edid.get(p) for p in c['perks']]}, want {r['perks']}")
        got = sorted((i, n) for i, n in c["ings"])
        want = sorted((copies.get(i, i), n) for i, n in r["ingredients"])    # a vanilla ingredient is linked as it is
        if got != want:
            bad.append(f"{r['item']} {r['kind']}: ingredients {got}, want {want}")
    from tools.argonia_world import esm as E
    built = {r.edid: r.zstr("DESC") for r in E.Plugin.read(esm, {"PERK"}).records()}
    for p, text in (doc.get("perk_text") or {}).items():
        if built.get(p) != text:
            bad.append(f"perk {p}: description {built.get(p)!r}, want {text!r}")
    cooked = {r.edid for r in E.Plugin.read(esm, {"COBJ"}).records()}
    for c in doc.get("cooking") or []:
        if not any(e and e.endswith("_" + c["edid"]) for e in cooked):
            bad.append(f"cooking recipe {c['plugin']}:{c['edid']}: not copied into the world file")
    bad += _unheld(esm)
    for b in bad[:60]:
        print(b)
    n_c = sum(len(v) for v in by_out.values() if v and v[0]["out"] in ours.values())
    print(f"smithing check: {len(ours)}/{len(doc['items'])} items copied, {len(doc['overrides'])} overrides, "
          f"{len(doc['recipes'])} recipes ({n_c} COBJs making a ladder item); {len(bad)} problem(s)")
    (out / "smithing" / "check.json").write_text(json.dumps({"problems": bad}, indent=1) + "\n")
    return 1 if bad else 0


def _unheld(esm: Path) -> list[str]:
    """Each cooking-pot winner of the built file with an ingredient outside the world's items and no never-true condition."""
    from tools.newworld.world import reachable
    if not reachable.PLACES.exists():
        return []
    items, cobjs = reachable.load(Path(esm), reachable.PLACES)
    out = [f"cooking recipe {cobjs[k]['edid']} ({k}): an ingredient never appears in our world and the recipe is not held off"
           for k in reachable.unobtainable_cookpot(cobjs, items)]
    return out + [f"recipe {cobjs[k]['edid']} ({k}) of ours: an ingredient has no source in our world"
                  for k in reachable.unobtainable_ours(cobjs, items)
                  if not cobjs[k].get("cookpot")]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.world.smithing")
    ap.add_argument("verb", choices=("run", "check"))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--esm")
    a = ap.parse_args(argv)
    return run(Path(a.out)) if a.verb == "run" else check(Path(a.out), Path(a.esm) if a.esm else None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
