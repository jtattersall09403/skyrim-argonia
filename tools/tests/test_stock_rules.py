"""The owner's stock rules judged on a place's source rows (tools/places/stock/rules.py)."""
import json
import re
from types import SimpleNamespace as NS

import pytest

from tools.places.stock import fill, rules, split

ITEMS = {i["id"]: i for i in json.loads((split.STOCK / "items.json").read_text())["items"]}
BONE, LEGION, GRAND, BLACK, STEW = "PrvtI_ArgonianWeapons.esp:00082D", "Here There Be Monsters - Curse of Cipactli.esp:113E1E", \
    "Skyrim.esm:02E4FC", "Skyrim.esm:02E500", "King of the Murkmire.esp:1C1C86"
POTION = "Skyrim.esm:03EADD"
KW = {BONE: ["VendorItemWeapon"], LEGION: ["VendorItemWeapon"], GRAND: ["VendorItemSoulGem"], BLACK: ["VendorItemSoulGem"],
      STEW: ["VendorItemFood"], POTION: ["VendorItemPotion"]}


class W:
    """A world of one place."""
    def __init__(self, kind="village", ceiling="T4", band="P4", hostile=False):
        self.kind, self.wealth = kind, NS(ceiling_tier_id=ceiling, open_tier_id="T1", place_wealth_band_id=band)
        self.danger = NS(disposition_id="hostile" if hostile else "friendly", reward_band_id="D3")

    def get(self, table, _id):
        return NS(place_kind_id=self.kind, region_id="r") if table == "place" else self.wealth

    def rows(self, table, **_):
        return {"place_danger": [self.danger], "person": [NS(id="p.a", person_wealth_band_id="W3", person_role_id="resident", household_id="h")],
                "region_material": [NS(material_id="bone", band="local")]}.get(table, [])


def place(tmp_path, items=(), kind="trader-general", folk=None, **doc):
    d = tmp_path / "newworld/places/p"
    (d / "spaces/exterior").mkdir(parents=True, exist_ok=True)
    (d / "people.jsonl").write_text(json.dumps(folk or {"id": "p.a", "name": "A", "services": [{"seq": 1, "kind": kind}]}) + "\n")
    doc = {"traders": [{"person": "p.a", "give_seq": 1, "items": [{"item": i, "count": 1, "why": "w"} for i in items]}], **doc}
    bases = {k: {"type": ITEMS[k]["record"], "keywords": v, "edid": ITEMS[k]["edid"]} for k, v in KW.items()}
    return doc, bases


def judge(tmp_path, only, items=(), w=None, kind="trader-general", bases=None, **doc):
    d, b = place(tmp_path, items, kind, **doc)
    return rules.judge(rules.Place("p", tmp_path / "newworld/places", w or W(), d, {**b, **(bases or {})}), {only})


def test_every_rule_of_the_table_is_judged_or_says_why_not():
    assert [n for n, *_ in rules.TABLE] == list(range(1, 35))
    said = {w for _, _, how in rules.TABLE for w in re.findall(r"[a-z_]+", how)}
    assert set(rules.RULES) <= said, "a rule of the module that the table does not say"
    listed = (rules.ROOT / "docs/rulings-for-current-work.md").read_text().split("Stock and goods (", 1)[1].split("\n## ", 1)[0]
    ids = {i for _, rid, _ in rules.TABLE for i in rid.split(", ")}
    assert ids == set(re.findall(r"(?m)^- \*\*([^*]+)\*\*", listed))


def test_each_places_own_rows_break_nothing_it_does_not_owe():
    """Every committed source, over the rows alone that need no world: the reasons, the never list, the levelled lists."""
    for f in sorted((split.STOCK / "places").glob("*.json")):
        P = rules.Place(f.stem, bases={})
        got = [x for x in rules.judge(P, {"reason", "never", "held", "arms"})]
        bad, _, _ = rules.split_owed(got, rules.owed_rows(P.dir))
        assert not bad, [rules.say(b) for b in bad]


def test_a_thing_above_the_ceiling_and_a_t6_with_no_story_are_said(tmp_path):
    got = judge(tmp_path, "ceiling", [BONE, GRAND, BLACK])
    assert [(f[2], "T5" in f[3] or "T6" in f[3]) for f in got] == [(GRAND, True), (BLACK, True)]
    assert judge(tmp_path, "ceiling", [GRAND], W(ceiling="T5")) == []


