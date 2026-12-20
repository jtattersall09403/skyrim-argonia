"""The piece facts: rules on made-up rows, judged rows parsed to the fixed vocabularies, and the baker's room of
Gideon (an Imperial town house, a poor Lukiul baker) answered from the real catalogue when it is on this machine."""
import pytest

from tools.places import pieces as P


def base(edid, plugin="Skyrim.esm", type_="STAT", model="clutter/x.nif", bounds=((0, 0, 0), (30, 30, 30)), **kw):
    return {"key": f"{plugin}:{edid}", "edid": edid, "plugin": plugin, "type": type_, "model": model, "name": None,
            "bounds": bounds, "has_model": True, "kind": "static", "nordic": False, **kw}


def test_rules_settle_what_words_say():
    r = P.rule_facts(base("HangingPheasant01"))
    assert (r["use"], r["where"], r["culture"]) == ("hang-food", "wall-hung", "common")
    r = P.rule_facts(base("CIPHTBMImperialBanner1", plugin="Here There Be Monsters - Curse of Cipactli.esp"))
    assert (r["use"], r["where"], r["culture"], r["sure"]) == ("wall-art", "wall-hung", "imperial", True)
    assert P.rule_facts(base("YsgramorsBladePiece01Mounted"))["culture"] == "nord"


def test_a_name_that_does_not_tell_is_judged_never_guessed():
    r = P.rule_facts(base("WTPaintinglc0101", plugin="Wyrmstooth.esp"))
    assert r["culture"] is None and not r["sure"]
    r = P.rule_facts(base("Tapestry01", plugin="Journey to Baan Malur.esp", model="morrowind/rug01.nif"))
    assert not r["sure"]   # wall art of a mixed maker is told by its look


def test_cold_herbs_are_not_nordic_ware():
    assert P.rule_facts(base("HangingFrostMirriam", nordic=True))["culture"] == "common"


def test_architecture_and_gear_are_not_candidates():
    assert not P.is_candidate(base("1stPersonIronSword"))
    assert not P.is_candidate(base("ImpExtWall01", model="dungeons/imp/wall.nif"))
    assert P.is_candidate(base("BasketFlour01"))


def test_judged_rows_keep_to_the_vocabularies():
    text = ("key\tnoun\tuse\twhere\tculture\twhy\twealth\tset\n"
            "A:1\tflour basket\tbake\tfloor\tcommon\tplain wicker\tpoor,modest\tyes\n"
            "A:2\tthing\tbake\tsomewhere\tcommon\tx\tpoor\tno\n")
    rows = P.parse_judged(text)
    assert [r["key"] for r in rows] == ["A:1"] and rows[0]["set"] is True and rows[0]["wealth"] == ["poor", "modest"]


def test_an_imperial_room_turns_away_nord_and_marsh_ware_with_why():
    rows = [P.rule_facts(base(e)) for e in ("HangingRabbit01", "NordShield")]
    rows.append({**rows[0], "edid": "MarshBasket", "culture": "argonian", "why": "path argonia/"})
    keep, away = P.select(rows, culture=["imperial"], wealth=["poor"])
    assert [r["edid"] for r in keep] == ["HangingRabbit01"]
    assert {r["edid"]: w.split()[1] for r, w in away} == {"NordShield": "nord", "MarshBasket": "argonian"}


# The baker's room: suitable pieces the hand search of 2026-12-20 found and the word search missed. The trimmed
# catalogue the readers are given must hold every one of them, and the tribal and Nordic ones beside them must be
# there for the reader to turn away (trimming takes only what cannot stand in a room).
BAKER_WANTED = ["CIPHTBMImperialBanner1", "CIPHTBMImperialBanner2", "CIPHTBMImperialBanner3", "CIPHTBMImperialBanner4",
                "HangingPheasant01", "HangingPheasant02", "HangingRabbit01", "HangingRabbit02", "HangingElvesEar01",
                "HangingFrostMirriam", "HangingAnimalsRing01", "HangingAnimalsRing02",
                "BYOHHouseInteriorPart093HangingRack01", "BYOHHouseInteriorPart069MountedSlaughterfish01",
                "bp2dough", "bp2breadround1", "bp2hook", "BarrelFlour", "BasketFlour01", "WTPaintinglc0101"]


def test_read_briefs_carry_the_room_and_every_chunk(tmp_path, monkeypatch):
    chunks = [tmp_path / "chunk00.tsv", tmp_path / "chunk01.tsv"]
    monkeypatch.setattr(P, "read_prep", lambda *a, **k: chunks)
    monkeypatch.setattr(P, "read_dir", lambda: tmp_path / "read")
    d, paths = P.read_briefs("imperial-town-house", "argonian", "poor", "A poor Imperial town bakery.")
    briefs = [x.read_text() for x in paths]
    assert len(briefs) == 2 and all("A poor Imperial town bakery." in b for b in briefs)
    assert str(chunks[1]) in briefs[1] and str(d / "keys01.txt") in briefs[1]


@pytest.mark.skipif(not P.CATALOGUE.exists(), reason="the catalogue is derived; not on this machine")
def test_the_bakers_pieces_reach_the_readers():
    edids = {line.split("\t")[1] for c in P.read_prep() for line in c.read_text().splitlines()[1:]}
    assert not [e for e in BAKER_WANTED if e not in edids]


def test_gather_takes_a_where_family_and_turns_away_cultures(tmp_path, monkeypatch):
    rows = [{"key": "a", "edid": "Shelf", "use": "cupboard", "where": "wall-standing", "culture": "common", "model": "m1"},
            {"key": "b", "edid": "Chest", "use": "store", "where": "floor", "culture": "nord", "model": "m2"}]
    monkeypatch.setattr(P, "facts", lambda: rows)
    monkeypatch.setattr(P, "read_picks", lambda d, s="rooms": {"a": ("keep", ""), "b": ("keep", "")})
    assert [r["key"] for r in P.read_gather(tmp_path, where=["wall"])] == ["a"]
    assert [r["key"] for r in P.read_gather(tmp_path, not_culture=["nord"])] == ["a"]
    with pytest.raises(SystemExit):
        P.read_gather(tmp_path, use=["eat"])
