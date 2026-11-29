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


def test_standing_in_a_place_is_refused_and_arriving_is_the_owed_block(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    refused, owed = lint(world, tmp_path, rec)
    assert refused == [] and [r[0] for r in owed] == ["placeEntered"]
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


def test_an_owed_block_is_owed_not_refused(world, tmp_path, mn04):
    rec = copy.deepcopy(mn04)
    _first(rec).setdefault("onEnter", []).append({"endingScene": "use", "messages": ["The trees heal."]})
    _first(rec)["onEnter"].append({"setPlayerName": True})
    refused, owed = lint(world, tmp_path, rec)
    assert refused == [] and sorted(r[0] for r in owed) == ["endingScene", "placeEntered", "setPlayerName"]
