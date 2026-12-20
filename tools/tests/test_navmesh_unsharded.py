"""A place's clear row on a ref the world writer places from its own folders (an ecology harvest pod) is in no refs
shard: placed.unsharded finds it, so the place's navmesh never calls the world and its shards 'not of one build'."""
import json

from tools.navmesh import placed


def test_harvest_pod_is_unsharded(tmp_path):
    (tmp_path / "ecology" / "harvest").mkdir(parents=True)
    (tmp_path / "ecology" / "harvest" / "cy-003.jsonl").write_text(
        json.dumps({"base": "Skyrim.esm:FloraSwampFungalPod01", "x": -231509.4, "y": -10454.2, "z": -10.6}) + "\n")
    rows = [[-231509.4, -10454.2, -10.6], [-231000.0, -10000.0, 0.0]]
    got = placed.unsharded(tmp_path, rows)
    assert got == {(-231509.4, -10454.2, -10.6)}


def test_nothing_elsewhere(tmp_path):
    assert placed.unsharded(tmp_path, [[0.0, 0.0, 0.0]]) == set()
