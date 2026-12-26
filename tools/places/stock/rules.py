"""The owner's rules on stock and goods, judged on a place's SOURCE rows (newworld/sources/stock/places/<place>.json and
the place's own files): no built place is read, a place takes seconds, and the after-each-change check, the lane check and
the built stock check all read the one answer.

    python -m tools.places.stock.rules <place> ...      each finding, with the rule it breaks
    python -m tools.places.stock.rules --table          the rules, each with the check that judges it, or why none can
    python -m tools.places.stock.rules --owe <place>    what the place breaks today written as owed (a new rule's landing)

A finding opens with its rule's name. `<place>/stock_owed.jsonl` ({"key", "rule", "holder", "item", "why"}) holds what the place
owes: said, never failed, its row deleted with its cure. An item row's `exception` and a container's `owner_exception`
{ruling, why} are a rule's only ways round, each with its reason in words.

A machine with no asset catalogue (a cloud session's clone) reads the kept table of goods instead (useful.KEPT). A base
that is not in it is a row of its own, NOT JUDGED: neither a break nor a pass, and counted in the place's last line. So is
a rule that needs what the machine lacks (a piece's model, the plugins' records).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from functools import cached_property, lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLACES = ROOT / "newworld" / "places"
OWED = "stock_owed.jsonl"
RANK = {f"T{i}": i for i in range(1, 7)}
SECURE = {f"S{i}": i for i in range(6)}
GOLD = "Skyrim.esm:00000F"

FOREIGN_PLACE = 0.25     # of all a place's sellers offer: "the large majority" is the province's own, as USEFUL_SHARE reads it
MARKET = 3               # sellers enough for a place's sale to be judged as a whole; a lone seller is judged alone
FOREIGN_SELLER = 0.50    # of one seller's list: an Imperial merchant or a Dunmer trader carries more of his own land's make
BEYOND_FOOD = 0.50       # of a list, what is not food, for every seller but one whose trade is food
FOOD_TRADES = {"trader-innkeeper"}
MIN_BEYOND = 2           # rows beyond food on any list, an innkeeper's too
NO_ARMS = {"trader-innkeeper", "trader-apothecary", "trader-bookseller"}
ALIKE = 0.80             # two sellers' lists this much the same are one list twice
LONG_LIST = 8            # a list long enough to be compared
TOWNS = {"city", "town"}
KIT_CHEST = "ArgoniaOwn.esp:"
LAW_CHEST = re.compile(r"^EvidenceChest")
# the numbers of the audit's table of 34 rules, each with where it is judged; `rules`: this module's own names
TABLE = [
    (1, "sellers-stock-useful", "useful, food, province"),
    (2, "stock-fits-seller-and-useful", "offered, arms, reason; the rest of the fit is the author's, a reason on every row"),
    (3, "stock-worth-it-at-every-level", "worth"),
    (4, "stock-seller-rewritten-when-useless", "none: rewriting a person is an author's act; its outcome is judged by 1 and 2"),
    (5, "stock-armour-on-sale-in-a-town", "armour"),
    (6, "B-stock-authored-not-random", "reason, show"),
    (7, "F-no-levelling", "levelled"),
    (8, "A-gear-tailored-black-marsh", "make, never"),
    (9, "stock-varies-by-region", "region, alike"),
    (10, "A-gear-ladder-forward-only", "the test tools/tests/test_stock_ladder.py (the six Act I places' pinned mix)"),
    (11, "A-guard-issue-above-ceiling", "make (guard issue), ceiling"),
    (12, "stock-capped-by-wealth", "ceiling, budget"),
    (13, "A-naga-gear-naga-only", "people"),
    (14, "xanmeer-obsidian-first", "never (the recolours the Xanmeer make covers are barred in item_material.json)"),
    (15, "stolen-goods-sold-to-anyone", "the test tools/tests/test_stock_rules.py (every trader's faction buys stolen goods)"),
    (16, "every-spell-obtainable", "python -m tools.newworld.spell_ways check"),
    (17, "S-stock-line-varied-per-person", "python -m tools.places.services_match (fare-short lines)"),
    (18, "P-same-headgear-authored", "clothes, before the build; the built faces check (same_dress)"),
    (19, "P-stall-wares-move-with-it", "the draft check's seat and rooms rules: a ware left behind stands on nothing"),
    (20, "F-held-or-made-pieces", "held"),
    (21, "C-room-goods-and-lights", "none: whether a room's dressing fits its people's culture is a look; docs/design/room-goods.md"),
    (22, "C-homes-lock-as-skyrim", "locks, owned (taking a thing is stealing from an owner the build knows)"),
    (23, "C-nothing-far-underground", "the built ground: python -m tools.places check <place>"),
    (24, "loose-things-picked-up-chests-open", "empty (a chest with no row), laid (goods with no row), stands; the prompt itself: the built takeable check"),
    (25, "hostile-chests-hold-the-reward", "reward"),
    (26, "no-skyrim-quest-books", "script"),
    (27, "D-landmark-hidden-rewards", "python3 -m tools.newworld.caches check"),
    (28, "G-place-useful-to-the-player-at-its-point", "worth (what its sellers reach), reward; the rest of a place's worth is an author's judgement"),
    (29, "G-a-give-is-used-not-scenery", "python3 -m tools.newworld.discovery check"),
    (30, "NEW-every-interior-serves-the-player, D-city-designed-as-game-by-lead", "python -m tools.places serves <place>"),
    (31, "E-combat-reward-proportion", "reward (a hostile place's best chest at its reward band); a quest's own fights: quest-review"),
    (32, "E-reward-ordinary-item", "quest_rewards"),
    (33, "E-rank-rewards-proportion", "none: proportion across a line's ranks is read whole by quest-review"),
    (34, "E-side-quests-on-main-road, E-hardness-ladder", "none: whether a reward helps the last fight is read whole by quest-review"),
]


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


@lru_cache(maxsize=1)
def _world():
    from tools.argonia_world import db
    from tools.newworld import frame
    return db.open(frame.ROOT)


class Place:
    """One place's source rows and what judges them. `places`: the folder of place files (the merge base's copy has its
    stock and people sources beside it, as the repository does); the scale and the item tables are always this tree's."""

    def __init__(self, pid: str, places: Path = PLACES, w=None, doc: dict | None = None, bases: dict | None = None):
        self.pid, self.dir, self.sources = pid, Path(places) / pid, Path(places).parent / "sources"
        p = self.sources / "stock" / "places" / f"{pid}.json"
        self.doc = doc if doc is not None else (json.loads(p.read_text(encoding="utf-8")) if p.exists() else {})
        self._w, self._bases = w, bases
        self.unread: dict[str, str] = {}      # a rule this machine could not judge whole: what it lacks (set as the rule runs)

    @cached_property
    def w(self):
        return self._w or _world()

    @cached_property
    def folk(self) -> dict[str, dict]:
        return {p["id"]: p for p in _jsonl(self.dir / "people.jsonl")}

    @cached_property
    def persons(self) -> dict:
        return {p.id: p for p in self.w.rows("person", place_id=self.pid)}

    @cached_property
    def refs(self) -> dict[tuple[str, str], dict]:
        return {(f.parent.name, r["id"]): r for f in sorted((self.dir / "spaces").glob("*/refs.jsonl")) for r in _jsonl(f)
                if not r.get("removed")}

    @cached_property
    def copied(self) -> set[str]:
        """The rooms carried from a source, whose own refs are not in the place's rows. A kit's room takes only the header of
        its source cell (`cut: {empty: true}`): every thing in it is a row of the place."""
        out = set()
        for f in (self.dir / "spaces").glob("*/space.json"):
            s = json.loads(f.read_text())
            if (s.get("copy_of") or s.get("source_cell") or s.get("source")) and not (s.get("cut") or {}).get("empty"):
                out.add(f.parent.name)
        return out

    @cached_property
    def held(self) -> list[tuple[str, dict]]:
        """(who or what holds it, the item row) for every row of the source."""
        d = self.doc
        return [(f"container {c['ref']} in {c['space']}", i) for c in d.get("containers") or [] for i in c.get("items") or []] + \
            [(f"loose {x['id']} in {x['space']}", x) for x in d.get("loose") or []] + \
            [(f"person {p['person']}", i) for p in d.get("possessions") or [] for i in p.get("items") or []] + \
            [(f"trader {t['person']}", i) for t in d.get("traders") or [] for i in t.get("items") or []]

    @cached_property
    def bases(self) -> dict:
        if self._bases is not None:
            return self._bases
        from tools.places.draft import io
        from tools.places.stock.useful import KEPT
        return io.catalogue_bases({i["item"] for _, i in self.held} | {r["base"] for r in self.refs.values() if r.get("base")}, kept=KEPT)

    @cached_property
    def unjudged(self) -> list[tuple[str, str, str]]:
        """(who or what first holds it, the base, why) for each base only the build machine's catalogue can answer for."""
        if not self.doc:
            return []
        first: dict[str, str] = {}
        for h, base in [(h, i["item"]) for h, i in self.held] + [(f"{r['id']} in {space}", r.get("base")) for (space, _), r in self.refs.items()]:
            if (self.bases.get(base) or {}).get("unjudged"):
                first.setdefault(base, h)
        return [(h, base, f"{self.name(base)} is {self.bases[base]['unjudged']}") for base, h in first.items()]

    @property
    def not_judged(self) -> list[tuple[str, str]]:
        """(what, why) for each base and each rule left to the build machine; asked after the rules have run."""
        return [(h, why) for h, _, why in self.unjudged] + [(f"rule {n}", f"{why}: judged on the build machine") for n, why in self.unread.items()]

    @cached_property
    def items(self) -> dict[str, dict]:
        from tools.places.stock import split
        return {i["id"]: i for i in json.loads((split.STOCK / "items.json").read_text(encoding="utf-8"))["items"]}

    @cached_property
    def materials(self) -> dict:
        from tools.places.stock import split
        return split.materials()["materials"]

    @cached_property
    def scale(self) -> dict:
        from tools.places.stock import split
        return split.scale()

    @cached_property
    def wealth(self):
        return self.w.get("place_wealth", self.pid)

    @cached_property
    def kind(self) -> str:
        return self.w.get("place", self.pid).place_kind_id

    @cached_property
    def danger(self):
        return next(iter(self.w.rows("place_danger", place_id=self.pid)), None)

    @cached_property
    def unique(self) -> set[str]:
        return {u.item_id for u in self.w.rows("unique_item") if u.place_id == self.pid}

    def name(self, item: str) -> str:
        i = self.items.get(item) or {}
        return f"{i.get('edid') or (self.bases.get(item) or {}).get('edid') or '?'} ({item})"

    def service(self, t: dict) -> dict:
        """The service a trader row is the list of."""
        sv = [s for s in (self.folk.get(t["person"]) or {}).get("services") or [] if str(s.get("kind")).startswith("trader") or s.get("kind") == "fence"]
        return next((s for s in sv if s.get("seq") == t.get("give_seq")), sv[0] if len(sv) == 1 else {})

    def tier(self, item: str) -> int:
        return RANK.get((self.items.get(item) or {}).get("stock_tier_id"), 0)


