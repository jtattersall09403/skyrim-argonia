"""The parity check leaves a neighbour's rows alone whichever part of its form ids they stand in."""
import json

from tools.places import build as B
from tools.places import check


def test_every_part_of_a_neighbours_ids_is_read(tmp_path):
    for name, ids in (("here", {"a": 1}), ("there", {"b": 2})):
        (tmp_path / name).mkdir()
        (tmp_path / name / "formids.json").write_text(json.dumps(ids))
    (tmp_path / "there" / "formids.1.json").write_text(json.dumps({"c": 3}))
    assert check.others_refs(tmp_path / "here") == {f"{B.PLUGIN}:000002", f"{B.PLUGIN}:000003"}
