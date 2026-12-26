"""Every container a furnishing run places gets its contents from its builder's own words (tools/places/stock/fill.py)."""
import json
from pathlib import Path

from tools.places.stock import fill

ROOT = Path(__file__).resolve().parents[2]
SCALE = json.loads((ROOT / "newworld/sources/stock/scale.json").read_text())
ITEMS = {i["id"]: i for i in json.loads((ROOT / "newworld/sources/stock/items.json").read_text())["items"]}
TABLE = json.loads((Path(fill.__file__).parent / "fill.json").read_text())
BAND = {b["id"]: b for b in SCALE["person_wealth_bands"]}
WHO = {"person": "gideon.X", "owner_household": "gideon.household.X"}


def row(why, lock=0, contents="household", band="W3", **more):
    c = {"ref": "LAY1PLACE", "piece": "small chest", "contents": contents, "lock": lock, "why": why, **more}
    return fill.row("Room", "chest", c, WHO, BAND[band], "argonian", 5, SCALE, ITEMS, TABLE)


def test_every_thing_the_table_can_give_is_a_held_item():
    said = [i for _, of in TABLE["words"] for e in of if isinstance(e, list) for i in e[0]]
    said += [i for of in TABLE["contents"].values() for e in of if isinstance(e, list) for i in e[0]]
    said += [i for of in TABLE["clothes"].values() for i in of] + [e[0] for of in TABLE["treasure"].values() for e in of]
    assert not sorted(set(said) - set(ITEMS))
    for t, of in TABLE["treasure"].items():
        assert all(ITEMS[i]["stock_tier_id"] <= t for i, _, _ in of), t


def test_the_words_the_lock_and_the_purse_set_the_contents():
    assert row("water, carried in each morning", contents="food")["items"] == []
    pay = row("his pay; the key is round his neck", 2)
    assert pay["gold"] >= 40 and pay["lock"] == "Apprentice" and pay["key"]["person"] == "gideon.X"
    assert row("clothes, all of them pale")["items"][0]["item"] in TABLE["clothes"]["argonian"]
    assert row("the thing behind the wall", 1, give=True)["items"]            # what a player is meant to open is worth it
    assert row("the city's bank; she has the key", 5, band="W4")["tier"] == "T5"
    assert row("evidence; the captain has the key", 5, "evidence", "W5")["tier"] == "T3"


def test_a_container_is_never_over_its_owners_budget_or_tier():
    for band in BAND:
        for lock in range(6):
            r = row("a ring, and the takings", lock, "valuables", band)
            worth = sum(ITEMS[i["item"]]["value"] * i["count"] for i in r["items"])
            tier = next(t for t in SCALE["tiers"] if t["id"] == r["tier"])
            assert worth <= tier["value_max"] * SCALE["budget"]["owner_share"][band]
            assert all(ITEMS[i["item"]]["stock_tier_id"] <= r["tier"] for i in r["items"])


def test_a_hands_row_stands_and_a_gone_containers_row_goes(tmp_path):
    for p in ("newworld/sources/stock/scale.json", "newworld/sources/stock/items.json"):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text((ROOT / p).read_text())
    src, db = tmp_path / "newworld/sources/stock/places/p.json", tmp_path / "newworld/story/data/db"
    for f, t in {src: json.dumps({"containers": [{"space": "R", "ref": "A", "why": "a hand's"}, {"space": "R", "ref": "GONE", "cites": [fill.MARK]},
                                                {"space": "R", "ref": "OLD", "cites": [fill.MARK]},
                                                {"space": "Other", "ref": "B", "cites": [fill.MARK]}]}),
                 db / "person.jsonl": "", db / "place_wealth.jsonl": json.dumps({"place_id": "p", "ceiling_tier_id": "T3"}),
                 tmp_path / "newworld/places/p/people.jsonl": "",
                 tmp_path / "newworld/places/p/spaces/R/refs.jsonl": '{"id": "A"}\n{"id": "N"}\n{"id": "OLD"}\n', tmp_path / "newworld/places/p/spaces/Other/refs.jsonl": '{"id": "B"}\n',
                 tmp_path / "run/Unwritten/taken.json": json.dumps({"room": "Unwritten", "containers": {"u": {"ref": "U", "piece": "chest"}}}),
                 tmp_path / "run/R/taken.json": json.dumps({"room": "R", "containers": {"left-out": {"why": "a chest no spot was found for"}, 
                     "a": {"ref": "A", "piece": "chest"}, "n": {"ref": "N", "piece": "store barrel", "contents": "food", "why": "rice"}}})}.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t)
    n = fill.level("p", tmp_path / "run", root=tmp_path)
    assert n["written"] == 1 and [c["ref"] for c in json.loads(src.read_text())["containers"]] == ["A", "OLD", "B", "N"]      # OLD stands though this run placed another


