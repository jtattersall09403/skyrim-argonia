"""A place's overheard scenes (tools/questform/scenes.py): their rules, and each built as a form that passes the form's rules."""
import json
import struct
from pathlib import Path

import pytest

import yaml

from tools.questform import rules, scenes


def _root(tmp_path, lines, near="ref:p.post"):
    for d in ("newworld/sources/people", "newworld/places/p", "newworld/story/scenes"):
        (tmp_path / d).mkdir(parents=True)
    people = [{"id": "p.a", "name": "Ana"}, {"id": "p.b", "name": "Bo"}]
    (tmp_path / "newworld/sources/people/p.json").write_text(json.dumps({"people": people}))
    (tmp_path / "newworld/places/p/formids.json").write_text(json.dumps({"actor:p.a": 65537, "actor:p.b": 65538,
                                                                      "ref:p.post": 65539}))
    out = {"kind": "work", "at": {"space": "exterior"}}
    routine = {"p.a": [{"start": 8, **out, "hours": 12}, {"start": 20, "hours": 12, "kind": "sleep", "at": {"space": "home"}}],
               "p.b": [{"start": 6, **out, "hours": 6}, {"start": 12, "hours": 2, "kind": "eat", "at": {"space": "home"}},
                       {"start": 14, **out, "hours": 6}]}
    (tmp_path / "newworld/places/p/people.jsonl").write_text(
        "".join(json.dumps({"id": k, "routine": v}) + "\n" for k, v in routine.items()))
    doc = {"place": "p", "scenes": [{"id": "arrival", "kind": "arrival", "near": near,
                                     "cites": "place_note:p/arrival", "lines": lines,
                                     "heard": scenes.lines_key({"lines": lines})}]}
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
    # started as Skyrim's town scenes are: by the Actor Dialogue event, in the hours both speakers are out and awake
    st = form["quest"]["start"]
    assert st["by"] == "actor_dialogue" and st["speakers"] == [r["id"] for r in form["refs"][:2]]
    assert st["hours"] == [14, 20]          # 8-20 and 6-12, 14-20 share 8-12 and 14-20; the longer run
    assert form["stages"][0]["results"] == [{"do": "play_scene", "scene": form["lines"][0]["scene"]}]
    assert form["triggers"] == []


def test_a_scene_whose_speakers_never_meet_awake_is_named_and_not_built(tmp_path):
    root, doc = _root(tmp_path, GOOD)
    people = root / "newworld/places/p/people.jsonl"
    rows = [json.loads(x) for x in people.read_text().splitlines()]
    rows[1]["routine"] = [{"start": 22, "hours": 8, "kind": "patrol", "at": {"space": "exterior"}},
                          {"start": 6, "hours": 16, "kind": "sleep", "at": {"space": "home"}}]
    people.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert scenes.never(doc, root) == ["p/arrival: its speakers' routines never have them both outdoors, awake and near its spot"]
    assert scenes.shared_hours(doc, doc["scenes"][0], root) == set()


def test_the_window_is_the_longest_run_round_midnight():
    assert scenes.window({21, 22, 23, 0, 1, 9}) == [21, 2]
    assert scenes.window(set(range(24))) == [0, 24]
    assert scenes.window({20, 21, 22, 23}) == [20, 24]
    assert scenes.window(set()) is None


def test_an_actor_dialogue_start_holds_its_rules(tmp_path):
    root, doc = _root(tmp_path, GOOD)
    form = scenes.form_of(doc, doc["scenes"][0], root)
    form["quest"]["start"]["speakers"][1] = form["quest"]["start"]["speakers"][0]
    form["stages"][0]["results"] = []
    f = " | ".join(m for _, m in rules.check(form))
    assert "one person" in f and "plays no scene" in f


def test_each_rule_fires(tmp_path):
    root, doc = _root(tmp_path, [["p.a", "One."], ["p.a", "Two."], ["p.c", "Three."]], near="ref:nowhere")
    f = " | ".join(scenes.faults(doc, root))
    for want in ("is no placed ref", "3 lines", "take turns", "p.c is not a person"):
        assert want in f