def test_a_cook_sells_no_arms_and_food_is_the_lesser_half(tmp_path):
    assert [f[2] for f in judge(tmp_path, "arms", [STEW, BONE], kind="trader-innkeeper")] == [BONE]
    assert judge(tmp_path, "arms", [STEW, BONE]) == []
    assert "half the list" in judge(tmp_path, "food", [STEW, STEW, STEW, BONE, POTION])[0][3]
    assert judge(tmp_path, "food", [STEW, STEW, STEW, POTION, POTION], kind="trader-innkeeper") == []
    assert "a list has 2" in judge(tmp_path, "food", [STEW] * 7 + [POTION], kind="trader-innkeeper")[0][3]


def test_another_lands_make_is_the_lesser_half_of_a_list_and_a_quarter_of_a_market(tmp_path):
    assert ITEMS[LEGION]["material_id"] == "imperial"
    assert len(judge(tmp_path, "province", [LEGION, LEGION, BONE])) == 1 and judge(tmp_path, "province", [LEGION, BONE]) == []
    d, b = place(tmp_path)
    d["traders"] = [{"person": f"p.{n}", "items": [{"item": i} for i in (LEGION, BONE, BONE)]} for n in range(3)]
    P = rules.Place("p", tmp_path / "newworld/places", W(), d, b)
    assert [f[1] for f in rules.judge(P, {"province"})] == ["sellers"]


def test_a_ware_never_offered_is_named(tmp_path):
    assert [f[2] for f in judge(tmp_path, "offered", [STEW, POTION], kind="trader-innkeeper")] == [POTION]


def test_a_town_sells_both_kinds_of_armour(tmp_path):
    assert len(judge(tmp_path, "armour", [BONE], W("town"))) == 2 and judge(tmp_path, "armour", [BONE]) == []


def test_a_hostile_place_pays_at_its_reward_band_and_a_lock_says_what_it_protects(tmp_path):
    c = {"ref": "C", "space": "exterior", "security": "S0", "tier": "T2", "items": [{"item": POTION, "count": 1, "why": "w"}], "why": "w"}
    assert "holds T3" in judge(tmp_path, "reward", w=W(hostile=True), containers=[c])[0][3]
    assert judge(tmp_path, "reward", w=W(hostile=True), containers=[dict(c, tier="T3")]) == []
    assert judge(tmp_path, "locks", containers=[c, dict(c, security="S3", lock="Adept")]) == []
    assert len(judge(tmp_path, "locks", containers=[dict(c, lock="Novice"), dict(c, security="S3")])) == 2


def test_a_chest_with_no_row_and_a_row_with_no_chest_are_said(tmp_path):
    kit = "ArgoniaOwn.esp:0F0001"
    d, b = place(tmp_path, containers=[{"ref": "GONE", "space": "exterior", "security": "S0", "tier": "T1", "items": []}])
    (tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "NEW", "base": kit, "why": "salted fish"}) + "\n")
    P = rules.Place("p", tmp_path / "newworld/places", W(), d, {**b, kit: {"type": "CONT", "edid": "Barrel"}})
    assert [(f[0], f[1].split()[1]) for f in rules.judge(P, {"empty", "stands"})] == [("stands", "GONE"), ("empty", "NEW")]


def test_a_row_of_an_emptied_rooms_missing_chest_is_said(tmp_path):
    """2026-12-25: Gideon's EelSeller room, a copied cell emptied for the kit's walls, had two rows of chests laid again."""
    d, b = place(tmp_path, containers=[{"ref": "LAYGONE", "space": "Shop", "security": "S0", "tier": "T1", "items": []}])
    room = tmp_path / "newworld/places/p/spaces/Shop"
    room.mkdir(parents=True)
    (room / "refs.jsonl").write_text(json.dumps({"id": "OTHER", "base": "x"}) + "\n")
    for cut, n in (({"empty": True}, 1), ({}, 0)):      # a room carried whole has its source's own chests, not in our rows
        (room / "space.json").write_text(json.dumps({"copy_of": "Skyrim.esm/X", "cut": cut}))
        assert len(rules.stands(rules.Place("p", tmp_path / "newworld/places", W(), d, b))) == n


