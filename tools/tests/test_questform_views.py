"""A record kept as its YAML view (its places not in the story database yet) is compiled as far as it can be when it
is written: every term outside the form's vocabulary is refused then, not when its places are built
(tools/questform/compile.py lint_view; `python3 -m tools.questform compile <view.yaml>`, and the gate)."""

import copy
from pathlib import Path

import pytest
import yaml

from tools.argonia_world import db
from tools.questform import compile as qc

ROOT = Path(__file__).resolve().parents[2]
VIEWS = sorted((ROOT / "newworld/story/quests").glob("*/*.yaml"))
MN04 = ROOT / "newworld/story/quests/main/mn04.yaml"


@pytest.fixture(scope="module")
def world():
    return db.load()


def lint(world, tmp_path, rec):
    p = tmp_path / "view.yaml"
    p.write_text(yaml.safe_dump(rec, allow_unicode=True))
    return qc.lint_view(world, p)


@pytest.fixture(scope="module")
def mn04():
    return yaml.safe_load(MN04.read_text())


def test_every_main_quest_view_refuses_nothing(world):
    assert len(VIEWS) >= 19
    for p in VIEWS:
        refused, _ = qc.lint_view(world, p)
        assert refused == [], (p.name, refused)


def _first(rec):
    return rec["stages"][0]


def test_standing_in_a_place_is_refused_and_arriving_is_built(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    refused, owed = lint(world, tmp_path, rec)
    assert refused == [] and owed == []
    _first(rec)["successors"].insert(0, {"to": 20, "when": {"inSettlement": "tribal-camp-m2-m68"}})
    assert [r[0] for r in lint(world, tmp_path, rec)[0]] == ["inSettlement"]


def test_a_door_is_only_locked_or_unlocked(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    _first(rec).setdefault("onEnter", []).append({"setDoorAccess": ["thing.mn04.cage", "open"]})
    assert [r[0] for r in lint(world, tmp_path, rec)[0]] == ["setDoorAccess"]
    _first(rec)["onEnter"][-1] = {"setDoorAccess": ["thing.mn04.cage", "unlocked"]}
    assert lint(world, tmp_path, rec)[0] == []


def test_a_negated_flag_is_refused_and_a_counter_below_a_number_is_not(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    topic = rec["topics"][0]
    topic["when"] = {"not": {"flag": ["flag.x", True]}}
    assert [r[0] for r in lint(world, tmp_path, rec)[0]] == ["not"]
    topic["when"] = {"flag": ["flag.x", False]}
    assert lint(world, tmp_path, rec)[0] == []
    topic["when"] = {"not": {"counterAtLeast": ["counter.x", 5]}}
    assert lint(world, tmp_path, rec)[0] == []


def test_a_gate_moving_a_stage_and_a_condition_round_a_take_are_refused(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    _first(rec)["successors"].insert(0, {"to": 20, "when": {"counterAtLeast": ["counter.x", 5]}})
    _first(rec)["successors"].insert(0, {"to": 30, "when": {"all": [{"hasItem": ["thing.mn04.cage-key", 1]},
                                                                    {"flag": ["flag.x", True]}]}})
    assert sorted(r[0] for r in lint(world, tmp_path, rec)[0]) == ["all", "counterAtLeast as a mover"]


def test_a_value_of_the_wrong_kind_is_refused_not_a_crash(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    _first(rec).setdefault("onEnter", []).append({"setFactionRank": ["faction.toh-reel-ka", "reel-ka"]})
    assert [r[0] for r in lint(world, tmp_path, rec)[0]] == ["record"]


def test_the_blocks_once_owed_now_fit(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    _first(rec).setdefault("onEnter", []).append({"endingScene": "use", "messages": ["The trees heal."]})
    _first(rec)["onEnter"].append({"setPlayerName": True})
    refused, owed = lint(world, tmp_path, rec)
    assert refused == [] and owed == []


def test_a_view_is_the_quest_its_id_names(world):
    """Every reader takes a new-world quest by its id from its YAML view: its placements and things are the view's,
    the place's cast person is the place's built actor, and a topic's `grants` are what its line does."""
    from tools.argonia_world import quest_record
    assert quest_record.view_path("quest.main.mn01").name == "mn01.yaml"
    assert not quest_record.to_rows(quest_record.load(world, "quest.main.mn01")).errors
    form, refused = qc.compile_quest(world, "quest.main.mn01")
    assert form is not None and not [r for r in refused if r[0] == "placement"]
    okeeh = next(r for r in form["refs"] if r["id"] == "npc.mn.okeeh")
    assert okeeh["placement"]["existing"].endswith(":ArgoniaNWPlaces.esp")
    pick = next(ln for ln in form["lines"] if ln["id"].startswith("topic.mn01-pick-one-handed@"))
    assert {"do": "raise_skill", "skill": "OneHanded", "by": 5} in pick["results"]
    assert {"do": "add_number", "number": "counter.mn01.picked", "value": 1} in pick["results"]


def test_a_given_load_order_item_takes_its_name_from_the_records_things(world):
    """A Skyrim item given by its form key (its strings are localised, so the base index has no name) is named by
    the record's own `things` row: MN03's three potions of Cure Poison."""
    form, refused = qc.compile_quest(world, "quest.main.mn03")
    assert form is not None, refused
    assert form["names"]["065A64:Skyrim.esm"] == "Potion of Cure Poison"


def test_a_speaks_first_line_opens_at_every_stage_its_topic_holds(world):
    # Dralin's topic is open at 31 to 36 (one stage per trade pick) and 40, never at 37: the line's window runs 31 to
    # 40 less 37 (GetStage != 37), so he greets on the five-skills way (37, then 40) as on the trade way
    form, refused = qc.compile_quest(world, "quest.main.mn01")
    assert form is not None, refused
    sf = [ln for ln in form["lines"] if ln["kind"] == "speaks_first"]
    assert [(ln["first_stage"], ln["last_stage"]) for ln in sf] == [(31, 40)]
    assert [c for c in sf[0]["conditions"] if c["is"] == "stage_is"] == [
        {"is": "stage_is", "quest": "quest.main.mn01", "stage": 37, "not": True}]


def test_a_general_topic_during_a_core_exchange_is_refused(world, tmp_path, mn04):
    """Core exchange first (blocks.md): while Sesk's core exchange is open (her call from the cage, stage 15), her
    general topic is not offered; opened at that stage, the record is refused, and as built it is clean."""
    import copy
    assert not [r for r in lint(world, tmp_path, mn04)[0] if r[0] == "core exchange first"]
    rec = copy.deepcopy(mn04)
    who = next(t for t in rec["topics"] if t["id"] == "topic.mn04-sesk-who")
    who["stages"] = sorted(set(who["stages"]) | {15})
    refused, _ = lint(world, tmp_path, rec)
    assert [r for r in refused if r[0] == "core exchange first" and "topic.mn04-sesk-who" in r[1]], refused


def test_a_new_world_view_is_never_imported(world):
    """A new-world record is its YAML view: the importer says so, never a database constraint error."""
    from tools.argonia_world import quest_record
    errs = quest_record.import_record(world, quest_record.load_yaml(quest_record.view_path("quest.main.mn01")))
    assert len(errs) == 1 and "never imported" in errs[0], errs
