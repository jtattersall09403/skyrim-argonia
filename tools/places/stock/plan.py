"""What the build makes of a place's stock (docs/design/place-studio.md, Stock: "What the build makes of it").

    from tools.places.stock import plan as stockplan
    stock = stockplan.plan(P, S, people, ids, problem, notes)   # None for a place with no stock source
    stockplan.key(place_id)                                     # what the shard's key must change with

Reads the stock tables of the new world's database (loaded from `newworld/sources/stock/places/<place>.json` and
`newworld/sources/people/<place>.json` by `tools.newworld.stockdb load`) and the item records of the plugins the
place's bases come from. It changes the planned refs and people in place and returns the records the writer
(tools/ArgoniaPlaces/Build Stock.cs and People.cs) adds:
  - a `stock_container` row: the ref's base becomes a container of ours holding the base's own set dressing (at
    level 1) plus exactly the row's items and gold, never respawning; the ref gets the row's lock (its level, and its
    key when the row has one) and owner (a person's actor base, a household faction of ours whose members are the household's people at
    rank 0, or the named faction);
  - a container the split calls significant with no row: a copy of ours holding its set dressing alone;
  - a container whose placed ref carries a `name` (a thing the place names, place-studio.md, Place files): a copy of
    ours with that name, holding its row's items and gold alone (a new thing keeps none of its base's contents);
  - `person_item` rows: the person's actor base carries exactly the non-worn rows plus the base's own set dressing,
    and wears an outfit of ours of the worn rows plus the base outfit's set dressing in the slots they leave free; a
    death item that would give a significant thing is cleared;
  - a `stock_container_key` row: a key of ours (a copy of KEY_TEMPLATE under the row's name) set as that lock's key,
    carried by the named person, held in the named container, or lying at the row's position;
  - a `trader` row: the vendor's merchant chest holds exactly the row's items and gold (it restocks to them);
  - a `stock_loose` row: whose id is a ref of the place, that ref kept with the row's owner and count; any other
    id, a new placed ref of the item at `pos` (or on the named container's top); every other significant loose ref
    of the place is not built.
Nothing levelled is left by it: every list is read at level 1 the way the writer flattens one (records.fixed).
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

from tools.places.own_bases import is_own, own_copy
from tools.places.stock import doors, hearing_stock, owners, split
from tools.places.stock.records import GOLD, ITEM_SIGS, Records

REPO = Path(__file__).resolve().parents[3]
STOCK_SRC = REPO / "newworld" / "sources" / "stock"
PEOPLE_SRC = REPO / "newworld" / "sources" / "people"
DB_DIR = REPO / "newworld" / "story" / "data" / "db"
# every column of the stock tables the plan reads: the place's key holds these and no other (rows_read), and the plan is
# given rows that refuse any other column (Read), so a column the plan comes to read is declared here first
READS = {
    "stock_container": ("space_id", "ref_id", "gold", "lock_level_id", "owner_person_id", "owner_household_id", "owner_faction"),
    "stock_container_item": ("space_id", "ref_id", "item_id", "count"),
    "stock_container_key": ("container_space_id", "ref_id", "name", "holder_person_id", "holder_ref_id", "space_id", "x", "y", "z"),
    "stock_loose": ("id", "space_id", "item_id", "count", "on_ref_id", "x", "y", "z", "owner_person_id", "owner_faction"),
    "person_item": ("person_id", "item_id", "count", "worn"),
    "trader": ("person_id", "gold"),
    "trader_item": ("person_id", "item_id", "count"),
    "household": ("id", "home_space"),
    "person": ("id", "household_id", "person_wealth_band_id"),
    "lock_level": ("id", "level"),          # the scale's five locks, every place's
}
BY_PERSON = ("person_item", "trader", "trader_item")    # their rows name the person, never the place
KEY_SCHEME = "rows-"   # a stock key of the place's own rows; one without it is of the scheme before (keycarry.py)
MASTER_ORDER = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "Black Marsh.esm")
OUR_PLUGIN = "ArgoniaNWPlaces.esp"
NOTE_TEMPLATE = "Skyrim.esm:10F786"   # a vanilla loose sheet with no script (note02.nif): every note of ours copies it
KEY_TEMPLATE = "Skyrim.esm:0E82C3"   # FFRiften08StrongboxKey: vanilla's plain key, the model every key of ours copies


def stock_source(place_id: str) -> Path:
    return STOCK_SRC / "places" / f"{place_id}.json"


class Read:
    """A stock row as the plan may read it: the columns READS declares; any other is refused, never read unkeyed."""

    def __init__(self, table: str, row):
        self.__dict__.update({c: getattr(row, c, None) for c in READS[table]}, _table=table)

    def __getattr__(self, name: str):
        if name.startswith("__"):
            raise AttributeError(name)
        raise LookupError(f"the stock plan read {self.__dict__.get('_table')}.{name}, a column its key does not hold: "
                          "declare it in READS (tools/places/stock/plan.py)")


def table_rows(table: str, db: Path | None = None) -> list[dict]:
    p = (db or DB_DIR) / f"{table}.jsonl"
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def rows_read(place_id: str, rows_of) -> dict[str, list]:
    """{table: the place's own rows}, each row its READS columns alone, in an order of their own: another place's row, a
    reason's words, the order of a file or its spacing never reach it. `rows_of(table)`: the table's rows."""
    persons = {r["id"] for r in rows_of("person") if r.get("place_id") == place_id}
    out = {}
    for t, cols in READS.items():
        mine = [r for r in rows_of(t) if t == "lock_level"
                or (r.get("person_id") in persons if t in BY_PERSON else r.get("place_id") == place_id)]
        out[t] = sorted(json.dumps([r.get(c) for c in cols]) for r in mine)
    return out


def scale_read(scale: dict) -> dict:
    """What the plan reads of scale.json: the split's rules without their reasons, and the pieces the worn audit withdrew."""
    return {"split": {k: v for k, v in (scale.get("split") or {}).items() if k != "why" and not k.endswith("_why")},
            "worn_withdrawn": sorted(scale.get("worn_withdrawn") or {})}


def key_of(place_id: str, rows_of, scale: dict) -> str:
    text = json.dumps([place_id, rows_read(place_id, rows_of), scale_read(scale)], sort_keys=True)
    return KEY_SCHEME + hashlib.sha256(text.encode()).hexdigest()[:16]


def key(place_id: str) -> str:
    """The stock's part of a shard's key: what the plan reads of the place's stock and nothing else (rows_read,
    scale_read). Its code is no part: it stands in the plan's key as the declared version places-plan
    (tools/output_versions.json), which a fast update may set aside (build.ANY_CODE_ENV)."""
    if not stock_source(place_id).exists():
        return KEY_SCHEME + "none"
    p = STOCK_SRC / "scale.json"
    return key_of(place_id, table_rows, json.loads(p.read_text(encoding="utf-8")) if p.exists() else {})


def plugins_of(keys) -> list[str]:
    """The plugins a set of form keys come from, masters first in their load order."""
    from tools.places.own_bases import PLUGIN as OWN   # our own bases: written by the place layer, in no plugin to read
    names = {k.rsplit(":", 1)[0] for k in keys if isinstance(k, str) and ":" in k} - {OUR_PLUGIN, "ArgoniaNewWorld.esm", OWN}
    return [m for m in MASTER_ORDER] + sorted(names - set(MASTER_ORDER))


def base_dressing(rec: Records, base_worn: list[str], worn: list[str], significant) -> list[str]:
    """The pieces of a base outfit a person keeps: set dressing (the insignificant), in the slots the worn rows leave
    free, none of a piece withdrawn by the worn audit (scale.json `worn_withdrawn`)."""
    withdrawn = split.scale().get("worn_withdrawn") or {}
    taken = sum((rec.item(k) or {}).get("slots", 0) for k in worn)
    keep = []
    for x in base_worn:
        it = rec.item(x)
        if it is None or significant(x) or x in withdrawn:
            continue
        if it.get("slots", 0) & taken:
            continue                                # the worn row takes this slot
        taken |= it.get("slots", 0)
        keep.append(x)
    return keep


class Stock:
    """The place's stock rows from the database, by holder."""

    def __init__(self, w, pid: str):
        self.pid = pid
        self.containers = {(r.space_id, r.ref_id): r for r in w.rows("stock_container", place_id=pid)}
        self.container_items = defaultdict(list)
        for r in w.rows("stock_container_item", place_id=pid):
            self.container_items[(r.space_id, r.ref_id)].append(r)
        self.loose = {r.id: r for r in w.rows("stock_loose", place_id=pid)}
        self.persons = {r.id: r for r in w.rows("person", place_id=pid)}
        self.households = {r.id: r for r in w.rows("household", place_id=pid)}
        self.person_items = defaultdict(list)
        for r in w.rows("person_item"):
            if r.person_id in self.persons:
                self.person_items[r.person_id].append(r)
        self.traders = {r.person_id: r for r in w.rows("trader") if r.person_id in self.persons}
        self.trader_items = defaultdict(list)
        for r in w.rows("trader_item"):
            if r.person_id in self.persons:
                self.trader_items[r.person_id].append(r)
        self.locks = {r.id: r.level for r in w.rows("lock_level")}
        self.keys = {(r.container_space_id, r.ref_id): r for r in w.rows("stock_container_key", place_id=pid)}


class Declared:
    """The world tables as the plan may read them: each row a Read."""

    def __init__(self, w):
        self.w = w

    def rows(self, table: str, **where) -> list:
        return [Read(table, r) for r in self.w.rows(table, **where)]


def load_stock(pid: str, declared: bool = False):
    """The place's stock from the database, or None when the place has no stock source (not stocked yet). `declared`:
    rows of the columns the plan's key holds alone (the plan's own reading)."""
    if not stock_source(pid).exists():
        return None
    from tools.argonia_world import db
    from tools.newworld import frame
    w = db.open(frame.ROOT)
    return Stock(Declared(w) if declared else w, pid)


def plan(P: dict, S: dict, people: dict, ids, problem, notes: list[str], st: "Stock | None" = None,
         rec: Records | None = None) -> dict | None:
    pid = P["place"]["place_id"]
    st = st or load_stock(pid, declared=True)
    if st is None:
        return None
    rules = split.rules()
    if rec is None:
        # the plugins of the place's bases and people, and of every item its stock rows name (an item of a mod the
        # source place never used, a ladder piece of HTBM's at a KotM place, is still read: its record decides whether
        # a worn row is armour for the outfit)
        keys = [r.get("base") for r in S["refs"]] + [n.get("from") for n in (people or {}).get("npcs", [])]
        keys += [i.item_id for v in (st.container_items, st.person_items, st.trader_items) for rows in v.values() for i in rows]
        keys += [r.item_id for r in st.loose.values()]
        rec = Records.load(plugins_of(keys))
    out = {"containers": [], "outfits": [], "keys": [], "taken_out": [], "kept_loose": [], "placed_loose": []}

    def significant(k: str) -> bool:
        it = rec.item(k)
        return bool(it) and split.item_class(it, rules)[1]

    def dressing(pairs) -> list[dict]:
        """The set dressing of (key, count) pairs, each list read at level 1 as the writer flattens it."""
        got: dict[str, int] = {}
        for k, n in pairs:
            for x, c in rec.fixed(k):
                if rec.item(x) is not None and not significant(x):
                    got[x] = got.get(x, 0) + c * n
        return [{"item": x, "count": c} for x, c in got.items()]

    def sig_of(pairs) -> list[str]:
        return [x for k, n in pairs for x, _ in rec.fixed(k) if significant(x)]

    # owners: a person's actor base, a household faction of ours, a faction of the place, or a form key
    npc_of = {n["id"]: n for n in (people or {}).get("npcs", [])}
    fac_by_fk = {f["fk"]: f for f in (people or {}).get("factions", [])}
    households_used: set[str] = set()

    def faction_fk(name: str) -> str:
        return ids("fact:town" if name == "town" else f"fact:{name}")

    def owner(person=None, household=None, faction=None, where="") -> str | None:
        kind, key, wrong = owners.find(pid, person, household, faction, npc_of, st.households, lambda n: faction_fk(n) in fac_by_fk)
        if wrong:
            problem(f"stock: {where}: {wrong}")
        if kind == "household":
            households_used.add(key)
            return ids(f"fact:household:{key}")
        return npc_of[key]["fk"] if kind == "person" else faction_fk(key) if kind == "faction" else key

    # containers and loose refs, by the stock source's way of naming a ref: our id outside, the source key in a room
    def stock_ref(r: dict) -> str:
        return r["src"] if r["space"] != "exterior" and r.get("src") else r["id"]

    gone: set[str] = set()
    n_cont = 0
    seen_rows: set = set()
    bare: list[str] = []
    for r in S["refs"]:
        base = r.get("base") or ""
        sig = rec.sig(base)
        sref = stock_ref(r)
        if sig == "CONT":
            c = rec.cont(base)
            row = st.containers.get((r["space"], sref))
            source_sig = sig_of(c["items"])
            named = r.get("name")
            if row is None and not source_sig and not named and not split.container_kind(c, rules)[1]:
                continue                                # set dressing: built as the source has it
            if row is None and is_own(base) and not named:
                bare.append(f"{sref} in {r['space']}")   # a kit's own chest with no row stays the kit's empty one
                continue
            seen_rows.add((r["space"], sref))
            n_cont += 1
            items = [] if named else dressing(c["items"])
            if row is not None:
                items += [{"item": i.item_id, "count": i.count} for i in st.container_items.get((r["space"], sref), [])]
                if row.gold:
                    items.append({"item": GOLD, "count": row.gold})
                where = f"container {sref} in {r['space']}"
                r["lock"] = st.locks[row.lock_level_id] if row.lock_level_id else None
                kr = getattr(st, "keys", {}).get((r["space"], sref))
                if kr is not None and not row.lock_level_id:
                    problem(f"stock: {where}: has a key ({kr.name!r}) but no lock")
                elif kr is not None:
                    kfk = ids(f"keym:stock:{r['space']}:{sref}")
                    out["keys"].append({"fk": kfk, "edid": f"ANP_{pid}_Key{len(out['keys']) + 1:03d}",
                                        "from": KEY_TEMPLATE, "name": kr.name, "opens": r["fk"], "row": kr})
                    r["lock"] = {"level": r["lock"], "key": kfk}
                r["owner"] = owner(row.owner_person_id, row.owner_household_id, row.owner_faction, where)
            if isinstance(r.get("note"), dict):   # a paper of ours in it, its words on the place's row: {name, text}
                nfk = ids(f"book:note:{r['space']}:{sref}")
                out.setdefault("notes", []).append({"fk": nfk, "edid": f"ANP_{pid}_Note{len(out.get('notes', [])) + 1:03d}",
                                                    "from": NOTE_TEMPLATE, "name": r["note"]["name"], "text": r["note"]["text"]})
                items.append({"item": nfk, "count": 1})
            fk = ids(f"cont:stock:{r['space']}:{sref}")
            # a kit's own chest is copied from the place's copy of it (own_bases.plan_own makes that record)
            src = ids(own_copy(base)) if is_own(base) else base
            out["containers"].append({"fk": fk, "edid": f"ANP_{pid}_Stock{n_cont:03d}", "from": src, "items": items,
                                      "ref": r["fk"], "row": row is not None, **({"name": named} if named else {})})
            out["taken_out"] += [{"holder": sref, "item": x} for x in source_sig]
            r["base"] = fk
            r["stock_base_from"] = base
        elif r.get("name") and sig == "DOOR" and not (r.get("door") or r.get("src_door")):
            # a room's inner door the place names ("Runners' Room"): a copy of its base under that name; a door that
            # leads elsewhere shows where it leads, never a name of ours
            fk = ids(f"door:named:{r['space']}:{sref}")
            out.setdefault("doors", []).append({"fk": fk, "edid": f"ANP_{pid}_Door{len(out.get('doors', [])) + 1:03d}",
                                                "from": base, "name": r["name"], "ref": r["fk"]})
            r["base"] = fk
            r["stock_base_from"] = base
        elif r.get("name") and sig == "ARMO" and sref in st.loose:
            # a thing of the place's own that a player takes ("The Giant's Eye"): a copy of the held piece under that name
            row = st.loose[sref]
            fk = ids(f"item:named:{r['space']}:{sref}")
            out.setdefault("named", []).append({"fk": fk, "edid": f"ANP_{pid}_Item{len(out.get('named', [])) + 1:03d}",
                                                "from": base, "name": r["name"], "ref": r["fk"]})
            r["owner"] = owner(row.owner_person_id, None, row.owner_faction, f"loose {sref}")
            r["base"], r["stock_base_from"] = fk, base
            out["kept_loose"].append(sref)
        elif r.get("name"):
            problem(f"stock: {sref} in {r['space']}: named {r['name']!r}, but only a container, a room's inner door or a loose row's jewel "
                    f"carries a name of ours (its base {base} is a {sig})")
        elif (sig in ITEM_SIGS or sig == "LVLI") and r.get("kind") != "container":
            row = st.loose.get(sref)
            if row is None:
                if any(significant(x) for x, _ in rec.fixed(base)):
                    gone.add(r["id"])
                    out["taken_out"] += [{"holder": sref, "item": x} for x, _ in rec.fixed(base)]
                continue
            r["owner"] = owner(row.owner_person_id, None, row.owner_faction, f"loose {sref}")
            r["count"] = row.count
            out["kept_loose"].append(sref)
    for (space, sref), row in st.containers.items():
        if (space, sref) not in seen_rows:
            problem(f"stock: container row {sref} in {space} names no container of the place")
    if gone:
        lost = {r["fk"] for r in S["refs"] if r["id"] in gone}
        S["refs"][:] = [r for r in S["refs"] if r["id"] not in gone]
        for i in gone:
            S["by_id"].pop(i, None)
        unlink(S["refs"], lost)

    # new loose things
    have = {stock_ref(r) for r in S["refs"]} | set(out["kept_loose"])
    by_stock = {(r["space"], stock_ref(r)): r for r in S["refs"]}
    from tools.places.build import cell_of
    for lid, row in sorted(st.loose.items()):
        if lid in have:
            continue
        pos = [row.x, row.y, row.z] if row.x is not None else None
        if pos is None and row.on_ref_id:
            on = by_stock.get((row.space_id, row.on_ref_id))
            c = rec.raw.get((on or {}).get("stock_base_from") or (on or {}).get("base") or "")
            top = _obnd_top(c) if c is not None else None
            if on is None or top is None:
                problem(f"stock: loose {lid}: lies on {row.on_ref_id}, which is no container of {row.space_id}: give it a pos")
                continue
            pos = [on["pos"][0], on["pos"][1], on["pos"][2] + top * float(on.get("scale") or 1.0)]
        if pos is None:
            problem(f"stock: loose {lid}: neither a ref of the place nor a pos")
            continue
        new = {"id": lid, "fk": ids(f"ref:{lid}"), "base": row.item_id, "kind": "clutter", "space": row.space_id,
               "pos": pos, "rot": [0.0, 0.0, 0.0], "scale": 1.0, "count": row.count, "disabled": False,
               "persistent": False, "owner": owner(row.owner_person_id, None, row.owner_faction, f"loose {lid}"),
               "seat": {"mode": "free"}}
        if row.space_id == "exterior":
            new["cell"] = list(cell_of(*pos[:2]))
        S["refs"].append(new)
        S["by_id"][lid] = new
        out["placed_loose"].append(lid)

    # people: inventory, outfit, death item
    for n in (people or {}).get("npcs", []):
        who = n["id"]
        npc = rec.npc(n["from"]) or {}
        rows = st.person_items.get(who, [])
        # only armour and clothing make an outfit; a worn weapon is carried, and the actor draws its best one
        carried = [{"item": i.item_id, "count": i.count} for i in rows if not (i.worn and rec.sig(i.item_id) == "ARMO")]
        worn = [i.item_id for i in rows if i.worn and rec.sig(i.item_id) == "ARMO"]
        n["inventory"] = dressing(npc.get("items") or []) + carried
        base_worn = [x for k in rec.outfit(npc.get("outfit") or "") for x, _ in rec.fixed(k)]
        keep = base_dressing(rec, base_worn, worn, significant)
        ofk = ids(f"otft:stock:{who}")
        out["outfits"].append({"fk": ofk, "edid": f"{n['edid']}_StockOutfit", "items": keep + worn})
        n["outfit"] = ofk
        if npc.get("death_item") and sig_of([(npc["death_item"], 1)]):
            n["clear_death_item"] = True
        out["taken_out"] += [{"holder": who, "item": x} for x in sig_of(npc.get("items") or [])] + \
                            [{"holder": who, "item": x} for x in base_worn if significant(x)]
    for who in st.person_items:
        if who not in npc_of:
            problem(f"stock: possessions of {who}, who is no person of {pid}'s build")

    # keys: each with its one holder, a person, a container of the place or a spot
    cont_of = {c["ref"]: c for c in out["containers"]}
    for k in out["keys"]:
        kr = k.pop("row")
        one = {"item": k["fk"], "count": 1}
        if kr.holder_person_id:
            if kr.holder_person_id not in npc_of:
                problem(f"stock: key {kr.name!r}: holder {kr.holder_person_id} is no person of {pid}'s build")
                continue
            npc_of[kr.holder_person_id].setdefault("inventory", []).append(one)
            k["held"] = {"person": kr.holder_person_id}
        elif kr.holder_ref_id:
            on = by_stock.get((kr.space_id, kr.holder_ref_id))
            c = cont_of.get((on or {}).get("fk"))
            if c is None:
                problem(f"stock: key {kr.name!r}: holder {kr.holder_ref_id} in {kr.space_id} is no stocked container")
                continue
            c["items"].append(one)
            k["held"] = {"container": kr.holder_ref_id, "space": kr.space_id}
        else:
            lid = f"{pid}.key." + "".join(c if c.isalnum() else "_" for c in kr.ref_id)
            pos = [kr.x, kr.y, kr.z]
            new = {"id": lid, "fk": ids(f"ref:{lid}"), "base": k["fk"], "kind": "clutter", "space": kr.space_id,
                   "pos": pos, "rot": [0.0, 0.0, 0.0], "scale": 1.0, "disabled": False, "persistent": False,
                   "seat": {"mode": "free"}}
            if kr.space_id == "exterior":
                new["cell"] = list(cell_of(*pos[:2]))
            S["refs"].append(new)
            S["by_id"][lid] = new
            k["held"] = {"ref": new["fk"], "space": kr.space_id}

    # a door the place locks by hand with its own key and keepers (its row's `lock` {level} and `key` {name, person}
    # or {name, people}): the key made, a copy carried by each keeper, and set as the lock's key
    for r in S["refs"]:
        kd = r.get("key") if isinstance(r.get("key"), dict) else None
        if not kd or not is_door(r, rec):
            continue
        where = f"door {stock_ref(r)} in {r['space']}"
        lk = r.get("lock")
        lvl = lk.get("level") if isinstance(lk, dict) else lk
        if lvl is None:
            problem(f"stock: {where}: has a key ({kd.get('name')!r}) but no lock")
            continue
        holders = kd.get("people") or [kd.get("person")]
        if any(h not in npc_of for h in holders):
            problem(f"stock: {where}: key holders {holders} are not all people of {pid}'s build")
            continue
        kfk = ids(f"keym:door:{r['space']}:{stock_ref(r)}")
        out["keys"].append({"fk": kfk, "edid": f"ANP_{pid}_Key{len(out['keys']) + 1:03d}", "from": KEY_TEMPLATE,
                            "name": kd["name"], "opens": r["fk"], "held": {"people": holders}})
        for h in holders:
            npc_of[h].setdefault("inventory", []).append({"item": kfk, "count": 1})
        r["lock"] = {"level": st.locks.get(lvl, lvl), "key": kfk}
        r["persistent"] = True

    # traders: the merchant chest holds exactly the row's list and gold
    for c in (people or {}).get("containers", []):
        who = c.get("who")
        row = st.traders.get(who)
        if row is None:
            if who:
                notes.append(f"stock: {who} trades with no trader row: the merchant chest keeps vanilla's list at level 1")
            continue
        c["items"] = [{"item": i.item_id, "count": i.count} for i in st.trader_items.get(who, [])] + \
                     ([{"item": GOLD, "count": row.gold}] if row.gold else [])
    # the stock a hearing changes for good: a levelled list in the chest under a global the hearing sets
    hearing_stock.apply(pid, (people or {}).get("containers", []), ids, problem, REPO)
    for who in st.traders:
        if not any(c.get("who") == who for c in (people or {}).get("containers", [])):
            problem(f"stock: trader row of {who}, who has no merchant chest (no trader-* service in people.jsonl)")

    # rooms: owner, public flag, the way-in door's lock and its key with every member (stock/doors.py)
    lock_doors(P, S, people, st, ids, out, npc_of, households_used)
    spare_keys(S, stock_ref, cont_of, ids, out, problem)
    for who, space in doors.strangers(P.get("people") or [], _rooms(P, st)):
        problem(f"stock: {who} works in {space}, a private room not on its lock list: a player sent to them there trespasses")

    # household factions: one of ours per owning household, every member at rank 0
    for hid in sorted(households_used):
        fk = ids(f"fact:household:{hid}")
        if not any(f["fk"] == fk for f in people["factions"]):  # a couple's shared bed made it already (people)
            people["factions"].append({"fk": fk, "edid": f"ANP_{pid}_Household_{_edid(hid)}", "name": f"{hid} household"})
        for p in st.persons.values():
            if p.household_id == hid and p.id in npc_of and not any(f["faction"] == fk for f in npc_of[p.id]["factions"]):
                npc_of[p.id]["factions"].append({"faction": fk, "rank": 0})
    if bare:
        notes.append(f"stock: {len(bare)} chests, barrels or sacks of a kit's own have no stock row and stand empty: "
                     + ", ".join(bare[:6]) + (", ..." if len(bare) > 6 else ""))
    out["counts"] = {"containers": len(out["containers"]), "rows": sum(c["row"] for c in out["containers"]),
                     "outfits": len(out["outfits"]), "keys": len(out["keys"]), "kept_loose": len(out["kept_loose"]),
                     "placed_loose": len(out["placed_loose"]), "taken_out": len(out["taken_out"])}
    return out


def is_door(r: dict, rec) -> bool:
    """Whether a row is a door: by its own word (a kit's gate is a base of ours, in none of the records read) or by
    its base's record."""
    return r.get("kind") == "door" or rec.sig(r.get("stock_base_from") or r.get("base") or "") == "DOOR"


def spare_keys(S: dict, stock_ref, cont_of: dict, ids, out: dict, problem) -> None:
    """A second copy of a key of the place, lying in a container for the player to find: the container's row has
    `spare_key` {"space", "ref"} (the locked container or hand-keyed door it opens) or {"room"} (the room whose way-in doors it opens)."""
    made = {k["fk"] for k in out["keys"]}
    for r in S["refs"]:
        sk = r.get("spare_key")
        if not sk:
            continue
        where = f"stock: {stock_ref(r)} in {r['space']}: spare key {sk}"
        c = cont_of.get(r["fk"])
        door = any(isinstance(x.get("key"), dict) and x["space"] == sk.get("space") and stock_ref(x) == sk.get("ref") for x in S["refs"])
        fk = ids(f"keym:door:{sk['room']}" if "room" in sk else f"keym:{'door' if door else 'stock'}:{sk['space']}:{sk['ref']}")
        if c is None:
            problem(f"{where}: lies in no stocked container")
        elif fk not in made:
            problem(f"{where}: no key of the place opens that")
        else:
            c["items"].append({"item": fk, "count": 1})
            out.setdefault("spares", []).append({"fk": fk, "space": r["space"], "ref": stock_ref(r)})


def _rooms(P: dict, st) -> dict:
    persons = {k: {"household_id": getattr(p, "household_id", None), "wealth": getattr(p, "person_wealth_band_id", None)} for k, p in st.persons.items()}
    households = {k: {"home_space": getattr(h, "home_space", None)} for k, h in (getattr(st, "households", None) or {}).items()}
    return doors.kinds(P.get("people") or [], households, persons)


def lock_doors(P: dict, S: dict, people: dict, st, ids, out: dict, npc_of: dict, households_used: set) -> None:
    """Each lived-in or worked room as Skyrim keeps its towns' (stock/doors.py): owned by its household (a shop with no
    household by its trader's vendor faction), public only for an inn or barracks, and its way-in door locked by the
    household's wealth (Adept for a shop) with a key of ours in every holder's inventory. What a hand already set (a
    room's owner, a door's lock) stands."""
    pid = P["place"]["place_id"]
    persons = {k: {"household_id": getattr(p, "household_id", None), "wealth": getattr(p, "person_wealth_band_id", None)} for k, p in st.persons.items()}
    households = {k: {"home_space": getattr(h, "home_space", None)} for k, h in (getattr(st, "households", None) or {}).items()}
    rooms = doors.kinds(P.get("people") or [], households, persons)
    vendor = {f["fk"] for f in (people or {}).get("factions", []) if f.get("vendor")}
    # a hostile place's rooms are no one's, as Skyrim's bandit lairs (LostKnifeHideout01, BleakFallsBarrow01: no
    # owner): a stranger there is an intruder to fight, never a trespasser to warn; each sleeper keeps their own bed and
    # each chest the owner its stock row names
    from tools.places.spacing import disposition
    hostile_place = disposition(pid) == "hostile"
    for I in S.get("interiors") or []:
        room = rooms.get(I["space"])
        if room is None or (hostile_place and not I.get("owner")):
            continue
        if not I.get("owner"):
            if room["household"]:
                households_used.add(room["household"])
                I["owner"] = ids(f"fact:household:{room['household']}")
            elif room.get("market"):
                # a market hall is the hall's own, as Skyrim's shared halls are (RiftenRaggedFlagonFaction owns the
                # Ragged Flagon, RiftenBeeandBarbFaction the Bee and Barb, both public): a faction of ours whose
                # members are every seller there, never one seller's vendor faction
                fk = ids(f"fact:hall:{I['space']}")
                if not any(f["fk"] == fk for f in people["factions"]):
                    people["factions"].append({"fk": fk, "edid": f"ANP_{pid}_Household_{_edid(I['space'])}Hall",
                                               "name": f"{I.get('name') or I['space']}"})
                for h in room["holders"]:
                    if h in npc_of and not any(f["faction"] == fk for f in npc_of[h]["factions"]):
                        npc_of[h]["factions"].append({"faction": fk, "rank": 0})
                I["owner"] = fk
            elif room.get("trader") in npc_of:
                I["owner"] = next((f["faction"] for f in npc_of[room["trader"]]["factions"] if f["faction"] in vendor), None)
        I["public"] = room["kind"] == "public"
        lvl = doors.level(room)
        holders = [h for h in room["holders"] if h in npc_of]
        # a private room with people: its Lock List (every holder's actor base: the household of a home, the workers of
        # a shop) and its locked way-in doors owned by the room's owner, as Skyrim.esm's (WhiterunBelethorsGoodsFormList
        # on Belethor's shop, the inner door owned by WhiterunBelethorsGoodsFaction): the owner's work or eat package
        # unlocks the owned doors, and they relock when the last one on the list leaves or sleeps. A public room has none.
        I.pop("lock_list", None)
        if room["kind"] != "public" and holders and I.get("owner"):
            n = sum(1 for J in S.get("interiors") or [] if J.get("lock_list")) + 1
            I["lock_list"] = {"fk": ids(f"flst:lock:{I['space']}"), "edid": f"ANP_{pid}_LockList{n:03d}",
                              "members": [npc_of[h]["fk"] for h in holders]}
            for d in doors.way_in(S["refs"], I["space"], I.get("parent") or "exterior"):
                if not d.get("owner"):
                    d["owner"] = I["owner"]
                d["persistent"] = True
        if lvl is None or not holders:
            continue
        for d in doors.way_in(S["refs"], I["space"], I.get("parent") or "exterior"):
            if d.get("lock"):
                continue
            kfk = ids(f"keym:door:{I['space']}")
            if not any(k["fk"] == kfk for k in out["keys"]):
                out["keys"].append({"fk": kfk, "edid": f"ANP_{pid}_Key{len(out['keys']) + 1:03d}", "from": KEY_TEMPLATE,
                                    "name": f"{I.get('name') or I['space']} Key", "opens": d["fk"],
                                    "held": {"people": holders}})
                for h in holders:
                    npc_of[h].setdefault("inventory", []).append({"item": kfk, "count": 1})
            d["lock"] = {"level": st.locks.get(lvl, doors.LEVELS[lvl]), "key": kfk}
            d["persistent"] = True


def unlink(refs: list[dict], lost: set) -> None:
    """A thing taken out of the place takes its links with it: a ref that linked to it (a source trigger to the item it
    watches) or had it as its enable parent keeps no link to a ref the build no longer holds."""
    for r in refs:
        if r.get("linked"):
            r["linked"] = [ln for ln in r["linked"] if ln.get("ref") not in lost]
        if r.get("enable_parent") in lost:
            r.pop("enable_parent")
            r.pop("enable_parent_flags", None)


def _obnd_top(rec) -> float | None:
    d = rec.sub("OBND")
    if not d or len(d) < 12:
        return None
    import struct
    return float(struct.unpack_from("<6h", d)[5])


def _edid(s: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in s.split(".", 1)[-1])
