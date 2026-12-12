"""The tally counts what a record's refs are (held, created in a container) and both shapes of every pair, so a
station covering a shape a quest builds is never called unused (the deploy check's questform red, 2026-12-12)."""
import json

import yaml

from tools.questform.provingground import tally


def test_held_and_created_refs_counted(tmp_path):
    rec = {"id": "quest.main.t1", "code": "T1", "placements": [
        {"ref": "npc.t1.sesk", "kind": "person", "held": True},
        {"ref": "thing.t1.pack", "kind": "thing"},
        {"ref": "thing.t1.jar", "kind": "thing", "container": "thing.t1.pack"}]}
    (tmp_path / "t1.yaml").write_text(yaml.safe_dump(rec))
    shapes, _ = tally.from_records(tmp_path)
    assert shapes["ref.held"] == {"T1"} and shapes["ref.created:container"] == {"T1"}


def test_shapes_of_a_planned_pair_counted(tmp_path, monkeypatch):
    p = tmp_path / "planned.json"
    p.write_text(json.dumps({"shapes": [], "adjacencies": [{"pair": "a.x@inside > b.y", "by": "cite"}]}))
    monkeypatch.setattr(tally, "PLANNED", p)
    monkeypatch.setattr(tally, "from_records", lambda: ({}, {}))
    t = tally.tally()
    assert "a.x@inside" in t["shapes"] and "b.y" in t["shapes"]
