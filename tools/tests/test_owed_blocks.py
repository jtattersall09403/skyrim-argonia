"""The blocks built from the owed list (blocks.md, "How each approved block is built"): each station's form is played
through the paper game to its completed ending, and each record term compiles to its block."""
import json
from pathlib import Path

import pytest

from tools.playtest import game as G
from tools.questform import compile as qc
from tools.questform import rules

REPO = Path(__file__).resolve().parents[2]
FORMS = REPO / "tools/questform/provingground/forms"


def station(sid):
    return json.loads((FORMS / f"{sid}.json").read_text())


def play(forms, at):
    names = {}
    for f in forms:
        names.update(f.get("names") or {})
        for r in f["refs"]:
            names.setdefault(r["id"], r.get("name") or r["id"].rsplit(".", 1)[-1].title())
    g = G.Game(forms, {"names": names, "places": {}, "talkers": [], "doors": {}})
    g.begin(at=at)
    return g


def say(g, who, prompt):
    g.do(f"talk #{who}")
    return g.do(f"say {prompt}")


def done(g, f):
    return g.s["quests"][f["quest"]["id"]]["done"]


@pytest.mark.parametrize("sid", ["pg15", "pg16", "pg17", "pg18", "pg19", "pg20", "pg21", "pg22", "pg23", "pg24a",
                                 "pg24b"])
def test_each_new_station_passes_its_rules(sid):
    assert [f for f in rules.check(station(sid)) if f[0] != "not-placed"] == []   # a spot is the place agent's


def test_a_choice_shows_only_the_buttons_whose_conditions_hold_and_sets_the_pressed_ones_stage():
    f = station("pg15")
    g = play([f], f["refs"][0]["id"])
    say(g, f["refs"][0]["id"], "1")
    out = g.do("take #" + f["refs"][1]["id"])
    assert "Never shown" not in out and "Walk away" in out
    assert g.do("journal").startswith("A message box is open")
    out = g.do("choose Ask for a hearing")
    assert "fades to black" in out and "fades back in" in out
    assert 30 in done(g, f) and 31 not in done(g, f)


def test_a_kill_moves_the_quest_by_the_persons_death():
    f = station("pg17")
    k = f["refs"][0]["id"]
    g = play([f], k)
    say(g, k, "1")
    say(g, k, "1")
    assert {20, 30} <= set(done(g, f))


def test_a_brawl_ends_in_a_yield_not_a_death():
    f = station("pg21")
    k = f["refs"][0]["id"]
    g = play([f], k)
    say(g, k, "1")
    say(g, k, "1")
    out = g.do(f"fight #{k} win")
    assert "yields" in out and k not in g.s["dead"] and 30 in done(g, f)


def test_a_cast_of_the_school_opens_the_line_and_a_named_cast_sets_the_stage():
    f = station("pg22")
    k, o = f["refs"][0]["id"], f["refs"][1]["id"]
    g = play([f], k)
    say(g, k, "1")
    g.do(f"cast Illusion at #{k}")
    say(g, k, "1")
    assert 20 in done(g, f)
    g.do(f"cast Destruction at #{o}")
    assert 30 in done(g, f)


def test_an_arrival_moves_the_quest_when_the_player_reaches_the_box():
    f = station("pg20")
    k, z = f["refs"][0]["id"], f["refs"][1]["id"]
    g = play([f], k)
    say(g, k, "1")
    g.s["pos"] = dict(g._pos(z))
    assert g._arrive() and 20 in done(g, f)


def _compiler(rec):
    c = qc.Compiler.__new__(qc.Compiler)
    c.qid, c.rec, c.refused, c.used_refs = rec["id"], rec, [], set()
    c.casts, c.zones, c.rows = {}, {}, {}
    c.sequences, c.use = {}, lambda ref, where: ref
    return c


def test_record_terms_compile_to_their_blocks():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    out = c.results([{"fadeToBlack": True}, {"disableRef": "npc.a"}, {"killNpc": "npc.b"}, {"setPlayerName": True}],
                    "stage 10")
    assert [r["do"] for r in out] == ["fade", "switch_off", "kill", "character_menu", "fade"]
    out = c.results([{"endingScene": "use", "before": [{"enableRef": "npc.c"}], "messages": ["One.", "Two."]}], "s")
    assert [r["do"] for r in out] == ["fade", "switch_on", "show_message", "show_message", "fade"]
    gate = c.gate({"spellCastNear": ["Illusion", "npc.d"]}, "topic t")
    assert gate == [{"is": "number_compare", "number": "cast.mnxx.d.illusion", "op": "=", "value": 1}]
    assert list(c.casts.values())[0]["school"] == "Illusion"


