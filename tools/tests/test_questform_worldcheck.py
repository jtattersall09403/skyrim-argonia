"""tools/questform/worldcheck.py: a hostile a quest stage switches on is judged by its place's spacing rule."""
import json

from tools.questform import worldcheck as W


def _place(tmp_path, rows):
    d = tmp_path / "camp"
    d.mkdir()
    (d / "quests.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path


REC = [{"id": "quest.q", "placements": [{"ref": "crab", "kind": "person", "hostile": True, "enabled": False},
                                         {"ref": "bandit", "kind": "person", "hostile": True},
                                         {"ref": "jar", "kind": "thing", "enabled": False}]}]


def test_only_staged_hostiles_are_listed(tmp_path):
    p = _place(tmp_path, [{"id": "quest.q/crab", "quest": "quest.q", "ref": "crab", "pos": [0, 0, 0]},
                          {"id": "quest.q/bandit", "quest": "quest.q", "ref": "bandit", "pos": [0, 0, 0]},
                          {"id": "quest.q/jar", "quest": "quest.q", "ref": "jar", "pos": [0, 0, 0]}])
    assert W.staged(p, REC) == {"camp": ["quest.q/crab"]}


def test_a_staged_hostile_near_people_fails(tmp_path, monkeypatch):
    p = _place(tmp_path, [{"id": "quest.q/crab", "quest": "quest.q", "ref": "crab", "pos": [0, 0, 0]}])
    monkeypatch.setattr(W, "staged", lambda places=None, records=None: {"camp": ["quest.q/crab"]})
    near = {"findings": [{"check": "hostile", "id": "quest.q/crab", "say": "the crab stands 10 m from a bed"},
                         {"check": "hostile", "id": "other", "say": "not ours"}]}
    assert W.findings(p, check=lambda *a, **k: near) == ["FAIL camp: the crab stands 10 m from a bed when its stage switches it on"]
    assert W.findings(p, check=lambda *a, **k: {"findings": []}) == []
