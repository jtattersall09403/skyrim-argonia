"""No two people of a place in the same clothes: each further wearer of a set given another of what they may wear.

A set is the garment, footwear, gloves and headgear somebody has on; jewellery and a knife do not tell two people
apart across a street. A place's guards in their issue are left as they are. A person whose set another already wears
gets the least worn garment of their own station (made for their race, else for every race) with footwear, gloves and,
last, a hat of the table `item_material.json` `gear`, never above their means, such that nobody else has that set; the person's other things
stay. Run after any row of a person's clothes is written, by hand or by the derive.

    python -m tools.places.stock.apart <place> [--write]
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

from tools.places.stock import dress, split

ROOT = Path(__file__).resolve().parents[3]
SOURCES = ROOT / "newworld" / "sources" / "stock" / "places"
SLOT = {0x4: "body", 0x80: "feet", 0x8: "hands", 0x1: "head", 0x2: "head", 0x1000: "head"}
STATION = (0.4, 2.5)     # a garment of the same station: worth from this much to that much of the one it replaces ...
PLAIN = 5                # ... or both this cheap


def slot_of(it: dict) -> str | None:
    return next((n for bit, n in SLOT.items() if (it.get("slots") or 0) & bit), None)


def worn(row: dict, items: dict[str, dict]) -> dict[str, str]:
    """{slot: item} of the clothes somebody has on."""
    return {s: i["item"] for i in row.get("items") or [] if i.get("worn") and (s := slot_of(items.get(i["item"]) or {}))}


def seen(r: dict, w: dict[str, str], kept) -> tuple:
    """The whole set somebody is seen in: the worn rows `w` and what they keep of the person they copy (`kept`), as
    the build dresses them."""
    return tuple(sorted({*w.values(), *kept(r, w)}))


def sames(rows: list[dict], items: dict[str, dict], guards: set[str], kept=lambda r, w: ()) -> list[list[str]]:
    """The people of each set of clothes that more than one of them wears."""
    by = collections.defaultdict(list)
    for r in rows:
        if r["person"] not in guards and (w := worn(r, items)):
            by[seen(r, w, kept)].append(r["person"])
    return [v for v in by.values() if len(v) > 1]


def _near(a: dict, b: dict, slot: str) -> bool:
    """Whether `a` suits the station `b` shows; plain shoes, gloves or a hat go with any garment."""
    x, y = a.get("value") or 0, b.get("value") or 0
    if slot != "body" and x <= PLAIN:
        return True
    return max(x, y) <= PLAIN or STATION[0] * y <= x <= STATION[1] * y


def _choices(person, now: dict[str, str], items: dict[str, dict], gear: dict) -> dict[str, list[str]]:
    """{slot: what the person may wear there}: their race's pieces and every race's, plain, of their own station."""
    out = collections.defaultdict(list)
    for k, g in sorted(gear.items()):
        it = items.get(k)
        if not it or g.get("never") or (it.get("ench") and not g.get("disenchant")) or not dress.may_wear(g, person) \
                or not {person.race_id, "*"} & set(g.get("races") or []) or "ArmorClothing" not in it.get("keywords", []):
            continue
        s = slot_of(it)
        ref = items.get(now.get(s) or now.get("body") or "") or {}
        if s and (g.get("office") is None or k in now.values()) and _near(it, ref, s):
            out[s].append(k)
    return out


def settle(rows: list[dict], persons: dict, items: dict[str, dict], guards: set[str], gear: dict | None = None,
           within=lambda who, key: True, kept=lambda r, w: (), fits=lambda who, key: True) -> tuple[list, list]:
    """Change the rows in place. `within(person, item)`: whether the thing is within their means; `fits`: whether it is
    whole on their body (a worn piece that is not is changed too); `kept(row, worn)`: what they keep of their base's outfit. Returns ([(person, {slot: item} before, after)], [people nothing could be found for])."""
    gear = split.item_materials()["gear"] if gear is None else gear
    taken, uses, late = set(), collections.Counter(), []
    for r in rows:
        if r["person"] in guards or not (w := worn(r, items)):
            continue
        key = seen(r, w, kept)
        if key in taken or not all(fits(r["person"], k) for k in w.values()):
            late.append(r)
        else:
            taken.add(key)
            uses.update([w.get("body")])
    changed, short = [], []
    for r in late:
        now = worn(r, items)
        may = collections.defaultdict(list, {s: [k for k in ks if within(r["person"], k) and fits(r["person"], k)]
                                             for s, ks in _choices(persons[r["person"]], now, items, gear).items()})
        race = persons[r["person"]].race_id      # what is made for their own people first, then what every race wears
        bodies = sorted({*may["body"], *([now["body"]] if "body" in now and fits(r["person"], now["body"]) else [])},
                        key=lambda k: (race not in ((gear.get(k) or {}).get("races") or []), uses[k], k != now.get("body"), k))
        got = next((new for hat in [None, *may["head"]] for b in bodies for glove in [None, *may["hands"]]
                    for f in sorted({*may["feet"], *([now["feet"]] if "feet" in now and fits(r["person"], now["feet"]) else [])}, key=lambda k: (k != now.get("feet"), k)) or [None]
                    if seen(r, (new := {s: k for s, k in (("body", b), ("feet", f), ("hands", glove), ("head", hat)) if k}), kept)
                    not in taken), None)
        if got is None:
            short.append(r["person"])
            continue
        taken.add(seen(r, got, kept))
        uses.update([got["body"]])
        gone = set(now.values()) - set(got.values())
        r["items"] = [i for i in r["items"] if not (i.get("worn") and i["item"] in gone)]
        trade = getattr(persons[r["person"]], "trade", "") or "resident"
        at = next((n for n, i in enumerate(r["items"]) if not i.get("worn")), len(r["items"]))
        r["items"][at:at] = [{"item": k, "count": 1, "worn": True,
                              "why": f"{trade}: {items[k]['name'] or items[k]['edid']} (plain dress of their station, in a set nobody else of the place wears)"}
                             for k in got.values() if k not in now.values()]
        changed.append((r["person"], now, got))
    return changed, short


