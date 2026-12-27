"""What the build makes of a place's stock (tools/places/stock/plan.py) and what its check proves
(tools/places/stock/verify.py), on small fixtures with no game data."""
import copy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import stock_fixture as SF  # noqa: E402

from tools.places.stock import plan as stockplan  # noqa: E402
from tools.places.stock import verify  # noqa: E402

LIST, CHEST, BASE_NPC, OUTFIT, FURS, TUNIC, BOOTS, FURS2 = ("Skyrim.esm:0A0001", "Skyrim.esm:0A0002", "Skyrim.esm:0A0003",
                                                           "Skyrim.esm:0A0004", "Skyrim.esm:0A0005", "Skyrim.esm:0A0006",
                                                           "Skyrim.esm:0A0007", "Skyrim.esm:0A0008")
SHEET = "Skyrim.esm:10F786"
ITEMS = {SHEET: ("BOOK", 0, (), 0), SF.GOLD: ("MISC", 1, (), 0), SF.DAGGER: ("WEAP", 10, ("WeapMaterialIron",), 0), SF.APPLE: ("ALCH", 3, (), 0),
         SF.RING: ("ARMO", 30, ("ArmorJewelry",), 0x40), SF.SCROLL: ("SCRL", 25, (), 0),
         FURS: ("ARMO", 50, ("ArmorLight",), 0x4), TUNIC: ("ARMO", 2, ("ArmorClothing",), 0x4),
         BOOTS: ("ARMO", 2, ("ArmorClothing",), 0x80), SF.SWORD: ("WEAP", 45, ("WeapMaterialSteel",), 0),
         FURS2: ("ARMO", 50, ("ArmorLight",), 0x8)}


class Rec:
    """The Records calls plan.py makes, over a few made-up records: a chest holding a levelled list (an apple at
    level 1, a dagger at 10), a person base with furs and a tunic and boots in a levelled outfit, carrying a dagger."""
    raw: dict = {}

    def sig(self, k):
        return {CHEST: "CONT", LIST: "LVLI", BASE_NPC: "NPC_"}.get(k) or (ITEMS[k][0] if k in ITEMS else None)

    def item(self, k):
        if k not in ITEMS:
            return None
        sig, value, kws, slots = ITEMS[k]
        return {"key": k, "sig": sig, "value": value, "keywords": list(kws), "ench": None, "slots": slots,
                "food": k == SF.APPLE, "edid": k, "name": k}

    def cont(self, k):
        return {"key": k, "edid": "CommonChest", "name": "Chest", "model": "", "items": [(LIST, 1), (SF.DAGGER, 1)],
                "respawns": True} if k == CHEST else None

    def lvli(self, k):
        return {"flags": 0, "entries": [(1, SF.APPLE, 2), (10, SF.DAGGER, 1)]} if k == LIST else None

    def fixed(self, k):
        return [(SF.APPLE, 2)] if k == LIST else [(k, 1)]

    def npc(self, k):
        return {"items": [(SF.DAGGER, 1)], "outfit": OUTFIT, "death_item": None} if k == BASE_NPC else None

    def outfit(self, k):
        return [FURS, TUNIC, BOOTS] if k == OUTFIT else []


def place():
    refs = [{"id": "X.esm:000009", "src": "X.esm:000009", "fk": "P:1", "space": "house", "base": CHEST, "kind": "container",
             "pos": [0, 0, 0]},
            {"id": "house/X.esm:00000A", "src": "X.esm:00000A", "fk": "P:2", "space": "house", "base": SF.SCROLL,
             "kind": "clutter", "pos": [0, 0, 0]},
            {"id": "house/X.esm:00000B", "src": "X.esm:00000B", "fk": "P:3", "space": "house", "base": SF.SCROLL,
             "kind": "clutter", "pos": [0, 0, 0]}]
    S = {"refs": refs, "by_id": {r["id"]: r for r in refs}}
    people = {"npcs": [{"id": "t.head", "fk": "P:10", "from": BASE_NPC, "edid": "ANP_t_head", "factions": []},
                       {"id": "t.guard", "fk": "P:11", "from": BASE_NPC, "edid": "ANP_t_guard", "factions": []}],
              "factions": [{"fk": "P:20", "name": "t town"}],
              "containers": [{"fk": "P:30", "edid": "chest", "from": "Skyrim.esm:0C644F", "who": "t.head"}]}
    row = NS(space_id="house", ref_id="X.esm:000009", owner_person_id=None, owner_household_id="t.household.house",
             owner_faction=None, lock_level_id="Novice", gold=30)
    st = NS(containers={("house", "X.esm:000009"): row},
            container_items={("house", "X.esm:000009"): [NS(item_id=SF.RING, count=1)]},
            loose={"X.esm:00000A": NS(id="X.esm:00000A", space_id="house", item_id=SF.SCROLL, count=1, owner_person_id=None,
                                      owner_faction="t.household.house", x=None, y=None, z=None, on_ref_id=None)},
            persons={"t.head": NS(id="t.head", household_id="t.household.house"),
                     "t.guard": NS(id="t.guard", household_id="t.household.house")},
            households={"t.household.house": NS(id="t.household.house")},
            person_items={"t.guard": [NS(item_id=SF.SWORD, count=1, worn=True), NS(item_id=SF.GOLD, count=5, worn=False),
                                      NS(item_id=FURS2, count=1, worn=True)]},
            traders={"t.head": NS(gold=500)}, trader_items={"t.head": [NS(item_id=SF.DAGGER, count=3)]},
            locks={"Novice": 1})
    return {"place": {"place_id": "t"}}, S, people, st


