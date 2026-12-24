"""The measurable part of stocking a place: a first stock source, every row with its reason, for the place-stock
skill to read, correct and complete by hand.

    python -m tools.places stock derive <place_id> [--out DIR] [--to PATH]

Writes the shape of `newworld/sources/stock/places/<place_id>.json` (contract: docs/design/place-studio.md, Stock)
to --to (default out/places/stock/<place_id>.derived.json; never the source file itself). From:
- the split (classify): which containers are significant, and what the source held that is taken out;
- the place's facts in the database: its wealth band and ceiling (place_wealth), danger, culture, goods (place_good)
  and promises (place_give); each person's role, household and wealth band (person);
- the scale (scale.json): tier materials, gold, locks, security, budgets, traders, provenance;
- the road tables, for provenance: the road distance to the nearest place that makes a thing, or to an import gate.
A row of the stock source that holds the owner's own words (a reason or note at the statement tier OWNER_STATED,
which the studio's edits write) is never overwritten: it stands in the draft as it is, and the difference is reported.
Variety comes from facts, never from dice: a household's size sets where in its band's gold range its savings fall,
a person's trade picks their tool, and every choice of a base is the first by value and key among those that fit.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import heapq
import re
import json
from collections import defaultdict
from pathlib import Path

from tools.argonia_world import db
from tools.places.stock import dress, reach, split
from tools.places.stock.classify import classify
from tools.places.stock.place import Place

ARMOUR_SLOTS = ("ArmorCuirass", "ArmorBoots", "ArmorGauntlets", "ArmorHelmet")
ROLE_WEAPON = {"guard": "WeapTypeSword", "smith": "WeapTypeWarhammer", "boatman": "WeapTypeDagger",
               "carter": "WeapTypeDagger",
               "resident": "WeapTypeDagger", "merchant": "WeapTypeDagger", "apothecary": "WeapTypeDagger",
               "spell-trader": "WeapTypeDagger", "innkeeper": "WeapTypeDagger"}
TRADER_LISTS = {  # what a trader kind sells: (slot or kind, types) at each tier from T1 to the place's best
    "trader-blacksmith": [("weapon", ("WeapTypeSword", "WeapTypeDagger", "WeapTypeWarAxe", "WeapTypeMace")),
                          ("armour", ("ArmorCuirass", "ArmorBoots", "ArmorGauntlets", "ArmorHelmet", "ArmorShield"))],
    "trader-general": [("weapon", ("WeapTypeDagger", "WeapTypeBow")), ("soul-gem", ()), ("potion", ("RestoreHealth",))],
    "trader-apothecary": [("potion", ("RestoreHealth", "RestoreMagicka", "RestoreStamina"))],
}




def _table_keys() -> frozenset:
    """The items the stock tables hold (items.json): a guard is issued only what a person_item row can name."""
    global _TABLE
    if _TABLE is None:
        p = split.STOCK / "items.json"
        _TABLE = frozenset(i["id"] for i in json.loads(p.read_text(encoding="utf-8"))["items"]) if p.exists() else frozenset()
    return _TABLE


_TABLE = None


@functools.lru_cache(maxsize=1)
def ladder_records():
    """The records of every item the ladder files (item_material.json `gear`), or None where its plugins are not
    on this machine."""
    keys = list(split.item_materials()["gear"])
    plugins = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
    plugins += sorted({k.rsplit(":", 1)[0] for k in keys} - set(plugins))
    try:
        from tools.places.stock.records import Records
        return Records.load(plugins)
    except FileNotFoundError:
        return None


def _plain(it: dict) -> bool:
    """A garment to issue: not one its row bars (item_material `never`), and unenchanted in our game, by its record or
    because our copy of it is cleared (`disenchant`)."""
    row = split.item_materials()["gear"].get(it["key"]) or {}
    return not row.get("never") and (not it["ench"] or bool(row.get("disenchant")))


class Picker:
    """Gear from the material ladder (docs/design/items.md): the first item of a tier, slot and type whose material of
    ours the place reaches, the tier's own materials in the ladder's order (scale.json tiers), Black Marsh pieces
    (item_material) before Skyrim's own, then by value and key; unenchanted, named, never a never material. Other
    things (jewellery, gems, soul gems, potions) by editor id."""

    BAND = ("common", "uncommon", "rare", "situational", "ruin", "unique", "never")

    def __init__(self, rec, scale, reach: dict | None = None, ladder=None, region: dict | None = None):
        self.rec, self.scale, self.reach, self.region = rec, scale, reach, region or {}
        self.none_groups: set[str] = set()       # groups the place's expected mix holds at 0% (a tribal camp's metal)
        self.words = [w.lower() for w in scale["never"]["edid_words"]]
        self.order = split.ladder()          # {(tier, slot): materials}: the ladder, derived from each material's tier
        self.by_edid = {}
        self.items = []
        seen = set()
        for r in (ladder, rec):
            for k, raw in (r.raw.items() if r else []):
                if raw.sig in ("WEAP", "ARMO", "MISC", "SLGM", "ALCH") and k not in seen:
                    it = r.item(k)
                    if it and (it["name"] or k in split.item_materials()["gear"]):
                        seen.add(k)
                        self.items.append(it)
                        self.by_edid.setdefault(it["edid"], it)

    def ok(self, it) -> bool:
        """Unenchanted, of a material of ours that is no never material and that the place reaches, and no creature's
        or quest's own piece."""
        e = (it["edid"] or "").lower()
        mid = split.material_of(it)[0]
        if it["ench"] or mid is None or split.never_reason(it, self.scale) or split.misfiled(it):
            return False
        # a mod's piece is issued only when the ladder files it (item_material); Skyrim's own gear by its keyword
        if it["key"].rsplit(":", 1)[0] not in VANILLA_PLUGINS and it["key"] not in split.item_materials()["gear"]:
            return False
        if self.reach is not None and not self.reach.get(mid, (False,))[0]:
            return False
        if self.region.get(mid) == "absent" or split.materials()["materials"][mid]["group"] in self.none_groups:
            return False
        return not re.match(r"^(dlc\d)?cr[a-z]", e) and "nonplayable" not in e and \
            not e.startswith(("dun", "mq", "ms", "da", "tg", "db", "cw", "mg", "c0"))

    def whose(self, it, person=None, place_id: str | None = None) -> bool:
        """The piece is this wearer's to wear (dress.may_wear), or with no wearer the place's to hold (dress.may_stock):
        a people's or an office's gear, weapons and armour as much as clothes, only for its own."""
        row = split.item_materials()["gear"].get(it["key"])
        if not row:
            return True
        return dress.may_wear(row, person) if person is not None else dress.may_stock(row, place_id)

    def gear(self, tier: str, slot: str, typ: str, prefer: list[str] | None = None, person=None,
             place_id: str | None = None) -> dict | None:
        """The ladder's first piece of `slot` (weapon, heavy, light, shield) with keyword `typ` (WeapTypeDagger,
        ArmorCuirass) at `tier`, else at the nearest tier below, that is the wearer's or the place's (`whose`): a trade
        kit's preferred materials first, then the region's local ones, then the tier's own order."""
        rank = [t["id"] for t in self.scale["tiers"]]
        for t in reversed(rank[:rank.index(tier) + 1]):
            base = self.order.get((t, slot), [])
            local = [m for m in base if self.region.get(m) == "local"]
            order = list(dict.fromkeys([m for m in prefer or [] if m in base] + local + base))
            fit = [i for i in self.items if typ in i["keywords"] and split.slot_of(i) == slot and self.ok(i)
                   and split.item_tier(i, self.scale)[0] == t and split.material_of(i)[0] in order
                   and self.whose(i, person, place_id)]
            if fit:
                return min(fit, key=lambda i: (order.index(split.material_of(i)[0]),
                                               i["key"] not in split.item_materials()["gear"],
                                               i["key"].rsplit(":", 1)[0] in VANILLA_PLUGINS, i["value"], i["key"]))
        return None

    def clothing(self, materials: list[str], person, band_rank: int, top_rank: int = 5,
                 taken: set | None = None) -> dict | None:
        """A person's one worn outfit: a body piece of clothing filed under the first of `materials` that has one the
        wearer's race fits (item_material `races`: the pieces made for the race first, then those every race wears,
        Skyrim's own) and that is the wearer's to wear (dress.may_wear: a people's or an office's garment only for
        its own; a person's own people's or office's garments before neutral ones), cheapest for the poorest band and dearer up
        the bands. With `taken` (the garments already given in the place), the piece is one of the alternatives near
        the band's, chosen by a stable hash of the person's id and not one already taken while another is free; the
        garment is added to `taken`."""
        race = person.race_id
        gear = split.item_materials()["gear"]
        for m in materials:
            body = [i for i in self.items if i["sig"] == "ARMO" and "ArmorClothing" in i["keywords"]
                    and (i.get("slots") or 0) & 0x4 and _plain(i) and split.material_of(i)[0] == m
                    and i["key"] in gear and gear[i["key"]].get("races")]
            for races in ([race], ["*"]):
                pool = sorted((i for i in body if set(gear[i["key"]]["races"]) & set(races)
                               and dress.may_wear(gear[i["key"]], person)), key=lambda i: (i["value"], i["key"]))
                rest = pool
                pool = [i for i in pool if gear[i["key"]].get("people") in dress.peoples_of(person)
                        or gear[i["key"]].get("office")] or pool     # may_wear has settled whose office it is
                if pool:
                    centre = min(len(pool) - 1, (max(band_rank, 1) - 1) * len(pool) // top_rank)
                    if taken is None:
                        return pool[centre]
                    # the band's neighbours first, then the rest of the alternatives, the nearest to the band first
                    order = sorted(range(len(pool)), key=lambda j: (abs(j - centre) > 3, j))
                    near = [pool[j] for j in order if abs(j - centre) <= 3]
                    far = [pool[j] for j in order if abs(j - centre) > 3]
                    h = int(hashlib.sha256(str(person.id).encode()).hexdigest(), 16)
                    more = [i for i in rest if i not in pool]     # the other garments the wearer may wear
                    for group in (near, far, more):
                        free = [i for i in group if i["key"] not in taken]
                        if free:
                            got = free[h % len(free)]
                            taken.add(got["key"])
                            return got
                    return near[h % len(near)]
        return None

    def trimmings(self, person) -> list[list[dict]]:
        """What sets two wearers of one garment apart: every choice of the plain cloth footwear, gloves and headgear
        made for the person's race and neutral of people and office (item_material gear), nothing first, headgear last
        (it hides the face)."""
        gear, by = split.item_materials()["gear"], {"feet": [], "hands": [], "head": []}
        slot = {0x80: "feet", 0x8: "hands", 0x1: "head", 0x2: "head", 0x1000: "head"}
        for i in sorted(self.items, key=lambda i: i["key"]):
            g = gear.get(i["key"]) or {}
            if (i["sig"] == "ARMO" and "ArmorClothing" in i["keywords"] and not (i.get("slots") or 0) & 0x4 and _plain(i)
                    and person.race_id in (g.get("races") or []) and not g.get("people") and dress.may_wear(g, person)):
                at = next((n for b, n in slot.items() if (i.get("slots") or 0) & b), None)
                if at:
                    by[at].append(i)
        return [[x for x in (f, h, c) if x] for c in [None, *by["head"]] for h in [None, *by["hands"]] for f in [None, *by["feet"]]]

    def issue_piece(self, materials: list[str], slot: str, cap: str, person=None) -> dict | None:
        """A guard's piece of armour for `slot` (an armour keyword): the first of `materials` (in order) with an
        unenchanted piece of the ladder at or below tier `cap` that is the guard's to wear, its best tier, then
        cheapest."""
        rank = {t["id"]: t["rank"] for t in self.scale["tiers"]}
        for m in materials:
            fit = [i for i in self.items if i["sig"] == "ARMO" and slot in i["keywords"] and self.ok(i)
                   and i["key"] in _table_keys()
                   and split.material_of(i)[0] == m and rank[split.item_tier(i, self.scale)[0]] <= rank[cap]
                   and self.whose(i, person)]
            if fit:
                return min(fit, key=lambda i: (-rank[split.item_tier(i, self.scale)[0]], i["value"], i["key"]))
        return None

    def edid(self, e: str) -> dict | None:
        return self.by_edid.get(e)

    def potion(self, effect: str, grade: int) -> dict | None:
        for g in range(grade, 0, -1):
            it = self.by_edid.get(f"{effect}{g:02d}")
            if it:
                return it
        return None


VANILLA_PLUGINS = {"Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"}
SMITH_WARES = {"trader-blacksmith": None, "trader-general": {"hide-and-leather", "timber-and-stone"}}
WARE_COUNT = {"made here": 5, "the region's": 3, "binding": 6}


def our_item_key(new_key: str) -> str | None:
    """`new:<edid>` -> `ArgoniaNewWorld.esm:<id>`, from the world's form id ledger (None before the id is taken)."""
    ids = json.loads((split.STOCK.parent / "world_formids.json").read_text())["ids"]["base"]
    v = ids.get(f"smithing-{new_key}")
    return f"ArgoniaNewWorld.esm:{int(v, 16):06X}" if v else None


def smithing_wares(w, pid: str, region_id: str, give_kind: str) -> list[dict]:
    """The smithing ingredients a trader sells (recipe_ingredient, item_good): a smith every ingredient whose good the
    place makes or its region lists among its goods, a general trader the leather and wood of those; leather strips,
    every recipe's binding, wherever either trades. Fixed counts by where the good comes from (made here, the
    region's), never a roll (decision 0035)."""
    if give_kind not in SMITH_WARES:
        return []
    goods_here = {g.good_id for g in w.rows("place_good", place_id=pid) if g.relation == "makes"}
    goods_region = {g.good_id for g in w.rows("region_good", region_id=region_id)}
    only = SMITH_WARES[give_kind]
    binding = json.loads((split.STOCK / "recipe_rules.json").read_text())["binding"]["item"]
    ware = {r.item_id: r.good_id for r in w.rows("item_good")}
    used = sorted({r.ingredient for r in w.rows("recipe_ingredient")})
    new = {f"new:{n['edid']}": n for n in json.loads((split.STOCK / "recipes.json").read_text())["new_items"]}
    out = []
    for k in used:
        if k.startswith("new:"):            # a new item of ours is sold under its key in our world file, by its `good`
            n = new.get(k)
            key = our_item_key(k) if n and n.get("good") else None
            if key:
                ware[key] = n["good"]
                k = key
        g = ware.get(k)
        if g is None or (only is not None and g not in only):
            continue
        if k == binding:
            out.append({"item": k, "count": WARE_COUNT["binding"], "why": "leather strips, every recipe's binding"})
        elif g in goods_here:
            out.append({"item": k, "count": WARE_COUNT["made here"], "why": f"a smithing ingredient made here ({g})"})
        elif g in goods_region:
            out.append({"item": k, "count": WARE_COUNT["the region's"], "why": f"a smithing ingredient of the region ({g})"})
    return out


def road_km(w, pid: str) -> dict[str, float]:
    """Shortest road distance in km from the place to every place on the road graph."""
    node_place = {n.id: n.place_id for n in w.rows("road_node")}
    adj = defaultdict(list)
    for r in w.rows("road"):
        adj[r.from_node_id].append((r.to_node_id, r.length_m / 1000))
        adj[r.to_node_id].append((r.from_node_id, r.length_m / 1000))
    start = [n for n, p in node_place.items() if p == pid]
    dist = {n: 0.0 for n in start}
    q = [(0.0, n) for n in start]
    while q:
        d, n = heapq.heappop(q)
        if d > dist.get(n, 1e9):
            continue
        for m, l in adj[n]:
            if d + l < dist.get(m, 1e9):
                dist[m] = d + l
                heapq.heappush(q, (d + l, m))
    out: dict[str, float] = {}
    for n, d in dist.items():
        p = node_place.get(n)
        if p and d < out.get(p, 1e9):
            out[p] = d
    return out


def derive(p: Place) -> dict:
    sc = split.scale()
    w = db.open("newworld")
    pid = p.place_id
    tiers = {t["id"]: t for t in sc["tiers"]}
    rank = {t["id"]: t["rank"] for t in sc["tiers"]}
    tier_of = {t["rank"]: t["id"] for t in sc["tiers"]}
    pw = w.get("place_wealth", pid)
    place = w.get("place", pid)
    ceiling, open_tier = pw.ceiling_tier_id, pw.open_tier_id
    band = next((b for b in sc["place_wealth_bands"] if b["id"] == pw.place_wealth_band_id), None)
    wb = {b["id"]: b for b in sc["person_wealth_bands"]}
    persons = {r.id: r for r in w.rows("person", place_id=pid)}
    households = {h.id: h for h in w.rows("household", place_id=pid)}
    members = defaultdict(list)
    for r in persons.values():
        members[r.household_id].append(r)
    lad = ladder_records()
    if lad is None:
        raise SystemExit("the ladder's plugins are not on this machine: the item pool is the ladder's, never the place's source's")
    pick = Picker(lad, sc, reach.reaches(w, pid), None,
                  {r.material_id: r.band for r in w.rows("region_material", region_id=place.region_id)})
    pick.none_groups = {g for t in reach.expected_mix(w, pid)["targets"] if t["pct"] == 0 for g in t["groups"]}
    cite_wealth = f"place_wealth:{pid}"

    # provenance: the nearest maker of each material of ours or item kind, on the roads (good_material, good_kind)
    km = road_km(w, pid)
    makers = defaultdict(set)
    for g in w.query("SELECT pg.place_id, gm.material_id AS k FROM place_good pg JOIN good_material gm ON "
                     "gm.good_id = pg.good_id WHERE pg.relation = 'makes' UNION SELECT pg.place_id, gk.item_kind_id "
                     "FROM place_good pg JOIN good_kind gk ON gk.good_id = pg.good_id WHERE pg.relation = 'makes'"):
        makers[g["k"]].add(g["place_id"])
    gates = {r["place_id"] for r in w.query("SELECT g.place_id FROM place_give g JOIN place p ON p.id = g.place_id "
                                            "WHERE g.give_kind_id = 'boat-stop' AND p.siting IN ('coast', 'island')")}
    steps = sc["provenance"]["steps"]

    def provenance(it: dict, kind: str) -> tuple[dict, str]:
        keys = [k for k in (split.material_of(it)[0], kind) if k]
        if any(pid in makers[k] for k in keys):
            return steps[0], "made here"
        near = min([km.get(m, 1e9) for k in keys for m in makers[k]] + [km.get(g, 1e9) for g in gates] + [1e9])
        step = next(s for s in steps if s["max_km"] is None or near <= s["max_km"])
        src = "an import gate or maker" if near < 1e9 else "no maker or gate on the roads"
        return step, f"{step['label']} ({src}, {near:.0f} km by road)" if near < 1e9 else f"{step['label']} ({src})"

    def tier_cap(t: str) -> str:
        return t if rank[t] <= rank[ceiling] else ceiling

    def person_tier(band_id: str) -> str:
        top = wb[band_id]["top_tier"]
        return ceiling if top == "ceiling" else tier_cap(top)

    def gold_in(lo: int, hi: int, frac: float) -> int:
        return int(round(lo + (hi - lo) * max(0.0, min(1.0, frac))))

    out = {"place_id": pid, "about": f"Derived by `python -m tools.places stock derive {pid}`: a first draft for the "
                                     f"place-stock skill, not yet the source.",
           "facts": {"wealth": pw.place_wealth_band_id, "ceiling": ceiling, "open": open_tier,
                     "danger": place.danger_band_id, "why": pw.why},
           "goods": [], "containers": [], "loose": [], "possessions": [], "traders": [], "deliveries": [],
           "taken_out": [], "open": []}

    # containers: every significant one gets a row; its source contents are taken out
    rows = classify(p)
    conts = {}
    # a container a draft stage already gave its owner (the jail's evidence and stolen goods chests, the crime
    # faction's) is that stage's and never a household's
    staged = {r["id"] for _, r in p.refs if r.get("owner")}
    for r in rows:
        if r["holder"] == "container" and r["container_significant"] and r["ref"] not in staged:
            conts.setdefault((r["space"], r["ref"]), r)
        if r.get("significant") and r.get("item"):
            out["taken_out"].append({"holder": r["holder"], "where": r.get("ref") or r.get("person"),
                                     "item": r["item"], "edid": r["edid"], "chance": r["chance"]})
    home_of = {h.home_space: h for h in households.values()}
    store_rank = ["safe", "strongbox", "chest", "wardrobe", "dresser", "end-table", "satchel", "cupboard"]
    store = {}          # each household's one store: its best-kept container
    for (_sp, ref), r in sorted(conts.items()):
        hh = home_of.get(r["space"])
        k = store_rank.index(r["container_kind"]) if r["container_kind"] in store_rank else len(store_rank)
        if hh and r["container_kind"] != "corpse" and (hh.id not in store or k < store[hh.id][0]):
            store[hh.id] = (k, ref)
    for (_sp, ref), r in sorted(conts.items()):
        kind, space = r["container_kind"], r["space"]
        hh = home_of.get(space)
        if hh and kind != "corpse" and store[hh.id][1] != ref:
            out["containers"].append({
                "ref": ref, "space": space, "kind": kind, "owner_household": hh.id, "security": "S1",
                "tier": "T1", "gold": 0, "items": [],
                "why": f"the household's other {kind}: its source's significant things are taken out and its store "
                       f"is {store[hh.id][1]}; set dressing stays", "cites": [cite_wealth]})
            continue
        if kind == "corpse":
            t = tiers[open_tier]["id"] if place.danger_band_id in ("D0", "D1") else tiers[ceiling]["below"]
            it = pick.gear(t, "weapon", "WeapTypeDagger", place_id=pid)
            out["containers"].append({
                "ref": ref, "space": space, "kind": kind, "security": "S0", "effort": "E1", "tier": t,
                "gold": gold_in(*tiers[t]["gold"], 0.0),
                "items": [{"item": it["key"], "count": 1, "why": "the dead one's own knife"}] if it else [],
                "why": f"a body on the place's ground: nobody's, so free to take; the open tier {t} of a "
                       f"{place.danger_band_id} place, the least gold of that tier", "cites": [cite_wealth]})
            continue
        if hh:
            head = next((m for m in members[hh.id] if m.household_role_id == "head"), None) or \
                max(members[hh.id], key=lambda m: m.person_wealth_band_id)
            b = wb[head.person_wealth_band_id]
            t = person_tier(b["id"])
            frac = len(members[hh.id]) / 6
            gold = gold_in(*b["home"], frac)
            lock = None if b["rank"] <= 2 else ("Novice" if b["rank"] == 3 else tiers[t]["lock"])
            sec = {None: "S1", "Novice": "S2", "Apprentice": "S2", "Adept": "S3", "Expert": "S4", "Master": "S5"}[lock]
            items = []
            if b["rank"] >= 3 and tiers[t]["jewellery"]:
                j = pick.edid(tiers[t]["jewellery"][0])
                if j:
                    items.append({"item": j["key"], "count": 1, "why": f"{b['label'].lower()} savings in a ring"})
            if b["rank"] >= 4 and tiers[t]["gem"]:
                g = pick.edid(tiers[t]["gem"][0])
                if g:
                    items.append({"item": g["key"], "count": 1, "why": "a gem put by"})
            out["containers"].append({
                "ref": ref, "space": space, "kind": kind, "owner_household": hh.id, "lock": lock, "security": sec,
                "tier": t, "gold": gold, "items": items,
                "why": f"the household store of {head.name} ({b['id']} {b['label']}, head of {len(members[hh.id])}): "
                       f"gold {gold} of {b['home'][0]}-{b['home'][1]} by household size; best tier {t}; "
                       f"{'unlocked' if not lock else lock} ({b['home_store']})",
                "cites": [cite_wealth, f"person:{head.id}"]})
        else:
            t = open_tier
            out["containers"].append({
                "ref": ref, "space": space, "kind": kind, "owner_faction": f"{pid}.town", "security": "S1",
                "tier": t, "gold": gold_in(*tiers[t]["gold"], 0.0), "items": [],
                "why": f"a {kind} in a shared space of {place.name}: the town's, ordinary ({t}), the least gold",
                "cites": [cite_wealth]})

    # possessions: by role and wealth band, the tier the band reaches in this place; a guard's gear is the issue
    issue = split.guard_issue(split.place_facts(w, pid), ceiling, sc)
    issue_plain = next(o for o in sc["owner"] if o["id"] == "faction")["issue_tier"]
    worn_clothes: set[str] = set()    # the garments given so far: no two people of a place wear the same while another fits
    dressed: set[tuple] = set()       # and the whole sets, once the garments run out
    for r in sorted(persons.values(), key=lambda x: x.id):
        b = wb[r.person_wealth_band_id]
        guard =r.person_role_id == "guard"
        t = person_tier(b["id"]) if not guard else tier_cap(tier_of[max(1, min(b["rank"], 3))])
        items = []
        kits = reach.kits_for(w, r)       # the trade kit (kits.json) and the household's race overlay
        carry = next((x for k in kits for x in w.rows("trade_kit_item", kit_id=k.id)
                      if x.use == "carry" and x.slot == "weapon"), None)
        wt = carry.typ if carry else ROLE_WEAPON.get(r.person_role_id, "WeapTypeDagger")
        prefer = carry.materials.split() if carry and carry.materials else None
        tw = t if wt != "WeapTypeDagger" else "T1"
        if guard:  # the guard's issue (scale `guard_issue`): the weapon of its row, else its weapon materials, else the plain sword
            wm = (issue["set"] or {}).get("weapon_materials")
            tw = tier_cap(issue["tier"] if wm else issue_plain)   # never above the place's ceiling
            prefer = wm or prefer
        weap = None if guard and issue["set"] and issue["set"].get("weapon") else pick.gear(tw, "weapon", wt, prefer, person=r)
        if guard and issue["set"] and issue["set"].get("weapon"):
            items.append({"item": issue["set"]["weapon"], "count": 1, "worn": True,
                          "why": f"the levy's issue: the weapon of {issue['why']}"})
        if weap:
            step, prov = provenance(weap, "weapon")
            items.append({"item": weap["key"], "count": 1, "worn": True,
                          "why": f"{r.trade}: a {wt[8:].lower()} of {tw}, {split.material_of(weap)[0]}"
                                 f"{' (' + carry.why + ', kit ' + carry.kit_id + ')' if carry else ''} ({prov})"})
        if not guard:   # one worn outfit from the kit's clothing row (the race overlay's own before the trade's)
            row = next((x for k in sorted(kits, key=lambda k: not (k.races or k.cultures))
                        for x in w.rows("trade_kit_item", kit_id=k.id) if x.use == "wear" and x.slot == "clothing"), None)
            cloth = pick.clothing(row.materials.split(), r, b["rank"], taken=worn_clothes) if row and row.materials else None
            if cloth:
                step, prov = provenance(cloth, "clothing")
                items.append({"item": cloth["key"], "count": 1, "worn": True,
                              "why": f"{r.trade}: {cloth['name'] or cloth['edid']} ({split.material_of(cloth)[0]}; "
                                     f"{row.why}, kit {row.kit_id}) ({prov})"})
                # more people than garments: the next wearer of one has footwear, gloves or a hat the last had not
                for trim in pick.trimmings(r):
                    if (cloth["key"], *(x["key"] for x in trim)) not in dressed:
                        dressed.add((cloth["key"], *(x["key"] for x in trim)))
                        items += [{"item": x["key"], "count": 1, "worn": True,
                                   "why": f"{r.trade}: {x['name'] or x['edid']} (cloth; sets their dress apart from the "
                                          f"others who wear the same garment) ({provenance(x, 'clothing')[1]})"} for x in trim]
                        break
        if guard and issue["set"]:
            keys = issue["set"].get("items") or []
            if not keys:      # a row of materials: each slot's best piece of them, the fallback materials after
                mats = issue["set"].get("materials", []) + issue["set"].get("fallback", [])
                cap_t = min(issue["set"]["tier"], ceiling, key=lambda x: rank[x])
                fixed = issue["set"].get("slot_pieces") or {}   # a slot the row names by item
                keys = [fixed[slot] if slot in fixed else a["key"] for a, slot in
                        ((pick.issue_piece(mats, slot, cap_t, person=r) if slot not in fixed else True, slot)
                         for slot in ARMOUR_SLOTS) if a]
            for k in keys:
                items.append({"item": k, "count": 1, "worn": True,
                              "why": f"the levy's issue: {place.name}'s guards wear {issue['why']}"})
        elif guard:
            ti = issue_plain
            for slot in ARMOUR_SLOTS:
                a = pick.gear(ti, "light", slot, person=r)
                if a:
                    step, prov = provenance(a, "armour")
                    items.append({"item": a["key"], "count": 1, "worn": True,
                                  "why": f"the levy's {slot[5:].lower()} at {ti}, light for the marsh ({prov})"})
        if guard:
            items.append({"item": issue["torch"], "count": 1, "worn": False,
                          "why": "the levy's torch: " + sc["guard_issue"]["torch_why"]})
        if b["rank"] >= 3 and tiers[t]["jewellery"]:
            j = pick.edid(tiers[min(t, "T2", key=rank.get)]["jewellery"][0]) if b["rank"] == 3 else \
                pick.edid(tiers[t]["jewellery"][-1 if b["rank"] == 5 else 0])
            if j:
                items.append({"item": j["key"], "count": 1, "worn": True, "why": f"{b['label'].lower()}: worn jewellery"})
        frac = (len(r.trade) % 7) / 6           # a fact of the person, not a die: the length of their trade's words
        gold = gold_in(*b["carried"], frac)
        gk = sc["split"]["gold"][0]
        if gold:
            items.append({"item": gk, "count": gold, "worn": False,
                          "why": f"carried gold, {b['carried'][0]}-{b['carried'][1]} for {b['id']} {b['label']}"})
        out["possessions"].append({"person": r.id, "items": items,
                                   "why": f"{r.name}: {r.person_role_id}, {r.trade}, {b['id']}; best tier {t}"})

    # traders: gold and a fixed list from T1 to the place's best
    folk = {x["id"]: x for x in p.people}
    for g in w.rows("place_give", place_id=pid):
        if not g.give_kind_id.startswith("trader-"):
            continue
        who = next((x for x in folk.values() if any(s.get("seq") == g.seq for s in x.get("services") or [])), None)
        if who is None:
            out["open"].append(f"give {g.seq} {g.give_kind_id}: no person gives it")
            continue
        gold = int(sc["traders"]["gold"].get(g.give_kind_id, 500) * (band["trader_gold_mult"] if band else 1))
        items, budget = [], sc["traders"]["list_value"].get(pw.place_wealth_band_id or "P1", 400)
        spec = TRADER_LISTS.get(g.give_kind_id)
        if g.give_kind_id == "trader-spells":   # the tomes the distribution gives this seller (tools/newworld/spell_ways.py)
            from tools.newworld import spell_ways
            seller = next((x for x in spell_ways.read_json(spell_ways.SELLERS) if (x["place"], x["seq"]) == (pid, g.seq)), None)
            if seller is None:
                out["open"].append(f"give {g.seq} trader-spells ({g.detail}): no row in newworld/sources/magic/sellers.json")
            else:
                caps = ", ".join(f"{k} to {v}" for k, v in seller["schools"].items()) or "named spells"
                for r in spell_ways.tomes_for(pid, g.seq):
                    fid, pl = r["tome"].split(":", 1)
                    items.append({"item": f"{pl}:{fid}", "count": 1,
                                  "why": f"sold by {who['name']}: {r['school']} {r['tier']}, {caps} (newworld/sources/magic/sellers.json)"})
            spec = []
        if spec is None:
            out["open"].append(f"give {g.seq} {g.give_kind_id} ({g.detail}): its list is written by hand (the derive "
                               f"cannot tell a spell's school or a dish from the records it reads)")
        for rk in range(1, rank[ceiling] + 1):
            t = tier_of[rk]
            n = rank[ceiling] - rk + 1
            for kind, types in spec or []:
                if kind in ("weapon", "armour"):
                    for typ in types:
                        slots = ["weapon"] if kind == "weapon" else ["shield"] if typ == "ArmorShield" else ["light", "heavy"]
                        it = next((gear for s in slots if (gear := pick.gear(t, s, typ, place_id=pid))), None)   # `gear`: a walrus binds in the loop's scope, never `g` (the give)
                        if it:
                            step, prov = provenance(it, kind)
                            cnt = max(1, int(n * step["count"]))
                            if it["value"] * cnt * step["cost"] > budget:
                                continue
                            budget -= it["value"] * cnt * step["cost"]
                            items.append({"item": it["key"], "count": cnt, "why": f"{t} {typ[8 if kind == 'weapon' else 5:].lower()} ({prov})"})
                elif kind == "soul-gem":
                    it = pick.edid(tiers[t]["soul_gem"])
                    if it and it["value"] * n <= budget:
                        budget -= it["value"] * n
                        items.append({"item": it["key"], "count": n, "why": f"{t} soul gem"})
                elif kind == "potion":
                    for eff in types:
                        it = pick.potion(eff, tiers[t]["potion_grade"])
                        if it and it["value"] * n <= budget:
                            budget -= it["value"] * n
                            items.append({"item": it["key"], "count": n, "why": f"{t} {eff} (grade {tiers[t]['potion_grade']})"})
        items += smithing_wares(w, pid, place.region_id, g.give_kind_id)
        out["traders"].append({"person": who["id"], "give_seq": g.seq, "gold": gold, "items": items,
                               "why": f"{g.detail}: vanilla's {g.give_kind_id} gold times {pw.place_wealth_band_id}'s "
                                      f"{band['trader_gold_mult'] if band else 1}; tiers T1 to {ceiling}, fewer of each "
                                      f"tier upward, within a list value of {sc['traders']['list_value'].get(pw.place_wealth_band_id or 'P1')}",
                               "cites": [cite_wealth, f"place_give:{pid}/{g.seq}"]})

    # promises stocking owns: loot gives with no container in the place files are open
    for d in w.query("SELECT g.seq, g.give_kind_id, g.detail FROM give_delivery d JOIN place_give g ON "
                     "g.place_id = d.place_id AND g.seq = d.give_seq WHERE d.place_id = ? AND d.status = 'open'", pid):
        out["open"].append(f"give {d['seq']} {d['give_kind_id']} ({d['detail']}): nothing in the place files can "
                           f"deliver it; the place needs the spot built (place-story) or the record edited with the reason")
    return out


HOLDERS = {"containers": ("space", "ref"), "loose": ("id",), "possessions": ("person",), "traders": ("person",),
           "deliveries": ("give_seq",), "goods": ("good", "relation")}


def _owner_words(x) -> bool:
    """True when a row holds the owner's own words (a reason or note at the owner's statement tier)."""
    from tools.places.edits import OWNER_TIER
    if isinstance(x, dict):
        return x.get("why_tier") == OWNER_TIER or x.get("tier") == OWNER_TIER or any(_owner_words(v) for v in x.values())
    return isinstance(x, list) and any(_owner_words(v) for v in x)


def keep_owner_rows(doc: dict, source: dict | None) -> dict:
    """An agent's derive never overwrites the owner's words: every row of the stock source that holds a reason or note
    at the owner's tier stands in the derived draft as the source has it, and where the derive would say otherwise
    the difference is reported in `owner_kept` ({list, key, derived}: what the derive would have written)."""
    doc.setdefault("owner_kept", [])
    for table, keys in HOLDERS.items():
        mine = {tuple(r.get(k) for k in keys): r for r in (source or {}).get(table, []) if _owner_words(r)}
        if not mine:
            continue
        rows = doc.setdefault(table, [])
        for i, r in enumerate(rows):
            k = tuple(r.get(x) for x in keys)
            if k in mine:
                if r != mine[k]:
                    doc["owner_kept"].append({"list": table, "key": list(k), "derived": r})
                rows[i] = mine.pop(k)
        for k, r in mine.items():   # an owner's row the derive does not make at all
            rows.append(r)
            doc["owner_kept"].append({"list": table, "key": list(k), "derived": None})
    return doc


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="stock derive")
    ap.add_argument("place")
    ap.add_argument("--out", help="the places output folder holding bundles/ (default out/places)")
    ap.add_argument("--to", help="where to write the derived stock (default out/places/stock/<place>.derived.json)")
    a = ap.parse_args(argv)
    p = Place.load(a.place, Path(a.out) if a.out else None)
    doc = derive(p)
    from tools.places.stock.plan import stock_source
    src = stock_source(a.place)
    keep_owner_rows(doc, json.loads(src.read_text(encoding="utf-8")) if src.exists() else None)
    to = Path(a.to) if a.to else p.out / "stock" / f"{a.place}.derived.json"
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    n = {k: len(doc[k]) for k in ("containers", "possessions", "traders", "taken_out", "open")}
    print(f"wrote {to}: {n}")
    for o in doc["open"]:
        print("  open:", o)
    for o in doc["owner_kept"]:
        print(f"  the owner's row kept: {o['list']} {'/'.join(map(str, o['key']))}"
              + (" (the derive would write it otherwise)" if o["derived"] else " (the derive makes no such row)"))
    return 0