def base_kept(wearers: dict[str, dict], keys):
    """`kept(row, worn)`: the clothes a person keeps of the person they copy, in the slots their own rows leave free (the
    stock plan's rule: a pair of sandals nobody wrote down makes two sets one); nothing on a machine without the
    player's files."""
    from tools.places import wornmesh
    try:
        gear = wornmesh.Gear(wornmesh._plugins(set(keys) | {p["base"] for p in wearers.values() if p.get("base")})).keywords()
    except FileNotFoundError:
        return lambda r, w: ()
    known: dict = {}

    def kept(r, w):
        k = r["person"], tuple(sorted(w.values()))
        if k not in known:
            got = wornmesh.outfit_items(gear, (wearers.get(k[0]) or {}).get("base"), list(k[1]))
            known[k] = tuple(x for x in got if slot_of(gear.rec.item(x) or {}))
        return known[k]
    return kept


def whole_on(wearers: dict[str, dict], keys):
    """`fits(person, item)`: the piece has both its weight meshes on that person's race and sex (farm boots 2 have none for a
    woman's thin end); true of everything on a machine without the player's files."""
    from tools.places import bodypair, wornmesh
    from tools.places.assets.resolve import Resolver
    try:
        gear, find = wornmesh.Gear(wornmesh._plugins(set(keys))), Resolver(derived=None)
    except FileNotFoundError:
        return lambda who, key: True
    known: dict = {}

    def fits(who, key):
        k = key, wearers[who]["race"], wearers[who]["female"]
        if k not in known:
            known[k] = not any(bodypair.missing(find, m) for m in bodypair.addon_meshes(gear, *k))
        return known[k]
    return fits


def load_items(keys) -> dict[str, dict]:
    from tools.places.stock.plan import plugins_of
    from tools.places.stock.records import Records
    rec = Records.load(plugins_of(keys))
    return {k: it for k in keys if (it := rec.item(k))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.stock.apart", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--write", action="store_true")
    o = ap.parse_args(argv)
    from tools.places.stock.rules import Place, _cap
    P, src = Place(o.place), SOURCES / f"{o.place}.json"
    text = src.read_text(encoding="utf-8")
    doc = json.loads(text)
    rows = doc.get("possessions") or []
    guards = {k for k, r in P.folk.items() if r.get("role") == "guard"}
    gear = split.item_materials()["gear"]
    items = load_items({i["item"] for r in rows for i in r["items"] if i.get("worn")} | set(gear))
    from tools.places.wornmesh import people_gear
    folk = people_gear(o.place)
    fits, kept = whole_on(folk, set(gear) | set(items)), base_kept(folk, set(gear) | set(items))
    same = sames(rows, items, guards, kept)
    changed, short = settle(rows, P.persons, items, guards, gear,
                            lambda who, k: k in P.items and P.tier(k) <= _cap(P, f"person {who}"), kept, fits)
    name = {k: r["name"] for k, r in P.folk.items()}
    for who, a, b in changed:
        print(f"  {name.get(who, who)}: {', '.join(items[k]['edid'] for k in a.values())} -> {', '.join(items[k]['edid'] for k in b.values())}")
    for who in short:
        print(f"  {name.get(who, who)}: nothing left that nobody wears: add their people's clothes to item_material.json gear")
    print(f"{o.place}: {len(same)} sets of clothes worn by more than one, {len(changed)} people dressed apart, {len(short)} left")
    if o.write and changed:
        indent = next((len(x) - len(x.lstrip()) for x in text.splitlines()[1:2]), None)
        src.write_text(json.dumps(doc, ensure_ascii=False, indent=indent or None) + "\n", encoding="utf-8")
    return 1 if short else 0


if __name__ == "__main__":
    raise SystemExit(main())