class Ids:
    def __init__(self):
        self.ids = {}

    def __call__(self, key):
        return self.ids.setdefault(key, f"P:{0x100 + len(self.ids):X}")


def run():
    P, S, people, st = place()
    problems, notes = [], []
    out = stockplan.plan(P, S, people, Ids(), problems.append, notes, st=st, rec=Rec())
    return out, S, people, problems


def test_a_stock_row_makes_a_container_of_ours_with_set_dressing_row_and_gold():
    out, S, people, problems = run()
    assert not problems, problems
    c = out["containers"][0]
    assert {(i["item"], i["count"]) for i in c["items"]} == {(SF.APPLE, 2), (SF.RING, 1), (SF.GOLD, 30)}  # never the dagger
    ref = S["by_id"]["X.esm:000009"]
    assert ref["base"] == c["fk"] and ref["lock"] == 1 and ref["owner"] == people["factions"][-1]["fk"]
    assert all({"faction": ref["owner"], "rank": 0} in n["factions"] for n in people["npcs"])  # the household's faction


def test_significant_loose_without_a_row_is_not_built_and_a_row_keeps_its_ref():
    out, S, _people, _ = run()
    assert "house/X.esm:00000B" not in S["by_id"] and "house/X.esm:00000A" in S["by_id"]
    assert out["kept_loose"] == ["X.esm:00000A"] and S["by_id"]["house/X.esm:00000A"]["count"] == 1


def test_people_carry_their_rows_and_wear_an_outfit_of_ours():
    out, _S, people, _ = run()
    guard = people["npcs"][1]
    assert guard["inventory"] == [{"item": SF.SWORD, "count": 1}, {"item": SF.GOLD, "count": 5}]  # the base's dagger goes
    outfit = next(o for o in out["outfits"] if o["fk"] == guard["outfit"])
    assert set(outfit["items"]) == {TUNIC, BOOTS, FURS2}       # the furs go; worn armour and set dressing in free slots
    head = people["npcs"][0]
    assert head["inventory"] == [] and next(o for o in out["outfits"] if o["fk"] == head["outfit"])["items"] == [TUNIC, BOOTS]


def test_a_trader_row_fills_the_merchant_chest():
    _out, _S, people, _ = run()
    assert people["containers"][0]["items"] == [{"item": SF.DAGGER, "count": 3}, {"item": SF.GOLD, "count": 500}]


def test_a_place_without_a_stock_source_is_built_as_before(monkeypatch):
    P, S, people, _st = place()
    monkeypatch.setattr(stockplan, "load_stock", lambda pid, declared=False: None)
    assert stockplan.plan(P, S, people, Ids(), print, []) is None


def test_the_good_stock_passes():
    ctx = {"stock": SF.stock(), "plan": {"refs": []}}
    assert verify.check_stock(ctx) == [] and verify.check_promises(ctx) == []