def _scen(edid, phase_conds):
    sub = lambda t, v=b"": t + struct.pack("<H", len(v)) + v  # noqa: E731
    body = sub(b"EDID", edid.encode() + b"\0") + sub(b"FNAM", struct.pack("<I", 3))
    for conds in phase_conds:
        body += sub(b"HNAM") + sub(b"NAM0", b"line\0") + sub(b"NEXT") + b"".join(sub(b"CTDA", bytes(32)) for _ in range(conds)) + sub(b"HNAM")
    body += sub(b"ALID", bytes(4))
    rec = b"SCEN" + struct.pack("<IIIII", len(body), 0, 0, 0, 0) + body
    return b"GRUP" + struct.pack("<I", 24 + len(rec)) + b"SCEN" + bytes(12) + rec


def test_held_names_a_scene_whose_phase_waits_on_completion_conditions(tmp_path):
    esp = tmp_path / "s.esp"
    esp.write_bytes(_scen("ARG_SC_Ok", [0, 0, 0, 0]) + _scen("ARG_SC_Held", [0, 3]))
    assert scenes.held(esp) == ["ARG_SC_Held"]


BUILT = Path(__file__).resolve().parents[2] / "out/ArgoniaScenes.esp"


@pytest.mark.skipif(not BUILT.exists(), reason="no built scenes plugin here")
def test_no_built_town_scene_can_hold_its_speakers():
    """Every built scene's phases end when their line is said, as Skyrim.esm's town chat scenes do."""
    assert scenes.held(BUILT) == []


def _hall(tmp_path, **start):
    root, doc = _root(tmp_path, GOOD)
    hall = {"kind": "work", "at": {"space": "hall"}}
    rows = {"p.a": [{"start": 9, "hours": 8, **hall}], "p.b": [{"start": 10, "hours": 2, **hall}]}
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps({"id": k, "routine": v}) + "\n"
                                                                 for k, v in rows.items()))
    doc["scenes"].append({"id": "hearing", "kind": "hearing", "space": "hall", "near": "ref:p.post",
                          "cites": "place_note:p/present", "lines": GOOD, "heard": scenes.lines_key({"lines": GOOD}), **start,
                          "outcome": {"topic": "the racks", "decided": "The racks go to the bank.",
                                      "effects": [{"put": "item.gold", "count": 10, "into": "ref:p.post"},
                                                  {"grudge": ["p.b", "p.a"]}],
                                      "parties": [{"person": "p.a", "won": True, "told": "She won.", "own": "I won."},
                                                  {"person": "p.b", "won": False, "told": "He lost.", "own": "I lost."}]}})
    return root, doc


def test_a_hearing_plays_whenever_its_speakers_are_in_the_room_and_rests_as_skyrims_courts(tmp_path):
    """Skyrim's court scenes are Actor Dialogue quests gated only on their speakers, never on the hour, each resting
    576 hours after it plays (Dragonsreach, Understone, the Palace of the Kings)."""
    root, doc = _hall(tmp_path)
    assert scenes.faults(doc, root) == []
    form = scenes.form_of(doc, doc["scenes"][1], root)
    assert rules.check(form) == []
    start = form["quest"]["start"]
    assert start["by"] == "actor_dialogue" and start["hours"] == [10, 12] and start["reset_hours"] == 576
    doc["scenes"][1]["at"] = 10                  # a fixed hour is the old way: refused
    assert any("no hour" in f for f in scenes.faults(doc, root))