Found = tuple[str, str, str]      # (who or what holds it, the item or "", what is wrong and its cure)


def useful(P: Place) -> list[Found]:
    from tools.places.stock import useful as U
    return [(f"trader {s['person']}", "", f"{why}; give the list goods of use that fit who the seller is")
            for s in U.shares(P.doc, P.bases) if (why := U.under(s))]


def food(P: Place) -> list[Found]:
    """Food is of minor use: any list has rows beyond it, and half the list of a seller whose trade is not food."""
    from tools.places.stock import useful as U
    out = []
    for t, s in zip(P.doc.get("traders") or [], U.shares(P.doc, P.bases)):
        kind, most = P.service(t).get("kind"), s["beyond_food"] + s["unjudged"]
        if s["rows"] and most < min(MIN_BEYOND, s["rows"]) and most:
            out.append((f"trader {t['person']}", "", f"{s['beyond_food']} row beyond food and plain wares, where a list has "
                        f"{MIN_BEYOND}: goods for the road that fit the seller"))
        elif s["rows"] and most and kind not in FOOD_TRADES and most < BEYOND_FOOD * s["rows"]:
            out.append((f"trader {t['person']}", "", f"a {kind} with {s['beyond_food']} of {s['rows']} rows beyond food: half "
                        f"the list or more is something else the player uses"))
    return out