BROKEN = {
    "untraced": lambda X: X["built"]["containers"][("house", "X.esm:000009")]["contents"].append((SF.DAGGER, 1)),
    "row not built": lambda X: X["built"]["loose"].clear(),
    "wrong owner": lambda X: X["built"]["containers"][("house", "X.esm:000009")].update(owner=None),
    "wrong lock": lambda X: X["built"]["containers"][("house", "X.esm:000009")].update(lock=25),
    "respawns": lambda X: X["built"]["containers"][("house", "X.esm:000009")].update(respawns=True),
    "over the tier": lambda X: X["containers"][0].update(tier="T3"),
    "over budget": lambda X: X["containers"][0]["items"].append((SF.SWORD, 3)),
    "never": lambda X: X["person_items"]["t.head"].append((SF.NORD, 1, False)),
    "ledger": lambda X: X["items"][SF.SWORD].update(tier="T6"),
    "above the band": lambda X: X["person_items"]["t.head"].append((SF.EBONY, 1, False)),
    "too much gold": lambda X: X["person_items"]["t.head"].append((SF.GOLD, 100, False)),
    "chest unlisted": lambda X: X["built"]["chests"]["t.head"]["contents"].append((SF.SWORD, 1)),
    "worn not built": lambda X: X["built"]["npcs"]["t.head"]["outfit_items"].clear(),
    "set dressing row not built": lambda X: X["containers"][0]["items"].append((SF.APPLE, 5)),
}


@pytest.mark.parametrize("name", list(BROKEN))
def test_each_broken_stock_fails(name):
    X = copy.deepcopy(SF.stock())
    BROKEN[name](X)
    assert verify.check_stock({"stock": X, "plan": {"refs": []}}), name


def test_an_open_promise_fails():
    X = SF.stock()
    X["deliveries"].append({"give_seq": 2, "kind": "treasure", "detail": "x", "status": "open", "by": "record",
                            "person": None, "ref": None, "why": "nothing delivers it"})
    assert verify.check_promises({"stock": X})


def test_summary_counts_and_ranks():
    s = verify.summary(SF.stock())
    assert s["containers_authored"] == 1 and s["top"][0]["value"] == 45 and s["gold"] == 30 + 12 + 5


def test_a_studio_save_records_the_owner_s_words_at_the_owner_s_tier():
    from tools.places import edits
    note0 = {"aspect": "backstory", "text": "an agent's line", "tier": "AGENT_INVENTED"}
    person = {"id": "t.p", "name": "Ada", "notes": [note0]}
    files = {"place": {"place_id": "t"}, "spaces": {}, "clear": [], "land": [], "paths": [], "people": [],
             "identities": {"place_id": "t", "households": [], "people": [person]},
             "stock": {"place_id": "t", "possessions": [{"person": "t.p", "items": [], "why": "derived",
                                                         "why_tier": "AGENT_INVENTED"}]}}
    p1 = {**person, "notes": [{"aspect": "backstory", "text": "the owner's line", "tier": "AGENT_INVENTED"}]}
    pos0 = files["stock"]["possessions"][0]
    pos1 = {**pos0, "items": [{"item": SF.RING, "count": 1, "worn": True, "why": "the owner wants a ring"}]}
    pos2 = {**pos1, "items": pos1["items"] + [{"item": SF.DAGGER, "count": 1, "worn": True, "why": "and a knife"}]}
    save = {"save_id": "s1", "place_id": "t", "ops": [   # as an older client wrote it: no marks, ops chained by before
        {"n": 1, "op": "identity.edit", "person": p1, "before": person},
        {"n": 2, "op": "stock.possessions.set", "possessions": pos1, "before": pos0},
        {"n": 3, "op": "stock.possessions.set", "possessions": pos2, "before": pos1}]}
    out = edits.apply_save(files, save)
    assert out["identities"]["people"][0]["notes"][0]["tier"] == edits.OWNER_TIER
    got = out["stock"]["possessions"][0]
    assert got["why_tier"] == "AGENT_INVENTED"                                   # the agent's kept words keep theirs
    assert [i.get("why_tier") for i in got["items"]] == [edits.OWNER_TIER, edits.OWNER_TIER]


def test_a_derive_never_overwrites_the_owner_s_rows_and_reports_the_difference():
    from tools.places.stock.derive import keep_owner_rows
    owner = {"person": "t.p", "items": [{"item": SF.RING, "count": 1, "why": "mine", "why_tier": "OWNER_STATED"}], "why": "x"}
    agent = {"person": "t.q", "items": [], "why": "y", "why_tier": "AGENT_INVENTED"}
    doc = {"possessions": [{"person": "t.p", "items": [], "why": "derived"}, {"person": "t.q", "items": [], "why": "new"}]}
    keep_owner_rows(doc, {"possessions": [owner, agent]})
    assert doc["possessions"][0] == owner and doc["possessions"][1]["why"] == "new"   # the agent's row is the derive's
    assert doc["owner_kept"] == [{"list": "possessions", "key": ["t.p"], "derived": {"person": "t.p", "items": [], "why": "derived"}}]


