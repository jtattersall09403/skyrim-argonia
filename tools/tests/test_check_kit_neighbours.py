"""Parity's reverse leaves out a neighbour's rows: a kit place's lane plugin builds its navmesh group beside it, and
a neighbour's door leaf in a shared cell is the neighbour's, never 'built here, and no row of the studio shows it'."""
import json

from tools.places import check
from tools.places import build as B


def test_a_neighbours_formids_are_not_this_places(tmp_path):
    (tmp_path / "mine").mkdir()
    (tmp_path / "next").mkdir()
    (tmp_path / "mine" / "formids.json").write_text(json.dumps({"ref:mine.A": 0x10}))
    (tmp_path / "next" / "formids.json").write_text(json.dumps({"ref:next.B": 0x0582C6}))
    got = check.others_refs(tmp_path / "mine")
    assert f"{B.PLUGIN}:0582C6" in got and f"{B.PLUGIN}:000010" not in got


def test_a_kit_building_on_the_road_bed_may_be_accepted_and_a_way_blocker_may_not():
    rows = [{"check": "streets", "ids": ["p.R1"], "why": "the owner's city kit built this ruin piece here, kept as built"},
            {"check": "streets", "ids": ["p.W1"], "why": "a crate that should simply be moved off the way here"}]
    res = {"streets": ["p.R1 (ruin.nif) stands on the world road's painted bed (5.2 m2): move it off the road to front it",
                       "way p.way: p.W1 (crate) stands in the walk at [0, 0], 4 units from its middle: move it"]}
    fails, acc = check.apply_accepted(res, rows)
    assert len(acc["streets"]) == 1 and "p.R1" in acc["streets"][0]
    assert any("p.W1" in f for f in fails["streets"])


def test_a_neighbours_new_row_with_an_id_of_this_build_alone_is_the_neighbours(tmp_path):
    """A draft check's build gives a neighbour's new rows ids and leaves them out of its files: Ysan's 144 stones were
    charged to Coldbrine's first landing."""
    for n, fk in (("mine", 0x10), ("next", 0x070373)):
        (tmp_path / "places" / n).mkdir(parents=True)
        (tmp_path / "shards" / n).mkdir(parents=True)
        (tmp_path / "shards" / n / "plan.json").write_text(json.dumps({"refs": [{"fk": f"{B.PLUGIN}:{fk:06X}"}]}))
    assert check.others_refs(tmp_path / "places/mine", tmp_path / "shards/mine") == {f"{B.PLUGIN}:070373"}