def _foreign(P: Place, item: str) -> bool:
    m = P.materials.get((P.items.get(item) or {}).get("material_id") or "")
    return bool(m) and m["group"] == "foreign"


def province(P: Place) -> list[Found]:
    """The large majority of what is sold is the province's own; carried-in makes are the few."""
    out, far, n = [], 0, 0
    for t in P.doc.get("traders") or []:
        rows = t.get("items") or []
        f = sum(_foreign(P, i["item"]) for i in rows)
        far, n = far + f, n + len(rows)
        if rows and f > FOREIGN_SELLER * len(rows):
            out.append((f"trader {t['person']}", "", f"{f} of {len(rows)} rows are another land's make: half at most, "
                        f"whoever the seller is; the rest the province's own (place-stock, Materials)"))
    if len(P.doc.get("traders") or []) >= MARKET and far > FOREIGN_PLACE * n:
        out.append(("sellers", "", f"{far} of the {n} rows on sale are another land's make, over {FOREIGN_PLACE:.0%}: the large "
                    f"majority is Black Marsh's own"))
    return out


def offered(P: Place) -> list[Found]:
    """A ware outside the seller's vendor list lies in the chest and no player sees it."""
    from tools.places.people import TRADE, offered as seen, vendor_list
    out = []
    for t in P.doc.get("traders") or []:
        s = P.service(t)
        if s.get("kind") in TRADE:
            out += [(f"trader {t['person']}", i["item"], f"{P.name(i['item'])} is never offered by a {s.get('deals') or s['kind']}: "
                     f"swap the ware, or give the service `deals` with the trade whose list covers all they sell")
                    for i in t.get("items") or [] if (b := P.bases.get(i["item"])) and not b.get("unjudged") and not seen(vendor_list(s), b.get("keywords"))]
    return out


def arms(P: Place) -> list[Found]:
    """A list fits who the seller is: a cook, an apothecary or a bookseller deals in no weapons, armour or ammunition."""
    return [(f"trader {t['person']}", i["item"], f"a {k} selling {P.name(i['item'])}: arms are a smith's, a fletcher's, a hunter's, a "
             f"clothier's or a general trader's; give this seller what fits who they are, or `exception` with what the record says")
            for t in P.doc.get("traders") or [] if (k := P.service(t).get("kind")) in NO_ARMS for i in t.get("items") or []
            if (P.items.get(i["item"]) or {}).get("record") in ("WEAP", "ARMO", "AMMO") and not i.get("exception")
            and (P.items.get(i["item"]) or {}).get("item_kind_id") != "jewellery"]