def test_a_summoning_is_heard_beside_the_person():
    """A summoned creature lands on nobody: `spellCastBeside` is a cast heard on the player's own alias, its number its own."""
    c = _compiler({"id": "quest.faction.hcxx", "stages": []})
    near, by = c.gate({"spellCastNear": ["Conjuration", "npc.d"]}, "t"), c.gate({"spellCastBeside": ["Conjuration", "npc.d"]}, "t")
    assert by == [{"is": "number_compare", "number": "cast.hcxx.d.conjuration.beside", "op": "=", "value": 1}] != near
    assert [t.get("beside") for t in c.casts.values()] == [None, True]


def test_a_fight_to_a_yield_compiles_to_its_start_and_its_trigger():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    assert c.results([{"fightToYield": "npc.a"}], "stage 15") == [{"do": "fight_to_yield", "ref": "npc.a"}]
    made = []
    c._trigger = lambda *a: made.append(a)
    c.mover({"yielded": "npc.a"}, 15, 20, "stage 15")
    assert made == [("yield", "npc.a", 15, 20, None)]


def test_a_taking_in_sight_rides_on_the_plain_take_of_the_same_thing():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    c.item, c.in_sight, c.triggers = (lambda *a: None), {}, []
    for frm in (10, 15):
        c.mover({"takenInSight": ["thing.moss", "npc.b"]}, frm, 17, "s", until=16)
        c.mover({"hasItem": ["thing.moss", 1]}, frm, 20, "s", until=17)
    c._in_sight()
    assert not c.refused
    assert [t["seen"] for t in c.triggers] == [{"by": "npc.b", "sets": 17, "until": 16}] * 2
    alone = _compiler({"id": "quest.main.mnxx", "stages": []})
    alone.in_sight, alone.triggers = {}, []
    alone.mover({"takenInSight": ["thing.moss", "npc.b"]}, 10, 17, "s", until=16)
    alone._in_sight()
    assert alone.refused


def test_a_choice_buttons_any_is_one_button_per_case_never_two_at_once():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    ch = c.choice({"text": "Pick.", "buttons": [{"label": "Use", "sets": 31, "when": {"any": [
        {"flag": ["flag.a", False]}, {"not": {"npcAlive": "npc.b"}}]}}, {"label": "Take", "sets": 40}]}, "s")
    assert [b["label"] for b in ch["buttons"]] == ["Use", "Use", "Take"]
    assert ch["buttons"][1]["conditions"] == [{"is": "number_compare", "number": "flag.a", "op": "!=", "value": 0},
                                              {"is": "dead", "ref": "npc.b"}]


def test_stations_write_leaves_every_existing_spot_row_byte_for_byte(tmp_path, monkeypatch):
    from tools.questform.provingground import stations as S
    from tools.questform.provingground import tally as tl
    place = tmp_path / "newworld/places" / S.PLACE
    place.mkdir(parents=True)
    src = REPO / "newworld/places" / S.PLACE
    for name in ("quests.jsonl", "posts.json", "formids.json"):
        (place / name).write_bytes((src / name).read_bytes())
    before = (place / "quests.jsonl").read_bytes()
    monkeypatch.setattr(tl, "REPO", tmp_path)
    S._draft_spots()
    after = (place / "quests.jsonl").read_bytes()
    assert after.startswith(before)
    S._draft_spots()
    assert (place / "quests.jsonl").read_bytes() == after


def test_a_place_s_watch_is_turned_by_the_place_s_name():
    from tools.questform import compile as qc
    assert qc.place_group("guard:gideon").endswith(":ArgoniaNWPlaces.esp")
    assert qc.place_group("guard:nowhere-yet") == "guard:nowhere-yet"      # undrafted: reported as not placed
    assert qc.place_group("039F26:Skyrim.esm") == "039F26:Skyrim.esm"


def test_a_called_ally_and_a_home_in_a_place_compile_to_their_blocks():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    assert c.results([{"giveAlly": ["npc.a", "Call Her", "Send Her Home"]}], "stage 92") == [
        {"do": "give_ally", "ref": "npc.a", "call": "Call Her", "dismiss": "Send Her Home"}]
    c.results([{"giveAlly": ["npc.a"]}], "stage 92")
    assert c.refused and c.refused[-1][0] == "giveAlly"
    home = c.results([{"giveHome": ["tribal-camp-m2-m68:space:DushnikhYalLonghouse", "Longhouse"]},
                      {"giveHome": ["no-such-place:space:Keep", "Keep"]}], "stage 92")
    assert home[0]["cell"].endswith(":ArgoniaNWPlaces.esp") and home[1]["cell"] == "no-such-place:space:Keep"