def test_a_space_outdoors_fills_its_containers_in_the_exterior(tmp_path):
    for p in ("newworld/sources/stock/scale.json", "newworld/sources/stock/items.json"):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text((ROOT / p).read_text())
    src, db = tmp_path / "newworld/sources/stock/places/p.json", tmp_path / "newworld/story/data/db"
    c = {"ref": "N", "piece": "small chest", "contents": "household", "why": "what they have"}
    for f, t in {src: json.dumps({"containers": []}), db / "person.jsonl": "",
                 db / "place_wealth.jsonl": json.dumps({"place_id": "p", "ceiling_tier_id": "T2"}), tmp_path / "newworld/places/p/people.jsonl": "",
                 tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl": '{"id": "N"}\n',
                 tmp_path / "run/Egg/taken.json": json.dumps({"space": "Egg", "containers": {"n": c}}),
                 tmp_path / "run/Lip/taken.json": json.dumps({"space": "Lip", "containers": {}})}.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t)
    fill.level("p", tmp_path / "run", root=tmp_path)
    assert [(c["space"], c["ref"]) for c in json.loads(src.read_text())["containers"]] == [("exterior", "N")]


def test_a_place_with_no_run_at_hand_reads_the_containers_that_stand_in_it(monkeypatch):
    seen = []
    monkeypatch.setattr(fill, "placed", lambda *a: seen.append(a[0]) or [])
    fill.fill("gideon", None, bases=lambda keys: {})
    assert seen == ["gideon"]


def test_a_tents_chest_is_a_row_of_the_exterior_and_belongs_to_who_sleeps_there(tmp_path):
    for p in ("newworld/sources/stock/scale.json", "newworld/sources/stock/items.json"):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text((ROOT / p).read_text())
    src, db = tmp_path / "newworld/sources/stock/places/p.json", tmp_path / "newworld/story/data/db"
    folk = {"id": "p.1", "name": "Haxu", "home": "exterior", "bed": {"ref": "BED"}, "household": {"id": "p.h"}}
    refs = [{"id": "BED", "layout": "Tent"}, {"id": "N", "layout": "Tent"}, {"id": "OTHER", "layout": "Shed"}]
    for f, t in {src: json.dumps({"containers": [{"space": "exterior", "ref": "OTHER", "cites": [fill.MARK]},
                                                {"space": "exterior", "ref": "GONE", "cites": [fill.MARK]}]}),
                 db / "person.jsonl": "", db / "place_wealth.jsonl": json.dumps({"place_id": "p", "ceiling_tier_id": "T3"}),
                 tmp_path / "newworld/places/p/people.jsonl": json.dumps(folk),
                 tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl": "\n".join(map(json.dumps, refs)),
                 tmp_path / "run/Tent/taken.json": json.dumps({"space": "Tent", "containers": {
                     "n": {"ref": "N", "piece": "household chest", "contents": "clothes", "why": "her clothes", "lock": 1}}})}.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t)
    fill.level("p", tmp_path / "run", root=tmp_path)
    got = json.loads(src.read_text())["containers"]
    assert [c["ref"] for c in got] == ["OTHER", "N"]
    assert got[1]["space"] == "exterior" and got[1]["owner_household"] == "p.h" and got[1]["key"]["person"] == "p.1"


def test_a_table_the_builder_keeps_things_in_gets_no_row():
    ran = [{"room": "R", "containers": {"t": {"ref": "T"}, "c": {"ref": "C"}, "out": {"why": "left out"}}}]
    fill.only_what_opens("p", ran, lambda keys: {"k:table": {"type": "STAT"}, "k:chest": {"type": "CONT"}}, {("R", "T"): "k:table", ("R", "C"): "k:chest"})
    assert set(ran[0]["containers"]) == {"c"}