def worth(P: Place) -> list[Found]:
    """Worth going to early, late and in between: the sale and the best lock reach the band's tier, every tier under it
    is on sale too, and a rich place has something dear."""
    from tools.places.stock import spread as S
    sc, band = S.scale(), P.wealth.place_wealth_band_id
    tiers = {i: RANK[r["stock_tier_id"]] for i, r in P.items.items() if r.get("stock_tier_id") in RANK}
    out = [("sellers" if k != "store" else "containers", "", f.split(": ", 1)[1]) for k, f in S.shortfalls(P.pid, P.doc, sc, band, tiers)]
    want = (sc["traders"]["reach"].get(band or "") or {})
    rows = [i for t in P.doc.get("traders") or [] for i in t.get("items") or []]
    if rows and want:
        have = {S.row_tier(i, tiers) for i in rows}
        gap = [f"T{n}" for n in range(1, RANK[want["tier"]]) if n not in have]
        if gap:
            out.append(("sellers", "", f"nothing of {', '.join(gap)} on sale, between its first tier and its band's {want['tier']}"))
        dear = max((P.items.get(i["item"]) or {}).get("value") or 0 for i in rows)
        if dear < (want.get("dearest") or 0):
            out.append(("sellers", "", f"its dearest thing on sale is worth {dear}, a {band} place's {want['dearest']} or more"))
    return out


def armour(P: Place) -> list[Found]:
    if P.kind not in TOWNS or not P.doc.get("traders"):
        return []
    kinds = {str((P.items.get(i["item"]) or {}).get("power_kind") or "").split("-")[0] for t in P.doc["traders"] for i in t.get("items") or []}
    return [("sellers", "", f"no {k} armour on sale anywhere: a {P.kind} sells both, light and heavy") for k in ("light", "heavy") if k not in kinds]


def reason(P: Place) -> list[Found]:
    """Every row is somebody's decision, its reason written on it."""
    out = [(h, i["item"], f"{P.name(i['item'])} has no `why`") for h, i in P.held if not str(i.get("why") or "").strip()]
    return out + [(f"container {c['ref']} in {c['space']}", "", "has no `why`") for c in P.doc.get("containers") or []
                  if not str(c.get("why") or "").strip()]


def show(P: Place) -> list[Found]:
    """What lies at a trader's stand is of that trader's own list."""
    from tools.places import displays
    if not (P.dir / "place.json").exists() or not P.doc.get("traders"):
        return []
    lists = {t["person"]: {i["item"] for i in t.get("items") or []} for t in P.doc["traders"]}
    spaces = defaultdict(list)
    for (space, _), r in P.refs.items():
        spaces[space].append(r)
    traders = [(p.get("name") or p["id"], (p.get("work") or {}).get("space") or "exterior", p["work"]["pos"], lists[p["id"]])
               for p in P.folk.values() if p["id"] in lists and (p.get("work") or {}).get("pos")]
    out = []
    from tools.places.draft import io
    if traders and P._bases is None and not io.CATALOGUE.exists():
        P.unread["show"] = "a display model on a stand is told by its model, which the kept table does not have"
    for f in displays.faults(spaces, P.bases, traders):
        space, rest = f.split(": ", 1)
        out.append((f"show {rest.split(' ', 1)[0]} in {space}", "", rest))
    return out


def levelled(P: Place) -> list[Found]:
    return [(h, i["item"], f"{P.name(i['item'])} is a levelled list: a row is one fixed thing and its count")
            for h, i in P.held if str((P.bases.get(i["item"]) or {}).get("type") or "").startswith("LVL")]


def make(P: Place) -> list[Found]:
    """Each make reaches the place, its region and its holder's trade; the guards wear their issue."""
    from tools.places.stock import reach
    return [(b["holder"], b["item"], f"{b['edid']} ({b['item']}), {b['rule']}: {b['why']}") for b in reach.flagged(P.w, P.pid, P.doc)]


def never(P: Place) -> list[Found]:
    from tools.places.stock import split
    return [(h, i["item"], f"{P.name(i['item'])} is never stocked: {why}") for h, i in P.held
            if (it := P.items.get(i["item"])) and not i.get("exception") and (why := split.never_reason(it))]


def region(P: Place) -> list[Found]:
    """A place's goods say what region it stands in: something of the makes its region has of its own."""
    own = {m.material_id for m in P.w.rows("region_material", region_id=P.w.get("place", P.pid).region_id) if m.band in ("local", "signature")}
    gear = [m for t in P.doc.get("traders") or [] for i in t.get("items") or [] if (m := (P.items.get(i["item"]) or {}).get("material_id"))]
    return [("sellers", "", f"none of the {len(gear)} pieces of gear on sale is of its region's own makes ({', '.join(sorted(own))})")] \
        if own and len(gear) >= LONG_LIST and not own & set(gear) else []