def test_an_owed_break_is_said_and_its_row_fails_once_cured(tmp_path, monkeypatch):
    f = ("arms", "trader p.a", BONE, "why")
    row = {"key": rules.owed_key(f), "rule": f[0], "holder": f[1], "item": f[2], "why": f[3]}
    assert rules.split_owed([f], [row]) == ([], [f], []) and rules.split_owed([], [row]) == ([], [], [row])
    d = tmp_path / "newworld/places/p"
    d.mkdir(parents=True)
    (d / rules.OWED).write_text(json.dumps(row) + "\n")
    monkeypatch.setattr(rules, "judge", lambda P, only=None: [])
    got = rules.faults("p", tmp_path / "newworld/places", W())
    assert len(got) == 1 and "owedlist drop p" in got[0]
    from tools.places import owedlist
    assert owedlist.drop(d, rules.OWED, rules.owed_key(row)) == 1


def test_every_traders_faction_buys_stolen_goods():
    """Stolen goods are sold to anyone (owner, 2026-12-15): the flag is set on every vendor, no condition round it."""
    src = (rules.ROOT / "tools/places/people.py").read_text()
    assert re.findall(r"\"stolen_only\": (\w+)", src) == ["True"] * len(re.findall(r"\"stolen_only\":", src))


def test_a_reward_is_an_ordinary_item():
    assert rules.quest_rewards() == []


def test_the_containers_that_stand_in_a_place_get_their_rows(tmp_path):
    root = tmp_path
    d = root / "newworld/places/p"
    (d / "spaces/exterior").mkdir(parents=True)
    (d / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (
        {"id": "F", "base": "b:1", "why": "salted fish", "pos": [100, 0, 0]}, {"id": "W", "base": "b:1", "why": "caravan water", "pos": [9000, 0, 0]},
        {"id": "E", "base": "b:2", "why": "the law's", "pos": [0, 0, 0]}, {"id": "H", "base": "b:1", "why": "a hand's", "pos": [0, 0, 0]})))
    folk = [{"id": "p.a", "household": {"id": "h"}, "work": {"space": "exterior", "pos": [0, 0, 0]}}]
    db = root / "newworld/story/data/db"
    db.mkdir(parents=True)
    (db / "place_danger.jsonl").write_text(json.dumps({"place_id": "p", "disposition_id": "friendly"}) + "\n")
    (db / "place_wealth.jsonl").write_text(json.dumps({"place_id": "p", "open_tier_id": "T2"}) + "\n")
    facts = {"b:1": {"type": "CONT", "edid": "OakBarrelStore"}, "b:2": {"type": "CONT", "edid": "EvidenceChestStolenGoods"}}
    table = json.loads((rules.ROOT / "tools/places/stock/fill.json").read_text())
    doc = {"containers": [{"space": "exterior", "ref": "H"}]}
    got = fill.placed("p", doc, folk, table, lambda keys: facts, root)
    assert {k: v["who"] for k, v in got[0]["containers"].items()} == {"F": {"person": "p.a", "owner_household": "h"}, "W": {"owner_faction": "p.town"}}
    (db / "place_danger.jsonl").write_text(json.dumps({"place_id": "p", "disposition_id": "hostile"}) + "\n")
    got = fill.placed("p", doc, folk, table, lambda keys: facts, root)
    assert got[0]["containers"]["F"]["who"] == {} and got[0]["containers"]["F"]["open"] == 2


def test_a_kits_room_is_no_copy_whose_things_are_elsewhere(tmp_path):
    d, b = place(tmp_path)
    for room, cut in (("Kit", {"empty": True}), ("Carried", {})):
        f = tmp_path / "newworld/places/p/spaces" / room
        f.mkdir(parents=True)
        (f / "space.json").write_text(json.dumps({"copy_of": "s/c", "cut": cut}))
        (f / "refs.jsonl").write_text(json.dumps({"id": "A", "base": "k:chest"}) + "\n")
    d["containers"] = [{"space": "Kit", "ref": "GONE"}, {"space": "Carried", "ref": "GONE"}]
    P = rules.Place("p", tmp_path / "newworld/places", W(), d, b)
    assert [h for h, _, w in rules.stands(P) if "no such thing" in w] == ["container GONE in Kit"]