def test_a_line_can_turn_its_speaker_on_the_player():
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    assert c.results([{"speakerHostile": True}], "topic t") == [{"do": "speaker_hostile"}]


def test_a_person_met_before_the_quest_sends_the_player_is_marked_only_where_it_does():
    """MN13: the ghost before the gate answers a diver who comes to her before the steward has told of the tower."""
    from types import SimpleNamespace

    from tools.questform import rules as qr
    ln = {"id": "a", "speaker": "npc.ghost", "results": [{"do": "set_stage", "stage": 30}]}
    other = {**ln, "results": [{"do": "set_stage", "stage": 40}]}

    def fm(later):
        return SimpleNamespace(numbers=[10, 20, 30], open_lines=lambda n: [later] if n == 20 else [],
                               active_objectives=lambda n: [{"targets": ["npc.ghost"]}] if n == 20 else [])
    assert qr._told_ahead(fm(ln), ln, 10)
    assert not qr._told_ahead(fm(other), ln, 10) and not qr._told_ahead(fm(ln), ln, 20)


def test_the_player_joins_a_camp_and_a_set_hangs_on_one_marker():
    from types import SimpleNamespace

    from tools.questform import rules as qr
    c = _compiler({"id": "quest.main.mnxx", "stages": []})
    out = c.results([{"joinFaction": ["town:tribal-camp-m2-m68"]}], "stage 40")
    assert out[0]["do"] == "join_faction" and out[0]["faction"].endswith(":ArgoniaNWPlaces.esp")
    fm = SimpleNamespace(refs={"marker.a": {"enabled": False}, "npc.a": {"enabled": True, "parent": "marker.a"}},
                         start_on=None, switches=lambda: [(20, "marker.a", True)])
    fm.on_at = lambda r, n: qr.Form.on_at(fm, r, n)
    assert not fm.on_at("npc.a", 10) and fm.on_at("npc.a", 20)


def _view(placement):
    c = _compiler({"id": "quest.main.mnxx", "stages": [], "placements": [placement]})
    return c


def test_a_new_weapon_bears_the_enchantment_its_placement_gives():
    c = _view({"ref": "thing.pike", "base": {"kind": "template_item", "id": "021299:ArgoniaNewWorld.esm",
                                             "enchantment": "0AA15C:Skyrim.esm"}})
    assert c._enchantment("thing.pike") == "0AA15C:Skyrim.esm"
    assert c._enchantment("thing.other") is None


def test_a_person_fights_as_the_one_the_placement_gives():
    c = _view({"ref": "npc.mage", "fightsAs": "Skyrim.esm:0E1061"})
    assert c._view_word("npc.mage", "fightsAs") == "Skyrim.esm:0E1061"
    assert c._view_word("npc.other", "fightsAs") is None


def test_a_sequence_stays_open_at_a_next_stage_that_states_the_same_moves():
    c = _compiler({"id": "quest.main.mnxx", "stages": [{"id": 30, "successors": [{"to": 32, "when": {}}]}]})
    c.sequences, c.use = {}, lambda ref, where: ref
    for frm in (30, 32):
        c.mover({"sequenceStruck": ["a", "b"]}, frm, 40, f"stage {frm}")
        c.mover({"sequenceWrong": ["a", "b"]}, frm, 35, f"stage {frm}")
    assert c.sequences == {("a", "b"): {"prerequisite": 30, "sets": 40, "wrong": 35}} and not c.refused


def test_a_quest_that_is_not_written_still_meets_the_row_limit(monkeypatch):
    from tools.questform import __main__ as qm
    monkeypatch.setattr(qm.qc, "compile_quest", lambda w, q: ({"quest": {"id": q}}, []))
    monkeypatch.setattr(qm, "all_forms", lambda w: [])
    monkeypatch.setattr(qm.rules, "check", lambda form, forms: [])
    monkeypatch.setattr(qm.rules, "check_set", lambda forms: [("result-limits", "156 rows"), ("set-stages", "x")])
    assert qm.terms_of(None, "quest.a")[1] == ["check:result-limits"]