def alike(P: Place) -> list[Found]:
    """No seller's list is another's over again, here or in another place (spell sellers are derived from their sheets)."""
    lists = []
    for f in sorted((ROOT / "newworld" / "sources" / "stock" / "places").glob("*.json")):
        d = P.doc if f.stem == P.pid else json.loads(f.read_text(encoding="utf-8"))
        lists += [(f.stem, t["person"], {i["item"] for i in t.get("items") or []}) for t in d.get("traders") or []]
    out = []
    for t in P.doc.get("traders") or []:
        a = {i["item"] for i in t.get("items") or []}
        if len(a) < LONG_LIST or P.service(t).get("kind") == "trader-spells":
            continue
        twin = next(((pl, who) for pl, who, b in lists if who != t["person"] and len(b) >= LONG_LIST and len(a & b) >= ALIKE * len(a | b)), None)
        if twin:
            out.append((f"trader {t['person']}", "", f"sells what {twin[1]} of {twin[0]} sells: each list is its own seller's"))
    return out


def clothes(P: Place) -> list[Found]:
    """No two people of the place wear the same clothes (its guards in their issue apart)."""
    from tools.places.stock import apart, split
    rows = P.doc.get("possessions") or []
    try:
        items = apart.load_items({i["item"] for r in rows for i in r.get("items") or [] if i.get("worn")} | set(split.item_materials()["gear"]))
    except FileNotFoundError:      # a machine without the game's files: the built faces check still reads it
        return []
    guards = {k for k, r in P.folk.items() if r.get("role") == "guard"}
    from tools.places.wornmesh import people_gear
    kept = apart.base_kept(people_gear(P.pid), items)      # with what each keeps of the person they copy
    return [(who[-1], "", f"{len(who)} people wear one set of clothes ({', '.join((P.folk.get(x) or {}).get('name') or x for x in who)}): "
                      f"python -m tools.places.stock.apart {P.pid} --write") for who in apart.sames(rows, items, guards, kept)]


def _cap(P: Place, holder: str) -> int:
    """The highest tier a holder may have: the place's, and a person's own band's."""
    top = RANK[P.wealth.ceiling_tier_id]
    if not holder.startswith("person "):
        return top
    from tools.places.stock import split
    p = P.persons.get(holder.split(" ", 1)[1])
    if p is None:
        return top
    band = next((b for b in P.scale["person_wealth_bands"] if b["id"] == p.person_wealth_band_id), None)
    cap = top if band is None or band["top_tier"] == "ceiling" else min(top, RANK[band["top_tier"]])
    if p.person_role_id == "guard":
        cap = max(cap, RANK[split.guard_issue(split.place_facts(P.w, P.pid), P.wealth.ceiling_tier_id, P.scale)["tier"]])
    return cap


def ceiling(P: Place) -> list[Found]:
    """Goods stop at the place's wealth, and a person's at their own; the one thing above it all has its story."""
    ruled = {f"container {c['ref']} in {c['space']}" for c in P.doc.get("containers") or [] if (c.get("owner_exception") or {}).get("ruling")}
    out = []
    for h, i in P.held:
        it = P.items.get(i["item"])
        if i["item"] == GOLD or i["item"] in P.unique or h in ruled:
            continue
        if it is None:
            out.append((h, i["item"], f"{P.name(i['item'])} is not in items.json: python3 -m tools.newworld.stockdb items"))
        elif P.tier(i["item"]) == 6:
            out.append((h, i["item"], f"{P.name(i['item'])} is T6: only by story, with its row in unique.json"))
        elif it.get("significant") and P.tier(i["item"]) > (cap := _cap(P, h)):
            out.append((h, i["item"], f"{P.name(i['item'])} is T{P.tier(i['item'])}, above T{cap}, the most its holder has here"))
    return out


def budget(P: Place) -> list[Found]:
    """What a container holds agrees with its lock, its tier and its owner's purse; a person's coin with theirs."""
    sc, out = P.scale, []
    vmax = {t["id"]: t["value_max"] for t in sc["tiers"]}
    bands = {b["id"]: b for b in sc["person_wealth_bands"]}
    for c in P.doc.get("containers") or []:
        if (c.get("owner_exception") or {}).get("ruling"):
            continue
        h = f"container {c['ref']} in {c['space']}"
        reach = RANK[P.wealth.open_tier_id] + SECURE[c["security"]]
        if RANK[c["tier"]] > reach:
            out.append((h, "", f"tier {c['tier']} above what {c['security']} protects (T{min(reach, 6)})"))
        for i in c.get("items") or []:
            if i["item"] != GOLD and (P.items.get(i["item"]) or {}).get("significant") and P.tier(i["item"]) > RANK[c["tier"]]:
                out.append((h, i["item"], f"{P.name(i['item'])} is T{P.tier(i['item'])} in a {c['tier']} container"))
        who = [p.person_wealth_band_id for p in P.persons.values() if p.id == c.get("owner_person")
               or c.get("owner_household") and p.household_id == c["owner_household"]]
        share = sc["budget"]["owner_share"]["faction" if c.get("owner_faction") else max(filter(None, who), default="none")]
        value = sum(((P.items.get(i["item"]) or {}).get("value") or 0) * i["count"] for i in c.get("items") or [] if i["item"] != GOLD)
        if value > vmax[c["tier"]] * share:
            out.append((h, "", f"goods worth {value}, over its budget {vmax[c['tier']]} x {share}"))
    for p in P.doc.get("possessions") or []:
        who = P.persons.get(p["person"])
        band = bands.get(getattr(who, "person_wealth_band_id", None))
        gold = sum(i["count"] for i in p.get("items") or [] if i["item"] == GOLD)
        if band and gold > band["carried"][1]:
            out.append((f"person {p['person']}", GOLD, f"carries {gold} gold, over {band['id']}'s {band['carried'][1]}"))
    return out


