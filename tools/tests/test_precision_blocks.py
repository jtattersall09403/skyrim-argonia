"""Precision for our creatures (owner, #132 item 1): every placed creature kind with melee attacks resolves to a block
of our toml (or to Precision's own base file), and every bone and attack event a block names exists in the skeleton,
race and behaviour of each creature it serves, as measured in newworld/sources/precision/measured.json."""
import json
from pathlib import Path

import pytest

from tools.newworld import precision as P


def test_every_block_holds_to_the_measured_skeletons_races_and_behaviours():
    meas = json.loads(P.MEASURED.read_text())
    blocks = json.loads(P.BLOCKS.read_text())
    assert P.faults(meas, blocks, P.row_toml()) == []


def test_every_hostile_kind_is_measured_and_has_attacks_covered():
    meas = json.loads(P.MEASURED.read_text())
    hostile = [k for k, v in meas["kinds"].items() if v["hostile"]]
    assert len(hostile) >= 40
    covered = {k for b in json.loads(P.BLOCKS.read_text())["blocks"] for k in b["bptd"]} | set(meas["base"])
    for k in hostile:
        for rn in meas["kinds"][k]["races"]:
            r = meas["races"][rn]
            assert not r["events"] or r["bptd"] in covered, k


def test_the_measurement_lists_every_placed_creature_kind_of_the_current_world():
    placed = P._plugin_main() / "ecology"
    if not placed.exists():
        pytest.skip("no placed ecology on this machine")
    now = set(P.placed_kinds(placed))
    meas = set(json.loads(P.MEASURED.read_text())["kinds"])
    assert now <= meas, f"placed kinds not measured (rerun `precision measure`): {sorted(now - meas)}"


def test_render_names_each_block_once():
    import tomllib
    text = P.render(json.loads(P.BLOCKS.read_text()))
    defs = tomllib.loads(text)["AttackDefinitions"]
    keys = [f"{b['FormID']:06X}:{b['Plugin']}" for d in defs for b in d["BodyPartDataFormIDs"]]
    assert len(keys) == len(set(keys)) == len(defs)
    assert Path(P.DEPS).exists()