def _hall_refs(root, door_at):
    hall = root / "newworld/places/p/spaces/hall"
    hall.mkdir(parents=True, exist_ok=True)
    rows = [{"id": "p.post", "pos": [0, 0, 0]},
            {"id": "p.door", "kind": "door", "pos": [*door_at, 0], "door": {"to_space": "exterior", "to_ref": "p.out"}}]
    (hall / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_a_first_entry_hearing_is_played_once_by_a_box_at_the_way_in(tmp_path):
    """Helstrom walk, F069: the box stood at a mat 2,700 units from the hall's one door, and a player who came in and
    stood at the hearing never set it off; its judge, whose day has her in the hall 9 to 12 and 3 to 8, was away."""
    root, doc = _hall(tmp_path, start="first_entry", enter="ref:p.post")
    _hall_refs(root, [100, 100])
    assert scenes.faults(doc, root) == []
    assert scenes.brought(doc, doc["scenes"][1], root) == ["p.a", "p.b"]   # heard at any hour: everyone is brought
    form = scenes.form_of(doc, doc["scenes"][1], root)
    assert rules.check(form) == []
    assert form["quest"]["start"] == {"by": "game", "stage": 0}
    box = next(r for r in form["refs"] if r["kind"] == "marker")
    assert box["placement"]["base"]["id"] == scenes.ZONE_BASE
    assert form["triggers"] == [{"id": f"arrive.{box['id']}.0-10", "kind": "arrive", "ref": box["id"],
                                 "prerequisite": 0, "sets": 10}]
    assert form["stages"][1]["results"] == [{"do": "play_scene", "scene": form["lines"][0]["scene"], "stops": True}]   # its end stops the quest, which then holds nobody
    assert all(ln["first_stage"] == 10 for ln in form["lines"])
    assert form["lines"][0]["player_within"] == scenes.HEARD_WITHIN   # heard whole: it waits for the player near
    assert not any(s["shown"] or s["ending"] != "none" for s in form["stages"])
    _hall_refs(root, [2700, 0])                                        # a way in beyond the box: refused
    assert any("outside the arrive box" in f for f in scenes.faults(doc, root))
    _hall_refs(root, [100, 100])
    doc["scenes"][1]["start"] = "at_noon"
    assert any("first_entry or none" in f for f in scenes.faults(doc, root))


def test_a_patroller_is_never_in_the_hall_its_patrol_stop_names(tmp_path):
    """Raxeela-Hut (Helstrom walk 5): her day's 8 to 8 stop was a patrol naming the Xanmeer's door post, but a patrol
    walks its chain of outdoor points, so her day never brings her to the hall: the court brings her for her hearing."""
    root, doc = _hall(tmp_path)
    rows = {"p.a": [{"start": 8, "hours": 12, "kind": "patrol", "at": {"space": "hall", "ref": "p.post"}}],
            "p.b": [{"start": 10, "hours": 2, "kind": "work", "at": {"space": "hall"}}]}
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps({"id": k, "routine": v}) + "\n"
                                                                 for k, v in rows.items()))
    assert scenes.brought(doc, doc["scenes"][1], root) == ["p.a"]   # the court brings her for her hearing


def test_speakers_both_outdoors_but_far_apart_never_meet_at_the_spot(tmp_path):
    """Helstrom's South Gate arrival: the pilgrim host waited by the gate's cypress at eight and ten, the pilgrim guide
    came at seven in the evening, and at that hour he stood 160 m away by the lodge; both were outdoors, so the old
    check passed a scene that could never play."""
    root, doc = _root(tmp_path, GOOD)
    d = root / "newworld/places/p/spaces/exterior"
    d.mkdir(parents=True)
    d.joinpath("refs.jsonl").write_text(json.dumps({"id": "p.post", "pos": [0, 0, 0]}) + "\n"
                                        + json.dumps({"id": "p.lodge", "pos": [11000, 0, 0]}) + "\n")
    rows = {"p.a": [{"start": 8, "hours": 1, "kind": "wander", "at": {"space": "exterior", "pos": [100, 0], "radius": 256}},
                    {"start": 9, "hours": 11, "kind": "wander", "at": {"space": "exterior", "ref": "p.lodge", "radius": 512}}],
            "p.b": [{"start": 19, "hours": 1, "kind": "wander", "at": {"space": "exterior", "pos": [-200, 0], "radius": 256}}]}
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps({"id": k, "routine": v}) + "\n"
                                                                 for k, v in rows.items()))
    assert scenes.never(doc, root) == ["p/arrival: its speakers' routines never have them both outdoors, awake and near its spot"]
    rows["p.a"][1]["hours"] = 10
    rows["p.a"].append({"start": 19, "hours": 1, "kind": "wander", "at": {"space": "exterior", "pos": [0, 300], "radius": 256}})
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps({"id": k, "routine": v}) + "\n"
                                                                 for k, v in rows.items()))
    assert scenes.shared_hours(doc, doc["scenes"][0], root) == {19}


def test_an_overheard_scene_follows_its_quest_and_waits_for_the_player(tmp_path):
    """Karsh-Naal's fire: as Skyrim's camp scenes (dunHaltedStreamCampQST), the speakers held at the spot from the
    quest's stage, the first line waiting for the player near, the quest moving past its window ending it."""
    root, doc = _root(tmp_path, GOOD)
    doc["scenes"][0].update(kind="overheard", within=1200, **{"while": {"quest": "quest.main.mn04", "from": 10, "to": 14}})
    assert scenes.faults(doc, root) == [] and scenes.never(doc, root) == []
    form = scenes.form_of(doc, doc["scenes"][0], root)
    assert rules.check(form) == []
    assert form["quest"]["start"] == {"by": "quest_stage", "quest": "quest.main.mn04", "quest_stage": 10, "stage": 0}
    assert form["lines"][0]["player_within"] == 1200 and not any("player_within" in ln for ln in form["lines"][1:])
    assert all(r["waits"] == {"from": 0, "to": 0, "at": next(x["id"] for x in form["refs"] if x["kind"] == "marker")}
               for r in form["refs"] if r["kind"] == "person")
    assert form["triggers"][0]["quest_stage"] == 15 and form["triggers"][0]["sets"] == 20
    del doc["scenes"][0]["while"]
    assert any("follows a quest" in f for f in scenes.faults(doc, root))