def people(P: Place) -> list[Found]:
    """A people's own make is theirs: worn, held and sold only where it belongs."""
    from tools.places.stock import dress as D
    src = P.sources / "people" / f"{P.pid}.json"
    who = json.loads(src.read_text(encoding="utf-8")).get("people", []) if src.exists() else []
    return D.breaches(P.pid, P.doc, who)


def held(P: Place) -> list[Found]:
    """What a player takes is a held item, Skyrim's or a mod's, never a piece a kit modelled."""
    return [(h, i["item"], f"{P.name(i['item'])} is a kit's own piece: a thing a player takes is a held one")
            for h, i in P.held if i["item"].startswith(KIT_CHEST)]


def locks(P: Place) -> list[Found]:
    """A lock says how well a thing is protected, and a key is with somebody of the place."""
    out = []
    holds = {(c["space"], c["ref"]) for c in P.doc.get("containers") or []}
    for c in P.doc.get("containers") or []:
        h, k = f"container {c['ref']} in {c['space']}", c.get("key")
        s = SECURE[c["security"]]
        if c.get("lock") and s < 2 or not c.get("lock") and (s > 2 or s == 2 and c["space"] == "exterior"):   # S2 indoors may be its room's locked door
            out.append((h, "", f"{c['security']} with {c.get('lock') or 'no'} lock: S2 and over is locked, S0 and S1 are not"))
        if k and not c.get("lock"):
            out.append((h, "", f"has a key ({k.get('name')}) and no lock"))
        if k and k.get("person") and k["person"] not in P.persons:
            out.append((h, "", f"its key is with {k['person']}, nobody of the place"))
        if k and k.get("in") and (k.get("space") or c["space"], k["in"]) not in holds:
            out.append((h, "", f"its key lies in {k['in']}, no container with a row"))
    return out


def owned(P: Place) -> list[Found]:
    """Whose each thing is, by the build's own rule: an owner the build does not know stops the place's build."""
    from tools.places.stock import owners
    if not P.folk:
        return []
    homes, made = {h.id for h in P.w.rows("household", place_id=P.pid)}, owners.factions(P.pid, P.folk.values())
    rows = [(f"container {c['ref']} in {c['space']}", c) for c in P.doc.get("containers") or []] + \
           [(f"loose {x['id']} in {x['space']}", x) for x in P.doc.get("loose") or []]
    return [(h, "", f"{wrong}: the build stops on it") for h, x in rows
            if (wrong := owners.find(P.pid, x.get("owner_person"), x.get("owner_household"), x.get("owner_faction"), P.folk, homes, made.__contains__)[2])]


def stands(P: Place) -> list[Found]:
    """A row's chest is a thing that stands in the place and opens, and its owner a group somebody of the place is in."""
    out = [(f"container {c['ref']} in {c['space']}", "", f"owned by {c['owner_faction']}, the faction a crime is reported to, which nobody "
            f"is in: the watch's own is {P.pid}.guard") for c in P.doc.get("containers") or [] if str(c.get("owner_faction")).endswith(".crime")]
    if not P.refs:
        return out
    for c in P.doc.get("containers") or []:
        at = P.refs.get((c["space"], c["ref"]))
        if at is None:
            if c["space"] not in P.copied and ":" not in c["ref"]:
                out.append((f"container {c['ref']} in {c['space']}", "", "no such thing stands there: the row's chest is gone or moved"))
        elif str(at.get("owner") or "").endswith(".crime"):
            out.append((f"container {c['ref']} in {c['space']}", "", "the law's own evidence chest, which starts empty and the game fills: its row goes"))
        elif (b := P.bases.get(at.get("base")) or {}).get("type") not in (None, "CONT") and not c.get("base"):
            out.append((f"container {c['ref']} in {c['space']}", "", f"{b.get('edid')} ({at.get('why')}) is a {b['type']} and opens for nobody: "
                        f"its row goes, or its goods move to a chest of the room"))
    return out


def empty(P: Place) -> list[Found]:
    """A chest a player opens has something decided for it: a kit's own chest with no row stands empty."""
    if not P.doc:
        return []
    have = {(c["space"], c["ref"]) for c in P.doc.get("containers") or []}
    return [(f"container {r['id']} in {space}", "", f"{(P.bases.get(r['base']) or {}).get('edid')} ({r.get('why')}) opens on nothing: "
             f"python -m tools.places.stock.fill {P.pid} --placed") for (space, _), r in P.refs.items()
            if str(r.get("base")).startswith(KIT_CHEST) and (P.bases.get(r["base"]) or {}).get("type") == "CONT" and (space, r["id"]) not in have]


