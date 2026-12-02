"""A place's overheard scenes (tools/questform/scenes.py): their rules, and each built as a form that passes the form's rules."""
import json

import yaml

from tools.questform import rules, scenes


def _root(tmp_path, lines, near="ref:p.post"):
    for d in ("newworld/sources/people", "newworld/places/p", "newworld/story/scenes"):
        (tmp_path / d).mkdir(parents=True)
    people = [{"id": "p.a", "name": "Ana"}, {"id": "p.b", "name": "Bo"}]
    (tmp_path / "newworld/sources/people/p.json").write_text(json.dumps({"people": people}))
    (tmp_path / "newworld/places/p/formids.json").write_text(json.dumps({"actor:p.a": 65537, "actor:p.b": 65538,
                                                                      "ref:p.post": 65539}))
    doc = {"place": "p", "scenes": [{"id": "arrival", "kind": "arrival", "near": near,
                                     "cites": "place_note:p/arrival", "lines": lines}]}
    (tmp_path / "newworld/story/scenes/p.yaml").write_text(yaml.safe_dump(doc))
    return tmp_path, doc


GOOD = [["p.a", "One."], ["p.b", "Two."], ["p.a", "Three."], ["p.b", "Four."]]


def test_a_whole_scene_builds_a_form_that_passes(tmp_path):
    root, doc = _root(tmp_path, GOOD)
    assert scenes.faults(doc, root) == []
    form = scenes.form_of(doc, doc["scenes"][0], root)
    assert rules.check(form) == []
    assert form["lines"][-1]["results"] == [{"do": "set_stage", "stage": 20}]
    assert form["refs"][0]["placement"] == {"existing": "010001:ArgoniaNWPlaces.esp"}
    assert not any(s["shown"] for s in form["stages"])


def test_each_rule_fires(tmp_path):
    root, doc = _root(tmp_path, [["p.a", "One."], ["p.a", "Two."], ["p.c", "Three."]], near="ref:nowhere")
    f = " | ".join(scenes.faults(doc, root))
    for want in ("is no placed ref", "3 lines", "take turns", "p.c is not a person"):
        assert want in f