def test_a_hearing_that_follows_the_main_quest_is_offered_only_in_its_stages(tmp_path):
    root, doc = _hall(tmp_path, **{"while": {"quest": "quest.main.mn05", "from": 0, "to": 19}})
    assert scenes.faults(doc, root) == []
    form = scenes.form_of(doc, doc["scenes"][1], root)
    assert form["quest"]["start"]["when"] == [{"is": "stage_at_least", "quest": "quest.main.mn05", "stage": 0},
                                              {"is": "stage_at_least", "quest": "quest.main.mn05", "stage": 20, "not": True}]


def test_a_hall_court_makes_one_hearing_due_at_a_time_each_once(tmp_path):
    """No hearing is heard twice and one is due at a time: the court's stage says which, each hearing's quest is Run
    Once, and a speaker whose day never brings them to the hall is brought for their hearing alone."""
    root, doc = _hall(tmp_path)
    second = dict(doc["scenes"][1], id="hearing-2")
    doc["scenes"].append(second)
    court = scenes.court_form(doc, root)
    assert rules.check(court) == []
    assert [s["number"] for s in court["stages"]] == [10, 15, 20, 25]
    assert {(t["kind"], t["prerequisite"], t["sets"]) for t in court["triggers"]} == {
        ("quest_stage", 10, 15), ("timer", 15, 20), ("quest_stage", 20, 25)}
    form = scenes.form_of(doc, second, root)
    assert form["quest"]["start"]["once"] is True
    assert form["quest"]["start"]["when"] == [{"is": "stage_is", "quest": "quest.scene.p.court", "stage": 20}]


def test_a_hearing_changes_something_a_player_can_touch(tmp_path):
    root, doc = _hall(tmp_path)
    form = scenes.form_of(doc, doc["scenes"][1], root)
    box = next(r for r in form["refs"] if r["id"].startswith("box."))
    assert form["stages"][1]["results"] == [{"do": "put_item", "item": "item.gold", "count": 10, "into": box["id"]},
                                            {"do": "set_number", "number": "grudge.b.a", "value": 1}]
    doc["scenes"][1]["outcome"]["effects"] = [{"grudge": ["p.b", "p.a"]}]
    assert any("can touch" in f for f in scenes.faults(doc, root))
    del doc["scenes"][1]["outcome"]
    assert any("has an outcome" in f for f in scenes.faults(doc, root))


def test_a_scene_whose_lines_changed_since_they_were_heard_is_refused(tmp_path):
    root, doc = _root(tmp_path, GOOD)
    doc["scenes"][0]["lines"][0][1] = "One, reworded."
    assert any("have not passed the listener test" in x for x in scenes.faults(doc, root))
    f = root / "newworld/story/scenes/p.yaml"
    f.write_text(scenes.stamp_heard(f.read_text(), "arrival", "abc123"))
    assert yaml.safe_load(f.read_text())["scenes"][0]["heard"] == "abc123"


def test_a_hearing_starts_in_every_sitting_of_its_elder(tmp_path):
    """Helstrom walk, F072: the offerings' elder sits 9 to 12 and 3 to 8; its start took only the longer sitting, so a
    walker at the hall from 9:36 to 14:32 never heard it. Every run of the sitting speakers' hours is a start window."""
    root, doc = _hall(tmp_path)
    hall = {"kind": "work", "at": {"space": "hall"}}
    rows = {"p.a": [{"start": 9, "hours": 3, **hall}, {"start": 15, "hours": 5, **hall}],
            "p.b": [{"start": 9, "hours": 11, **hall}]}
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps({"id": k, "routine": v}) + "\n"
                                                                 for k, v in rows.items()))
    form = scenes.form_of(doc, doc["scenes"][1], root)
    assert form["quest"]["start"]["hours"] == [9, 12, 15, 20]
    assert rules.check(form) == []
    assert scenes.runs({22, 23, 0, 1}) == scenes.window({22, 23, 0, 1})   # round midnight: one run, as before