def test_a_rooms_promised_lock_and_book_go_into_its_own_chest():
    book = next(k for k, i in ITEMS.items() if i.get("item_kind_id") == "skill-book" and i["value"] < 60)
    chest = row("spare bedding", band="W1") | {"space": "Room"}
    hand = {"space": "Hand", "ref": "H", "kind": "chest", "gold": 0, "items": [], "cites": ["person:x"]}
    def again(r, words, lock):
        return row(words, lock, band="W1", give=True) | {"space": r["space"]}
    def budget(r):
        return next(t["value_max"] for t in SCALE["tiers"] if t["id"] == r["tier"]) * SCALE["budget"]["owner_share"]["W1"]
    gives = [{"kind": "skill-book", "item": book, "what": "a book under the bed"}, {"kind": "treasure", "what": "her purse, a Novice lock"}]
    doc = {"containers": [dict(chest), dict(hand)]}
    fill.promised(doc, [{"room": "Room", "gives": gives}, {"room": "Hand", "gives": gives}, {"room": "Bare", "gives": gives}], again, budget, ITEMS)
    got = doc["containers"][0]
    assert got["lock"] and doc["containers"][1] == hand
    held = [i["item"] for i in got["items"]]
    if book in held:
        assert sum(ITEMS[i["item"]]["value"] * i["count"] for i in got["items"]) <= budget(got)
    assert fill.lock_said("the grain money, an Adept lock") == 3 and fill.lock_said("her letters, in a locked chest") == 2
    assert fill.lock_said("spare bedding") == 0


def test_ash_yams_are_yams_and_ash_is_not():
    assert row("ash yams from the garden, in his people's urn", contents="food")["items"][0]["item"] == "Dragonborn.esm:0206E7"
    assert row("the ash from the forge")["items"][0]["item"] == "Skyrim.esm:06F993"


def test_a_chest_changed_for_an_open_crate_takes_its_row_with_it(tmp_path):
    """Forty-three rows of Thorn's stood on open crates once their coffers were changed: nobody opens a STAT."""
    for p in ("newworld/sources/stock/scale.json", "newworld/sources/stock/items.json"):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text((ROOT / p).read_text())
    src, db = tmp_path / "newworld/sources/stock/places/p.json", tmp_path / "newworld/story/data/db"
    for f, t in {src: json.dumps({"containers": [{"space": "Egg", "ref": i, "cites": [fill.MARK]} for i in ("CHEST", "CRATE")]
                                     + [{"space": "Egg", "ref": "JAR", "items": [], "cites": ["a hand's: an empty jar"]}, {"space": "Egg", "ref": "FULL", "items": [{"item": "ale"}], "cites": []}]}),
                 db / "person.jsonl": "", db / "place_wealth.jsonl": json.dumps({"place_id": "p", "ceiling_tier_id": "T2"}),
                 tmp_path / "newworld/places/p/people.jsonl": "",
                 tmp_path / "newworld/places/p/spaces/Egg/refs.jsonl": '{"id": "CHEST", "base": "c"}\n{"id": "CRATE", "base": "s"}\n{"id": "JAR", "base": "s"}\n{"id": "FULL", "base": "s"}\n',
                 tmp_path / "run/Lip/taken.json": json.dumps({"space": "Lip", "containers": {}})}.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t)
    doc, _ = fill.fill("p", tmp_path / "run", root=tmp_path, bases=lambda keys: {"c": {"type": "CONT"}, "s": {"type": "STAT"}})
    assert [c["ref"] for c in doc["containers"]] == ["CHEST", "FULL"]       # goods somebody wrote by hand are never dropped: the stock rules tell of them


def test_what_was_written_for_a_chest_a_later_run_took_away_goes_to_one_that_stands_in_its_room():
    """CouncilSeat placed again left three rows of stock with no chest, and each was mended by hand."""
    hand, ours = dict(space="Hall", kind="chest", cites=["quest:x"], items=["the letter"]), dict(space="Hall", cites=[fill.MARK], items=["linen"])
    rows = [dict(hand, ref="LAY1PLACE"), dict(ours, ref="LAY2PLACE", kind="barrel"), dict(ours, ref="LAY3PLACE", kind="chest"), dict(hand, ref="LAY9PLACE", space="Attic")]
    got = fill.moved_on(rows, {("Hall", "LAY2PLACE"), ("Hall", "LAY3PLACE")})
    assert [(r["space"], r["ref"], r["items"]) for r in got] == [("Hall", "LAY3PLACE", ["the letter"]), ("Hall", "LAY2PLACE", ["linen"]), ("Attic", "LAY9PLACE", ["the letter"])]