def test_the_scale_s_explicit_lists_win_over_value_everywhere_a_tier_is_computed():
    from tools.places.stock import split
    from tools.places.studio import stock as studio
    sc = split.scale()
    black = {"edid": "SoulGemBlack", "keywords": ["VendorItemSoulGem"], "value": 300}    # T3 by value alone
    grand = {"edid": "SoulGemGrand", "keywords": ["VendorItemSoulGem"], "value": 200}    # T2 by value alone
    assert split.item_tier(black, sc)[0] == "T6" and split.item_tier(grand, sc)[0] == "T5"
    assert studio._listed_tier(black, sc)[0] == "T6"                                     # the studio reads the same rule
    assert split.item_tier({"edid": "GemRuby", "keywords": ["VendorItemGem"], "value": 200}, sc)[0] == "T3"


def test_an_enchanted_thing_takes_its_enchantment_s_grade_and_an_unmeasured_one_stays_unknown():
    from tools.places.stock import split
    sc = split.scale()
    arcing = {"edid": "EnchIronSwordShock03", "keywords": ["WeapMaterialIron"], "value": 25, "ench": "Skyrim.esm:045F6F",
              "ench_grade": 3}
    assert split.item_tier(arcing, sc) == ("T3", "its enchantment's grade (3)")
    assert split.item_tier({**arcing, "ench": None, "ench_grade": None}, sc)[0] == "T1"
    assert split.item_tier({"edid": "Thing", "keywords": []}, sc) == (None, "")
    assert split.item_tier({"edid": "Thing", "keywords": [], "value": 260}, sc)[0] == "T3"


def _keyed(**holder):
    P, S, people, st = place()
    row = {"ref_id": "X.esm:000009", "name": "Chest Key", "holder_person_id": None, "holder_ref_id": None,
           "space_id": "house", "x": None, "y": None, "z": None, "why": "the head keeps it"}
    st.keys = {("house", "X.esm:000009"): NS(**{**row, **holder})}
    problems = []
    out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=Rec())
    return out, S, people, problems


def test_a_keyed_lock_gets_one_key_of_ours_carried_by_its_holder():
    out, S, people, problems = _keyed(holder_person_id="t.head", space_id=None)
    assert not problems, problems
    k = out["keys"][0]
    assert k["name"] == "Chest Key" and k["from"] == stockplan.KEY_TEMPLATE and k["held"] == {"person": "t.head"}
    assert S["by_id"]["X.esm:000009"]["lock"] == {"level": 1, "key": k["fk"]}
    assert {"item": k["fk"], "count": 1} in people["npcs"][0]["inventory"]


def test_a_note_on_a_container_ref_is_a_paper_of_ours_in_it():
    P, S, people, st = place()
    S["by_id"]["X.esm:000009"]["note"] = {"name": "To Whoever Digs Here Next", "text": "Do not come alone."}
    problems = []
    out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=Rec())
    n = out["notes"][0]
    assert not problems and n["name"] == "To Whoever Digs Here Next" and n["from"] == stockplan.NOTE_TEMPLATE
    assert {"item": n["fk"], "count": 1} in out["containers"][0]["items"]


def test_a_note_on_a_loose_sheet_is_read_where_it_lies():
    P, S, people, st = place()
    r = {"id": "t.LOOK1", "src": "t.LOOK1", "fk": "P:9", "space": "house", "base": SHEET, "kind": "clutter", "pos": [0, 0, 0],
         "note": {"name": "The Gang's Work Roll", "text": "Owes: 310"}}
    S["refs"].append(r)
    S["by_id"][r["id"]] = r
    problems = []
    out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=Rec())
    n = next(n for n in out["notes"] if n["name"] == "The Gang's Work Roll")
    assert not problems and r["base"] == n["fk"] and n["from"] == stockplan.NOTE_TEMPLATE and n["text"] == "Owes: 310"