GOODS = {"WEAP", "ARMO", "AMMO", "ALCH", "INGR", "BOOK", "MISC", "SCRL", "SLGM", "KEYM", "LIGH", "LVLI"}


def laid(P: Place) -> list[Found]:
    """A thing of ours worth taking that lies in the place has its row: the build takes one with no row out of the game (a
    carried place's own pieces are taken out so by choice)."""
    if not P.doc:
        return []
    have = {x["id"] for x in P.doc.get("loose") or []} | {x.get("where") for x in P.doc.get("taken_out") or []}
    lie = [(space, r) for (space, _), r in P.refs.items() if r.get("layer") == "place" and not r.get("src") and r.get("kind") != "container" and (P.bases.get(r.get("base")) or {}).get("type") in GOODS
           and r["id"] not in have]
    if not lie:
        return []
    from tools.places.placing import loose
    try:
        worth_it = loose.judge({r["base"] for _, r in lie})
    except FileNotFoundError:      # a machine without the game's files: the built stock check still says it
        P.unread["laid"] = f"{len(lie)} thing(s) with no row lie there, and what is worth taking is read from the plugins"
        return []
    return [(f"laid {r['id']} in {space}", r["base"], f"{P.name(r['base'])} ({r.get('why')}) has no `loose` row, so the build takes it out of the game: "
             f"python -m tools.places.placing loose {P.pid} --every --write, or a row with its owner and reason") for space, r in lie if worth_it(r["base"])]


def reward(P: Place) -> list[Found]:
    """A place that fights the player pays for it: its best chest at its reward band's tier, nobody's, with goods in it."""
    if not P.danger or P.danger.disposition_id != "hostile" or not P.doc:
        return []
    want = P.scale["danger_tier"][P.danger.reward_band_id]
    best = max((RANK[c["tier"]] for c in P.doc.get("containers") or [] if c.get("items")), default=0)
    return [] if best >= RANK[want] else [("containers", "", f"a hostile place of reward band {P.danger.reward_band_id} whose best chest "
                                          f"with goods is T{best}: its hardest spot holds {want}")]


def script(P: Place) -> list[Found]:
    """A book, note or map whose maker tied a Skyrim story to it is in no row of ours."""
    keys = {i["item"] for _, i in P.held if (P.items.get(i["item"]) or {}).get("item_kind_id") in ("book", "skill-book", "clutter")}
    if not keys:
        return []
    from tools.places.stock import split
    from tools.places.stock.plan import plugins_of
    from tools.places.stock.records import Records
    try:
        rec = Records.load(plugins_of(keys))
    except FileNotFoundError:      # a machine without the game's files: the plan's own split still takes it out
        P.unread["script"] = f"the scripts on its {len(keys)} book(s), note(s) and wares are read from the plugins"
        return []
    fine = split.rules().get("harmless_scripts", ())
    return [(h, i["item"], f"{P.name(i['item'])} carries its maker's story script {s[0]}") for h, i in P.held if i["item"] in keys
            and not i.get("exception") and (s := [x for x in (rec.item(i["item"]) or {}).get("scripts") or [] if x not in fine])]


RULES = {f.__name__: f for f in (useful, food, province, offered, arms, worth, armour, reason, show, levelled, make, never, region,
                                 alike, ceiling, budget, people, held, locks, owned, stands, empty, laid, reward, script, clothes)}


# the rules that read a thing's base: where a base is not judged, an owed row of theirs with no finding is not yet cured
BY_BASE = {"useful", "food", "offered", "show", "levelled", "stands", "empty", "laid"}
# the two rules the place's build itself stops on (plan.py): asked of a changed place at every landing, on trial or not
STOPS = {"owned", "stands"}


def judge(P: Place, only: set[str] | None = None) -> list[tuple[str, str, str, str]]:
    """(rule, holder, item, what is wrong) for every break of the place's rows."""
    return [(n, *f) for n, rule in RULES.items() if P.doc and (only is None or n in only) for f in rule(P)]


def owed_rows(pdir: Path) -> list[dict]:
    return _jsonl(pdir / OWED)


def split_owed(found: list, rows: list[dict]) -> tuple[list, list, list[dict]]:
    """(the findings that fail, the owed ones, the owed rows nothing is found for any more: to be deleted)."""
    keys = {(r["rule"], r["holder"], r.get("item") or "") for r in rows}
    now = {f[:3] for f in found}
    return [f for f in found if f[:3] not in keys], [f for f in found if f[:3] in keys], \
        [r for r in rows if (r["rule"], r["holder"], r.get("item") or "") not in now]


def settled(P: Place) -> tuple[list, list, list[dict], list[dict]]:
    """split_owed of the place as it stands, and apart the owed rows that wait for the build machine."""
    bad, owed, gone = split_owed(judge(P), owed_rows(P.dir))
    waits = [r for r in gone if r["rule"] in P.unread or P.unjudged and r["rule"] in BY_BASE]
    return bad, owed, [r for r in gone if r not in waits], waits


def left(P: Place) -> str:
    return f"stock: {len(P.not_judged)} thing(s) of {P.pid} left to the build machine to judge (each: python -m tools.places.stock.rules {P.pid})"


