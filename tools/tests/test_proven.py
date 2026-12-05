"""The proven set and its check (tools/questform/proven.py), the tally and the stations' cover."""
import json
import shutil
from pathlib import Path

from tools.questform import proven
from tools.questform.provingground import stations

FORMS = Path(__file__).resolve().parents[1] / "questform/provingground/forms"


def _form(name="pg03"):
    return json.loads((FORMS / f"{name}.json").read_text())


def test_shapes_of_a_station_form():
    s = proven.form_shapes(_form("pg03"))
    assert {"trigger.take:thing@outside", "trigger.line:topic:person@outside", "start.line",
            "ending.completed", "gate.item", "objective.marker:thing"} <= s


def test_report_mode_never_refuses(capsys):
    doc = {"strict": False, "shapes": {}}
    bad = proven.faults(_form(), doc)
    assert bad and all("walk station" in b for b in bad)
    assert any("trigger.take:thing@outside is not proven: walk station pg03" in b for b in bad)


def test_proven_shapes_pass_and_a_changed_script_drops_them(tmp_path):
    repo = tmp_path
    for p in [proven.BUILDER] + sorted({s for v in proven.SCRIPTS.values() for s in v}):
        (repo / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(proven.REPO / p, repo / p)
    doc = {"strict": True, "shapes": {}}
    log = tmp_path / "ArgoniaProof-pg03-20261201T100000Z.log"
    log.write_text("pg03 step 1 ok  alias x\npg03 PASS pg03\n")
    assert proven.record([log], doc, repo) == ["pg03"]
    form = _form("pg03")
    left = [b for b in proven.faults(form, doc, repo) if "trigger.take:thing@outside" in b]
    assert left == []
    # a change to the take's generic script drops the take (and every shape of its family), never the gates
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("changed")
    after = proven.faults(form, doc, repo)
    assert any("trigger.take:thing@outside is its builder or scripts changed" in b for b in after)
    # a change to the builder drops them all
    (repo / proven.BUILDER).write_text("changed")
    assert any("objective.marker:thing is its builder or scripts changed" in b for b in proven.faults(form, doc, repo))


def test_record_never_turns_strict_and_a_failed_walk_proves_nothing(tmp_path):
    doc = {"strict": False, "shapes": {}}
    log = tmp_path / "ArgoniaProof-pg05-x.log"
    log.write_text("pg05 FAIL Step 2 (open her chest): objective 20 should be shown, but it is hidden.\n")
    assert proven.record([log], doc) == []
    assert doc == {"strict": False, "shapes": {}}
    log.write_text("pg11a PASS pg11a\n")
    assert proven.record([log], doc) == ["pg11"]
    assert doc["strict"] is False and "trigger.quest_stage" in doc["shapes"]


def test_a_hand_pass_names_its_evidence(tmp_path):
    doc = {"strict": False, "shapes": {}}
    covers = proven.record_hand("pg20", "film 2026-12-05-proving-ground, stills 2101 2102", doc)
    assert "trigger.arrive:marker@outside" in covers
    assert doc["shapes"]["trigger.arrive:marker@outside"]["log"].startswith("hand: film")
    import pytest
    with pytest.raises(SystemExit):
        proven.record_hand("pg20", " ", doc)


def test_the_main_quest_records_are_read_and_their_stations_named():
    by = proven.record_shapes(["MN01"])
    assert list(by) == ["MN01"] and "result.character_menu" in by["MN01"]
    doc = {"strict": False, "shapes": {}}
    lines = proven.records_report(doc, ["MN01"])
    assert lines[0].startswith("MN01: 0 of ")
    assert any("result.character_menu: walk pg18" in ln for ln in lines)
    proven.record_hand("pg18", "stills 1 2", doc)
    assert any(ln.strip() == "proven     result.character_menu (pg18)" for ln in proven.records_report(doc, ["MN01"]))


def test_main_refuses_only_when_strict(tmp_path, monkeypatch):
    p = tmp_path / "proven.json"
    p.write_text(json.dumps({"strict": False, "shapes": {}}))
    monkeypatch.setattr(proven, "PROVEN", p)
    assert proven.main([str(FORMS / "pg03.json")]) == 0
    p.write_text(json.dumps({"strict": True, "shapes": {}}))
    assert proven.main([str(FORMS / "pg03.json")]) == 1


def test_the_site_check_finds_a_margin_cell_and_a_near_place(tmp_path):
    db = tmp_path
    me = {"id": stations.PLACE, "world_x": stations.centre()[0], "world_y": stations.centre()[1], "cell_x": 1, "cell_y": -57}
    near = {"id": "outpost", "world_x": stations.centre()[0] + 5000, "world_y": stations.centre()[1], "cell_x": 1, "cell_y": -57}
    (db / "place.jsonl").write_text(json.dumps(me) + "\n" + json.dumps(near) + "\n")
    (db / "cell.jsonl").write_text('{"x":1,"y":-57,"margin":1}\n')
    bad = stations.site_faults(db)
    assert any("margin band" in b for b in bad) and any("5000 units from outpost" in b for b in bad)
    assert stations.site_faults() == []


def test_each_station_shape_is_one_it_covers():
    """A station's built form uses only shapes some station covers (nothing in it is unaccounted for)."""
    cov = stations.coverage()
    for f in sorted(FORMS.glob("*.json")):
        form = json.loads(f.read_text())
        extra = {s for s in proven.form_shapes(form) if s not in cov}
        # things in the hall read as outside until the place's draft gives the hall its cell
        extra = {s for s in extra if not s.endswith("@outside") or stations._room_cell()}
        assert not extra, (f.name, extra)


def test_the_base_index_finds_a_missing_key_a_wrong_kind_and_a_wrong_name():
    from tools.questform import baseindex
    idx = {"034CDF:Skyrim.esm": {"sig": "INGR", "edid": "SaltPile", "name": "Salt Pile"},
           "01412F:Skyrim.esm": {"sig": "NPC_", "edid": "Neetrenaza", "name": "Neetrenaza"},
           "06B30E:Skyrim.esm": {"sig": "CONT", "edid": "NobleChest01", "name": "Chest"},
           "034D22:Skyrim.esm": {"sig": "INGR", "edid": "Garlic", "name": "Garlic"}}
    form = _form("pg03")
    assert baseindex.form_faults(form, idx) == []
    form["refs"][1]["placement"]["base"]["id"] = "0F8E9C:Skyrim.esm"      # no such base
    form["refs"][0]["placement"]["base"]["id"] = "034CDF:Skyrim.esm"      # an ingredient as a person's template
    form["names"]["034CDF:Skyrim.esm"] = "Proving Bowl"                   # not the name the game shows
    bad = baseindex.form_faults(form, idx)
    assert any("0F8E9C:Skyrim.esm is in no plugin" in b for b in bad)
    assert any("is a INGR, not one of ['NPC_']" in b for b in bad)
    assert any("the game names it 'Salt Pile'" in b for b in bad)


def test_a_station_door_must_be_the_place_s_door_as_it_stands(tmp_path, monkeypatch):
    """A form naming a door the place stands agrees with the place's row for it: its spot and its lock."""
    form = _form("pg07")
    door = next(r for r in form["refs"] if r["id"].endswith("hall-door"))
    assert stations.existing_faults() == []
    door["at"] = {**door["at"], "x": door["at"]["x"] + 2800.0, "z": 0.0}
    door["lock"] = {"level": "key"}
    (tmp_path / "pg07.json").write_text(json.dumps(form))
    monkeypatch.setattr(stations, "FORMS", tmp_path)
    bad = stations.existing_faults()
    assert any("stands at" in b for b in bad) and any("has lock {'level': 'key'}" in b for b in bad)


def test_a_check_over_no_quest_fails(tmp_path):
    """Pointed at a directory with no form (the wrong place), the check fails rather than passing on nothing."""
    assert proven.main([str(tmp_path)]) == 1