def test_a_containers_row_is_of_what_opens_and_of_an_owner_somebody_is(tmp_path):
    d, b = place(tmp_path)
    refs = [{"id": "T", "base": "k:table", "why": "for the cup"}, {"id": "C", "base": "k:chest"}, {"id": "E", "base": "k:chest"}]
    (tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    d["containers"] = [{"space": "exterior", "ref": "T"}, {"space": "exterior", "ref": "C"}, {"space": "exterior", "ref": "E", "owner_faction": "p.crime"}]
    P = rules.Place("p", tmp_path / "newworld/places", W(), d, {**b, "k:table": {"type": "STAT", "edid": "Table"}, "k:chest": {"type": "CONT", "edid": "Chest"}})
    assert [(h.split()[1], "opens for nobody" in w) for h, _, w in rules.stands(P)] == [("E", False), ("T", True)]


@pytest.mark.parametrize("words,none", [("brandy, the duty unpaid", False), ("its fellow", True), ("oak bark in water", True)])
def test_a_street_barrels_words(words, none):
    table = json.loads((rules.ROOT / "tools/places/stock/fill.json").read_text())
    assert fill.things(words, "food", table)[1] is none


def test_a_thing_of_ours_worth_taking_with_no_row_is_said(tmp_path, monkeypatch):
    """The build takes a loose thing with no row out of the game: a quest's spear and 175 pieces of Tsonac's stood in the studio alone."""
    from tools.places.placing import loose
    monkeypatch.setattr(loose, "judge", lambda bases: lambda b: b == BONE)
    d, b = place(tmp_path, loose=[{"id": "ROW", "space": "exterior", "item": BONE, "why": "w"}])
    lie = [{"id": "ROW", "base": BONE}, {"id": "NEW", "base": BONE}, {"id": "STEW", "base": STEW}, {"id": "SRC", "base": BONE, "src": "A.esp:1"}]
    (tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl").write_text("".join(json.dumps(dict(r, layer="place", kind="clutter")) + "\n" for r in lie))
    P = rules.Place("p", tmp_path / "newworld/places", W(), d, b)
    assert [f[1] for f in rules.judge(P, {"laid"})] == ["laid NEW in exterior"]


def test_a_landing_is_stopped_by_what_the_build_stops_on_and_never_by_mains(tmp_path, monkeypatch):
    from tools.places import lanecheck
    was, now = ("stands", "container A in Hut", "", "gone"), ("owned", "loose B in Hut", "", "no such household")
    monkeypatch.setattr(rules, "judge", lambda P, only: [was, now] if P.dir.parent == rules.PLACES else [was])
    monkeypatch.setattr(lanecheck, "merge_base", lambda base: "m")
    monkeypatch.setattr(lanecheck, "export_base", lambda pid, mb, tmp: tmp / "newworld/places")
    assert rules.stops("p", "origin/main", W()) == [rules.say(now)] and rules.STOPS <= set(rules.RULES)


@pytest.fixture
def machine(tmp_path, monkeypatch):
    """A machine's two files of what the bases are: `catalogue(rows)` and `table(rows)` write each; at first it has neither."""
    from tools.places.draft import io
    from tools.places.stock import useful
    monkeypatch.setattr(io, "_SAID", set())
    monkeypatch.setattr(io, "CATALOGUE", tmp_path / "bases.jsonl")
    monkeypatch.setattr(useful, "KEPT", tmp_path / "goods.jsonl")

    def writes(f):
        return lambda bases: f.write_text("".join(json.dumps({"key": k, **b}) + "\n" for k, b in bases.items()))
    return NS(catalogue=writes(io.CATALOGUE), table=writes(useful.KEPT), kept=useful.KEPT)


def read_here(tmp_path, items, kind="trader-general"):
    """The place as this machine reads it: its bases asked for, none handed in."""
    doc, bases = place(tmp_path, items, kind)
    return rules.Place("p", tmp_path / "newworld/places", W(), doc), bases


def test_the_catalogue_is_read_and_the_kept_table_never_opened_where_both_are(tmp_path, machine, capsys):
    P, bases = read_here(tmp_path, [BONE, POTION, STEW])
    machine.catalogue({k: b for k, b in bases.items() if k != STEW})
    machine.kept.write_text("not a table\n")
    assert rules.judge(P, {"useful"}) and P.unjudged == [], "a base the catalogue lacks is of no use there, as it always was"
    assert P.bases.keys() == {BONE, POTION} and capsys.readouterr().err == ""


def test_the_kept_table_alone_gives_the_catalogues_findings_and_is_said_once(tmp_path, machine, capsys):
    P, bases = read_here(tmp_path, [STEW] * 7 + [POTION], "trader-innkeeper")
    machine.table(bases)
    got = rules.judge(P, rules.BY_BASE)
    assert got == rules.judge(rules.Place("p", P.dir.parent, W(), P.doc, bases), rules.BY_BASE) and {"food", "offered"} <= {f[0] for f in got}
    rules.judge(rules.Place("p", P.dir.parent, W(), P.doc), rules.BY_BASE)
    assert P.unjudged == [] and capsys.readouterr().err.count(str(machine.kept)) == 1


def test_a_base_in_neither_is_not_judged_and_never_of_no_use(tmp_path, machine, monkeypatch):
    P, bases = read_here(tmp_path, [BONE, POTION, STEW, LEGION])
    machine.table({k: bases[k] for k in (BONE, POTION)})
    assert rules.judge(P, {"useful", "food", "offered"}) == []
    assert [(h, b) for h, b, _ in P.unjudged] == [("trader p.a", STEW), ("trader p.a", LEGION)]
    assert all("not in the kept table: judged on the build machine" in why for _, _, why in P.unjudged)
    (P.dir / rules.OWED).write_text(json.dumps({"rule": "useful", "holder": "trader p.a", "item": "", "why": "w"}) + "\n")
    monkeypatch.setattr(rules, "judge", lambda P, only=None: [])
    _, _, gone, waits = rules.settled(P)
    assert gone == [] and len(waits) == 1, "an owed row is not cured by a base nobody could read"


def test_a_list_short_even_with_every_unread_ware_of_use_is_still_said(tmp_path, machine):
    P, _ = read_here(tmp_path, [BONE, GRAND, LEGION, STEW])
    machine.table({k: {"type": "MISC"} for k in (BONE, GRAND, LEGION)})
    assert "0 of 4 rows of use" in rules.judge(P, {"useful"})[0][3]


def test_with_neither_file_the_rules_stop_and_say_which(tmp_path, machine):
    P, _ = read_here(tmp_path, [BONE])
    with pytest.raises(SystemExit, match="goods.jsonl"):
        rules.judge(P, {"useful"})


def test_a_reader_that_does_not_ask_for_the_table_is_never_answered_from_it(tmp_path, machine):
    from tools.places.draft import io
    machine.table({BONE: {"type": "WEAP"}})
    assert io.catalogue_bases({BONE}) == {} and io.catalogue_bases({BONE}, kept=machine.kept)[BONE]["type"] == "WEAP"


def test_the_command_says_what_it_could_not_judge_and_does_not_fail_on_it(tmp_path, machine, monkeypatch, capsys):
    P, bases = read_here(tmp_path, [BONE, POTION, STEW])
    machine.table({k: bases[k] for k in (BONE, POTION)})
    monkeypatch.setattr(rules, "Place", lambda *a: P)
    monkeypatch.setattr(rules, "judge", lambda P, only=None: [])
    monkeypatch.setattr(rules, "_world", lambda: P.w)
    assert not rules.main(["p"])
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("NOT JUDGED p: trader p.a: ") and out[-1] == "p: 0 break(s), 1 not judged here"


def test_a_rule_this_machine_cannot_judge_is_said_and_never_passed(tmp_path, machine, monkeypatch):
    """The table has no models and a clone has no plugins: a display model on a stand, a book's script, a thing worth taking."""
    from tools.places.placing import loose
    from tools.places.stock.records import Records

    def absent(*a):
        raise FileNotFoundError("Skyrim.esm")
    monkeypatch.setattr(loose, "judge", absent)
    monkeypatch.setattr(Records, "load", absent)
    book = next(i["id"] for i in ITEMS.values() if i.get("item_kind_id") == "book")
    P, bases = read_here(tmp_path, [BONE, book])
    P.folk["p.a"]["work"] = {"space": "exterior", "pos": [0, 0, 0]}
    (P.dir / "place.json").write_text("{}")
    (P.dir / "spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "NEW", "base": BONE, "layer": "place", "kind": "clutter"}) + "\n")
    machine.table({**bases, book: {"type": "BOOK"}})
    only = {"show", "laid", "script"}
    assert rules.judge(P, only) == [] and set(P.unread) == only and len(P.not_judged) == 3
    monkeypatch.setattr(rules, "judge", lambda P, only=None: [])
    (P.dir / rules.OWED).write_text(json.dumps({"rule": "script", "holder": "trader p.a", "item": book, "why": "w"}) + "\n")
    assert [len(x) for x in rules.settled(P)] == [0, 0, 0, 1]
    machine.catalogue(bases)
    Q = rules.Place("p", P.dir.parent, W(), P.doc)
    Q.folk["p.a"]["work"] = {"space": "exterior", "pos": [0, 0, 0]}
    rules.show(Q)
    assert "show" not in Q.unread