def say(f: tuple) -> str:
    return f"stock {f[0]}: {f[1]}: {f[3]}"


def owed_key(r: dict | tuple) -> str:
    r = r if isinstance(r, dict) else {"rule": r[0], "holder": r[1], "item": r[2]}
    return " ".join(x for x in (r["rule"], r["holder"], r.get("item")) if x)


def faults(pid: str, places: Path = PLACES, w=None, notes: list[str] | None = None) -> list[str]:
    """Each break the place does not owe, in words, and each owed row whose break is gone; `notes` takes the owed ones.
    What this machine could not judge is said on stderr, never failed."""
    from tools.places import owedlist
    P = Place(pid, places, w)
    bad, owed, gone, _ = settled(P)
    if P.not_judged:
        print(left(P), file=sys.stderr)
    if notes is not None:
        notes += [f"stock owed ({OWED}): {say(f)}" for f in owed]
    return [say(f) for f in bad] + ["stock " + x for x in owedlist.stale(pid, OWED, [owed_key(r) for r in gone])]


def quest_rewards(forms: Path = ROOT / "newworld" / "story" / "quests") -> list[str]:
    """A quest's reward is an ordinary item: a held one, or the world's copy of one, never a record made new for it unless
    the reward says what in the story asks for it (`why`)."""
    import yaml
    ours = json.loads((ROOT / "newworld" / "sources" / "world_formids.json").read_text())
    names = {}
    for sect in ours.values():
        for k, v in (sect.items() if isinstance(sect, dict) else ()):
            if isinstance(v, str) and re.fullmatch(r"0x[0-9A-Fa-f]{6}", v):
                names[f"{int(v, 16):06X}:ArgoniaNewWorld.esm"] = k
    out = []
    for f in sorted(forms.glob("*/*.yaml")):
        for e in (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("endings") or []:
            for r in e.get("rewards") or []:
                it = r.get("giveItem") if isinstance(r, dict) else None
                key = str((it if isinstance(it, list) else [it])[0]) if it else ""
                if key.endswith(":ArgoniaNewWorld.esm") and not names.get(key, "copy:").startswith("copy:") and not r.get("why"):
                    out.append(f"{f.stem} ending {e.get('id')}: {key} ({names[key]}) is a record made new for the reward: an ordinary "
                               f"held item, or `why` with what in the story needs it")
    return out


def stops(pid: str, base: str, w=None) -> list[str]:
    """What the build would stop on in the place's stock rows (STOPS) that it did not at the merge base with `base`."""
    import tempfile

    from tools.places import lanecheck
    P = Place(pid, PLACES, w)
    now = judge(P, STOPS)
    if P.not_judged:
        print(left(P), file=sys.stderr)
    if not now:
        return []
    with tempfile.TemporaryDirectory(prefix="stock-stops-") as tmp:
        was = {f[:3] for f in judge(Place(pid, lanecheck.export_base(pid, lanecheck.merge_base(base), Path(tmp)), w), STOPS)}
    return [say(f) for f in now if f[:3] not in was]


def main(argv: list[str]) -> int:
    if "--stops" in argv:      # --stops <base ref> <place>...
        base, *pids = argv[argv.index("--stops") + 1:]
        bad = [f"FAIL {pid}: {f}" for pid in pids for f in stops(pid, base, _world())]
        print("\n".join(bad) or f"stock the build takes: ok ({', '.join(pids)})")
        return 1 if bad else 0
    if "--table" in argv:
        for n, rid, how in TABLE:
            print(f"{n:>2}  {rid}: {how}")
        return 0
    owe, pids = "--owe" in argv, [a for a in argv if not a.startswith("--")]
    if "--quests" in argv:
        bad = quest_rewards()
        print("\n".join(bad) or "quest rewards: ok")
        return 1 if bad else 0
    pids = pids or sorted(p.stem for p in (ROOT / "newworld/sources/stock/places").glob("*.json"))
    w, rc = _world(), 0
    for pid in pids:
        P = Place(pid, PLACES, w)
        bad, owed, gone, waits = settled(P)
        if owe and P.dir.is_dir():
            (P.dir / OWED).write_text("".join(json.dumps({"key": owed_key(f), "rule": f[0], "holder": f[1], "item": f[2], "why": f[3]}, ensure_ascii=False) + "\n"
                                              for f in bad + owed) + "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in waits))
            print(f"{pid}: {len(bad) + len(owed)} owed")
            continue
        for f in bad:
            print(f"FAIL {pid}: {say(f)}")
        for r in gone:
            print(f"FAIL {pid}: its break is cured: python -m tools.places.owedlist drop {pid} {OWED} {json.dumps(owed_key(r))}")
        for h, why in P.not_judged:
            print(f"NOT JUDGED {pid}: {h}: {why}")
        print(f"{pid}: {len(bad)} break(s){' (' + ', '.join(f'{k} {n}' for k, n in Counter(f[0] for f in bad).items()) + ')' if bad else ''}"
              + (f", {len(owed)} owed" if owed else "") + (f", {len(P.not_judged)} not judged here" if P.not_judged else ""))
        rc |= bool(bad or gone)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