def test_a_key_lies_at_its_spot_or_in_a_container():
    out, S, _people, problems = _keyed(x=1.0, y=2.0, z=3.0)
    assert not problems and S["by_id"]["t.key.X_esm_000009"]["base"] == out["keys"][0]["fk"]
    out, _S, _people, problems = _keyed(holder_ref_id="X.esm:000009")
    assert not problems and {"item": out["keys"][0]["fk"], "count": 1} in out["containers"][0]["items"]


def test_a_spare_key_lies_in_a_container_beside_its_keeper_s():
    for opens, bad in (({"space": "house", "ref": "X.esm:000009"}, 0), ({"room": "nowhere"}, 1)):
        P, S, people, st = place()
        st.keys = {("house", "X.esm:000009"): NS(ref_id="X.esm:000009", name="Chest Key", holder_person_id="t.head",
                                                 holder_ref_id=None, space_id=None, x=None, y=None, z=None, why="")}
        S["by_id"]["X.esm:000009"]["spare_key"] = opens
        problems = []
        out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=Rec())
        assert len([p for p in problems if "spare key" in p]) == bad, problems
        lies = {"item": out["keys"][0]["fk"], "count": 1} in out["containers"][0]["items"]
        assert lies == (not bad) and len(out.get("spares", [])) == (not bad)


def test_a_spare_key_opens_a_door_the_place_keys_by_hand():
    P, S, people, st = place()
    door = {"id": "gate", "fk": "X.esm:0000D0", "base": "X.esm:0000D1", "space": "house", "lock": {"level": "Adept"},
            "key": {"name": "Store Key", "person": "t.head"}}
    S["refs"].append(door)
    S["by_id"]["X.esm:000009"]["spare_key"] = {"space": "house", "ref": "gate"}
    rec, problems = Rec(), []
    sig = rec.sig
    rec.sig = lambda b: "DOOR" if b == "X.esm:0000D1" else sig(b)
    out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=rec)
    assert not [p for p in problems if "spare key" in p], problems
    assert {"item": door["lock"]["key"], "count": 1} in out["containers"][0]["items"]


def test_a_key_with_an_unknown_holder_is_a_problem():
    _out, _S, _people, problems = _keyed(holder_person_id="t.nobody", space_id=None)
    assert problems and "no person" in problems[0]


KEY = "ArgoniaNWPlaces.esp:0100AA"


def _keyed_stock():
    X = copy.deepcopy(SF.stock())
    X["keys"] = [{"lock": ("house", "X.esm:000009"), "name": "Chest Key", "holder": ("person", "t.head")}]
    X["built"]["lock_keys"] = {("house", "X.esm:000009"): KEY}
    X["built"]["key_held"] = {KEY: [("person", "t.head")]}
    return X


KEY_BROKEN = {
    "the lock has no key": lambda X: X["built"]["lock_keys"].clear(),
    "the key is placed nowhere": lambda X: X["built"]["key_held"].update({KEY: []}),
    "the key has the wrong holder": lambda X: X["built"]["key_held"].update({KEY: [("person", "t.guard")]}),
    "a key opens nothing": lambda X: X["built"]["key_held"].update({"P:9": [("spot", "P:8")]}),
}


def test_a_keyed_lock_with_its_key_held_passes():
    assert verify.check_stock({"stock": _keyed_stock(), "plan": {"refs": []}}) == []


@pytest.mark.parametrize("name", list(KEY_BROKEN))
def test_each_key_fault_fails(name):
    X = _keyed_stock()
    KEY_BROKEN[name](X)
    assert [b for b in verify.check_stock({"stock": X, "plan": {"refs": []}}) if b.startswith("keys:")], name


def test_a_row_the_ladder_retiered_is_owed_not_failing_and_a_row_always_wrong_still_fails():
    X = copy.deepcopy(SF.stock())
    X["person_items"]["t.head"].append((SF.EBONY, 1, False))
    X["built"]["npcs"]["t.head"]["inventory"].append((SF.EBONY, 1))
    X["items"][SF.EBONY]["legacy_tier"] = "T1"        # stocked as T1 under the keyword rule, T5 on the ladder
    assert verify.check_stock({"stock": X, "plan": {"refs": []}}) == [] and X["owed"]
    X = copy.deepcopy(SF.stock())
    X["person_items"]["t.head"].append((SF.EBONY, 1, False))
    X["built"]["npcs"]["t.head"]["inventory"].append((SF.EBONY, 1))
    assert verify.check_stock({"stock": X, "plan": {"refs": []}})      # no legacy tier that fits: it fails


DOOR = "Skyrim.esm:0A0009"


class DoorRec(Rec):
    def sig(self, k):
        return "DOOR" if k == DOOR else super().sig(k)


def _door(**row):
    P, S, people, st = place()
    door = {"id": "t.door", "src": "X.esm:00000C", "fk": "P:4", "space": "house", "base": DOOR, "kind": "door",
            "pos": [0, 0, 0], **row}
    S["refs"].append(door)
    S["by_id"][door["id"]] = door
    st.locks = {"Novice": 1, "Adept": 50}
    problems = []
    out = stockplan.plan(P, S, people, Ids(), problems.append, [], st=st, rec=DoorRec())
    return out, door, people, problems


def test_the_records_reader_reads_door_records():
    from tools.places.stock import records
    assert "DOOR" in records.SIGS   # else a named door's base reads as nothing and the stock plan refuses its name


def test_a_named_inner_door_is_a_copy_of_its_base_under_the_name():
    out, door, _people, problems = _door(name="Runners' Room")
    assert not problems, problems
    d = out["doors"][0]
    assert d["name"] == "Runners' Room" and d["from"] == DOOR and door["base"] == d["fk"]
    _out, _d, _people, problems = _door(name="Runners' Room", door={"to_space": "elsewhere"})
    assert problems and "inner door" in problems[0]


def test_a_door_locked_by_hand_gets_one_key_a_copy_with_each_keeper():
    out, door, people, problems = _door(name="Runners' Room", lock={"level": "Adept"},
                                        key={"name": "Runners' Room Key", "people": ["t.head", "t.guard"]})
    assert not problems, problems
    k = out["keys"][-1]
    assert k["name"] == "Runners' Room Key" and k["opens"] == door["fk"] and door["lock"] == {"level": 50, "key": k["fk"]}
    assert all({"item": k["fk"], "count": 1} in n["inventory"] for n in people["npcs"])
    _out, _d, _people, problems = _door(lock={"level": "Adept"}, key={"name": "K", "person": "t.nobody"})
    assert problems and "key holders" in problems[0]
    _out, _d, _people, problems = _door(key={"name": "K", "person": "t.head"})
    assert problems and "no lock" in problems[0]


def test_a_locked_chest_is_owned_unless_a_loot_promise_names_it():
    """Only bodies, the wild and the ruined are nobody's (place-stock): a locked chest of nobody in a friendly place
    fails, the boss chest a loot promise (`boss-chest`) is delivered by passes."""
    X = copy.deepcopy(SF.stock())
    X["containers"][0].update(owner_household=None, security="S3")
    X["built"]["containers"][("house", "X.esm:000009")].update(owner=None)
    assert [b for b in verify.check_stock({"stock": X, "plan": {"refs": []}}) if "but nobody's" in b]
    X["deliveries"].append({"give_seq": 0, "kind": "boss-chest", "detail": "", "status": "delivered", "by": "container",
                            "person": None, "ref": "X.esm:000009", "why": "the gaoler's chest"})
    assert not [b for b in verify.check_stock({"stock": X, "plan": {"refs": []}}) if "but nobody's" in b]


def test_a_find_nobody_owns_may_be_locked():
    """Highwater's strongbox: a flood carried it in, and the record gives it as `treasure` to whoever finds it."""
    X = copy.deepcopy(SF.stock())
    X["containers"][0].update(owner_household=None, security="S2")
    X["built"]["containers"][("house", "X.esm:000009")].update(owner=None)
    X["deliveries"].append({"give_seq": 0, "kind": "treasure", "detail": "", "status": "delivered", "by": "container",
                            "person": None, "ref": "X.esm:000009", "why": "a flood's strongbox"})
    assert not [b for b in verify.check_stock({"stock": X, "plan": {"refs": []}}) if "but nobody's" in b]


def test_a_chest_an_exception_row_calls_nobody_s_may_be_locked():
    """Ysan's one chest in the drowned hall, past its dreugh: its row says why nobody owns it (`owner_exception`)."""
    X = copy.deepcopy(SF.stock())
    X["containers"][0].update(owner_household=None, security="S2")
    X["built"]["containers"][("house", "X.esm:000009")].update(owner=None)
    X["exceptions"] = {("house", "X.esm:000009"): {"ruling": "r", "why": "in a flooded ruin"}}
    assert not [b for b in verify.check_stock({"stock": X, "plan": {"refs": []}}) if "but nobody's" in b]
