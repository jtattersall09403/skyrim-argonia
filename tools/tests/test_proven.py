"""The proven set and its check (tools/questform/proven.py), the tally and the stations' cover."""
import json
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
    doc = {"shapes": {}}
    bad = proven.faults(_form(), doc)
    assert bad and all("walk it in the quest" in b for b in bad)
    assert any("trigger.take:thing@outside is not proven: walk it in the quest, or station pg03" in b for b in bad)


import struct

import pytest


def _esp(recs: list[tuple[str, str, bytes]]) -> bytes:
    """A plugin of (type, editor id, more data) records in one group, as the game lays them out."""
    body = b""
    for i, (typ, ed, more) in enumerate(recs):
        e = ed.encode() + b"\0"
        data = b"EDID" + struct.pack("<H", len(e)) + e + more
        body += typ.encode() + struct.pack("<IIIII", len(data), 0, 0x800 + i, 0, 0) + data
    return b"TES4" + struct.pack("<IIIII", 0, 0, 0, 0, 0) + b"GRUP" + struct.pack("<I4siI4s", 24 + len(body), b"QUST", 0, 0, b"\0" * 4) + body


@pytest.fixture(autouse=True)
def state(tmp_path, monkeypatch):
    """The machine state (proof plugins, station keys) and the builder and scripts of a repo of the test's own."""
    st = tmp_path / "state"
    (st / "proof").mkdir(parents=True)
    monkeypatch.setenv("ARGONIA_STATE", str(st))
    repo = tmp_path / "repo"
    (repo / "tools/ArgoniaPlugin").mkdir(parents=True)
    (repo / "papyrus").mkdir()
    (repo / "tools/ArgoniaPlugin/QuestForm.cs").write_text("builder 1")
    (repo / "papyrus/ARG_LineEffects.psc").write_text("line 1")
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("alias 1")
    esp = st / "proof/ArgoniaProvingGround-aaaaaaaaaaaa.esp"
    esp.write_bytes(_esp(_recs()))
    (st / "proof/staged.json").write_text(json.dumps({"esp": str(esp)}))
    return st, repo, esp


def _recs(pg03=b"chest 1"):
    return [("QUST", "ARG_PG_PG01", b"VMADARG_LineEffects"), ("QUST", "ARG_PG_PG03", b"VMADARG_AliasEffects"),
            ("CONT", "ARG_R_thing_pg03_chest_Cont", pg03), ("QUST", "ARG_PG_PG11A", b"x"),
            ("QUST", "ARG_PG_PG18", b"VMADARG_LineEffects"), ("QUST", "ARG_PG_PG20", b"VMADARG_LineEffects")]


def _proven(doc, shape, repo):
    r = doc["shapes"][shape]
    return r["hash"] == proven.current_key(r["station"], repo)


def test_a_builder_change_with_the_same_output_stales_nothing(state):
    st, repo, esp = state
    proven.note_build(esp, ["pg01", "pg03"], repo)
    doc = {"shapes": {}}
    proven.record_hand("pg01", "stills 1", doc, repo)
    s = stations_first("pg01")
    assert _proven(doc, s, repo) and doc["shapes"][s]["esp_sha"]
    (repo / "tools/ArgoniaPlugin/QuestForm.cs").write_text("builder 2")
    assert not _proven(doc, s, repo)                  # not built on this builder yet: not proven
    proven.note_build(esp, ["pg01", "pg03"], repo)    # built again: the same records
    assert _proven(doc, s, repo)


def test_a_change_to_one_stations_output_stales_that_station_only(state):
    st, repo, esp = state
    proven.note_build(esp, ["pg01", "pg03"], repo)
    doc = {"shapes": {}}
    proven.record_hand("pg01", "stills 1", doc, repo)
    proven.record_hand("pg03", "stills 3", doc, repo)
    new = st / "new.esp"
    new.write_bytes(_esp(_recs(pg03=b"chest 2")))
    (repo / "tools/ArgoniaPlugin/QuestForm.cs").write_text("builder 2")
    proven.note_build(new, ["pg01", "pg03"], repo)
    assert _proven(doc, stations_first("pg01"), repo) and not _proven(doc, stations_first("pg03"), repo)


def test_a_script_change_stales_only_the_stations_attaching_it(state):
    st, repo, esp = state
    proven.note_build(esp, ["pg01", "pg03"], repo)
    doc = {"shapes": {}}
    proven.record_hand("pg01", "stills 1", doc, repo)
    proven.record_hand("pg03", "stills 3", doc, repo)
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("alias 2")
    assert _proven(doc, stations_first("pg01"), repo) and not _proven(doc, stations_first("pg03"), repo)


def test_an_old_proof_is_rekeyed_only_from_the_kept_file_it_was_walked_on(state):
    st, repo, esp = state
    proven.note_build(esp, ["pg01"], repo)
    s = stations_first("pg01")
    doc = {"shapes": {s: {"hash": "old", "station": "pg01", "log": "hand: plugin aaaaaaaaaaaa, stills"},
                                       "x": {"hash": "old", "station": "pg01", "log": "hand: plugin bbbbbbbbbbbb"}}}
    assert proven.rekey(doc, st / "proof", repo) == [s]
    assert _proven(doc, s, repo) and doc["shapes"]["x"]["hash"] == "old"


def test_a_builder_change_not_yet_rebuilt_is_told_apart_from_a_changed_station(state):
    st, repo, esp = state
    proven.note_build(esp, ["pg18"], repo)
    doc = {"shapes": {}}
    proven.record_hand("pg18", "stills 1 2", doc, repo)
    (repo / "tools/ArgoniaPlugin/QuestForm.cs").write_text("builder 2")   # not rebuilt since
    lines = proven.records_report(doc, ["MN01"], repo)
    assert "more as last built" in lines[0]
    assert any(ln.strip().startswith("as built   result.character_menu") for ln in lines)
    (repo / "papyrus/ARG_LineEffects.psc").write_text("line 2")           # a script the station attaches changed
    lines = proven.records_report(doc, ["MN01"], repo)
    assert "more as last built" not in lines[0]
    assert any("changed since proven result.character_menu" in " ".join(ln.split()) for ln in lines)


def stations_first(station):
    return next(x for x in stations.STATIONS if x["id"] == station)["covers"][0]


def test_a_failed_walk_proves_nothing(tmp_path):
    doc = {"shapes": {}}
    log = tmp_path / "ArgoniaProof-pg05-x.log"
    log.write_text("pg05 FAIL Step 2 (open her chest): objective 20 should be shown, but it is hidden.\n")
    assert proven.record([log], doc) == []
    assert doc == {"shapes": {}}
    log.write_text("pg11a PASS pg11a\n")
    assert proven.record([log], doc) == ["pg11"]
    assert "trigger.quest_stage" in doc["shapes"]


def test_a_log_never_proves_a_station_with_steps_judged_by_eye(tmp_path):
    assert proven.eye_steps("pg42") and not proven.eye_steps("pg11")
    doc = {"shapes": {}}
    log = tmp_path / "ArgoniaProof-pg42-x.log"
    log.write_text("pg42 PASS pg42\n")  # an older recorder said PASS over steps it could not read
    assert proven.record([log], doc) == [] and doc["shapes"] == {}


def test_no_station_step_only_restates_what_it_waits_on():
    for f in stations.EXPECT.glob("*.txt"):
        step = None
        for ln in f.read_text().splitlines() + ["step end"]:
            if ln.startswith("step "):
                assert step is None or not step[1] or set(step[1]) - set(step[0]), f"{f.name}: {ln}"
                step = ([], [])
            elif ln.startswith(("when ", "expect ")) and step is not None:
                step[ln.startswith("expect ")].append(ln.split(" ", 1)[1])


def test_a_hand_pass_names_its_evidence(tmp_path):
    doc = {"shapes": {}}
    covers = proven.record_hand("pg20", "film 2026-12-05-proving-ground, stills 2101 2102", doc)
    assert "trigger.arrive:marker@outside" in covers
    assert doc["shapes"]["trigger.arrive:marker@outside"]["log"].startswith("hand: film")
    import pytest
    with pytest.raises(SystemExit):
        proven.record_hand("pg20", " ", doc)


def test_the_main_quest_records_are_read_and_their_stations_named(state):
    proven.note_build(state[2], ["pg18"])
    by = proven.record_shapes(["MN01"])
    assert list(by) == ["MN01"] and "result.character_menu" in by["MN01"]
    doc = {"shapes": {}}
    lines = proven.records_report(doc, ["MN01"])
    assert lines[0].startswith("MN01: 0 of ")
    assert any("result.character_menu: walk pg18" in ln for ln in lines)
    proven.record_hand("pg18", "stills 1 2", doc)
    assert any(ln.strip() == "proven     result.character_menu (pg18)" for ln in proven.records_report(doc, ["MN01"]))


def test_main_reports_and_never_refuses_a_quest_for_an_unwalked_station(tmp_path, monkeypatch):
    p = tmp_path / "proven.json"
    p.write_text(json.dumps({"shapes": {}}))
    monkeypatch.setattr(proven, "PROVEN", p)
    assert proven.main([str(FORMS / "pg03.json")]) == 0


def test_a_quest_walk_proves_its_shapes_and_the_check_stops_listing_them(tmp_path):
    form = json.loads((FORMS / "pg03.json").read_text())
    doc = {"shapes": {}}
    assert proven.faults(form, doc)
    got = proven.record_quest_walk(form, "walk sheet 2026-12-07", doc)
    assert got and not proven.faults(form, doc)
    with pytest.raises(SystemExit, match="evidence"):
        proven.record_quest_walk(form, " ", doc)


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


def test_a_quest_places_no_draugr_and_no_skeleton_with_nordic_arms():
    from tools.questform import baseindex
    idx = {"01": {}, "02D1DE:Skyrim.esm": {"sig": "NPC_", "edid": "EncSkeleton01Melee1H", "name": "Skeleton"},
           "03B4AB:Skyrim.esm": {"sig": "NPC_", "edid": "EncDraugr01Melee1H", "name": "Draugr"}}

    def ref(key, **kw):
        return {"id": "npc.x", "placement": {"base": {"kind": "template_person", "id": key}}, **kw}
    faults = [baseindex.form_faults({"refs": [r]}, idx) for r in (
        ref("03B4AB:Skyrim.esm"), ref("02D1DE:Skyrim.esm"), ref("02D1DE:Skyrim.esm", outfit="none"))]
    assert "is a draugr" in faults[0][0] and "outfit: none" in faults[1][0] and faults[2] == []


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


def test_a_hand_pass_may_record_shape_by_shape(tmp_path):
    doc = {"shapes": {}}
    assert proven.record_hand("pg20", "still 2101", doc, only=["trigger.arrive:marker@outside"]) == [
        "trigger.arrive:marker@outside"]
    assert list(doc["shapes"]) == ["trigger.arrive:marker@outside"]
    import pytest
    with pytest.raises(SystemExit):
        proven.record_hand("pg20", "still 2101", doc, only=["no.such:shape"])


def test_a_mat_and_a_chest_read_the_same_in_the_proof_and_the_tally(monkeypatch):
    # one reading of what a thing is: a built ref on a load-order base by its record type, a record's thing by its kind
    from tools.questform.provingground import tally
    monkeypatch.setattr(proven, "_BASES", {"1:A.esm": {"sig": "FURN"}, "2:A.esm": {"sig": "CONT"}, "3:A.esm": {"sig": "ACTI"}})
    refs = proven._Refs({"refs": [{"id": f"t{i}", "kind": "thing", "placement": {"base": {"kind": "existing_base",
                                                                                            "id": f"{i}:A.esm"}}}
                                  for i in (1, 2, 3)]})
    assert [refs.kind(f"t{i}") for i in (1, 2, 3)] == ["thing", "container", "activator"]
    assert [tally.thing_kind(w) for w in ("furniture", "item", "container", "activator")] == \
        ["thing", "thing", "container", "activator"]


def _sub(sig: str, b: bytes) -> bytes:
    return sig.encode() + struct.pack("<H", len(b)) + b


def _by_diff(snam=b"a", data=b"1"):
    return [("QUST", "ARG_PG_PG01", _sub("VMAD", b"ARG_LineEffects")),
            ("CONT", "ARG_R_thing_pg03_chest_Cont", _sub("SNAM", snam) + _sub("DATA", data))]


def test_a_proof_is_rekeyed_by_diff_only_over_fields_a_walk_on_the_new_build_exercised(state):
    st, repo, esp = state
    esp.write_bytes(_esp(_by_diff()))
    doc = {"shapes": {}}
    proven.record_hand("pg01", "stills 1", doc, repo)
    proven.record_hand("pg03", "stills 3", doc, repo)
    new = st / "proof/ArgoniaProvingGround-bbbbbbbbbbbb.esp"
    new.write_bytes(_esp(_by_diff(snam=b"b")))
    assert proven.station_diff(esp.read_bytes(), new.read_bytes(), "pg03") == {"CONT.SNAM"}
    assert proven.station_diff(esp.read_bytes(), new.read_bytes(), "pg01") == set()
    got = dict((s, (f, v)) for s, f, v in proven.rekey_by_diff(doc, new, st / "proof", repo, write=False))
    assert got["pg03"][0] == ["CONT.SNAM"] and got["pg03"][1].startswith("walk: CONT.SNAM")
    assert got["pg01"] == ([], "rekeyed")                     # its records the same: carried over
    (st / "proof/latest.json").write_text(json.dumps({"esp": str(new)}))
    proven.note_exercised(doc, new, "pg01", ["CONT.SNAM"])  # a hand walk on the new build exercised the field
    proven.rekey_by_diff(doc, new, st / "proof", repo)
    s3 = stations_first("pg03")
    assert doc["shapes"][s3]["esp"] == new.name and doc["shapes"][s3]["rekeyed_from"] == esp.name
    assert doc["shapes"][s3]["log"] == "hand: stills 3"
    with pytest.raises(SystemExit):
        proven.note_exercised(doc, new, "pg01", ["factions"])


def test_a_field_no_walk_exercised_or_a_changed_script_sends_the_station_to_be_walked(state):
    st, repo, esp = state
    esp.write_bytes(_esp(_by_diff()))
    doc = {"shapes": {}}
    proven.record_hand("pg03", "stills 3", doc, repo)
    new = st / "proof/ArgoniaProvingGround-cccccccccccc.esp"
    new.write_bytes(_esp(_by_diff(snam=b"b", data=b"2")))
    proven.note_exercised(doc, new, "pg01", ["CONT.SNAM"])
    s3 = stations_first("pg03")
    before = dict(doc["shapes"][s3])
    [(st3, fields, v)] = proven.rekey_by_diff(doc, new, st / "proof", repo)
    assert fields == ["CONT.DATA", "CONT.SNAM"] and v.startswith("walk: CONT.DATA") and doc["shapes"][s3] == before
    new.write_bytes(_esp(_by_diff(snam=b"b")))
    doc["exercised"] = {}
    proven.note_exercised(doc, new, "pg01", ["CONT.SNAM"])
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("alias 2")
    esp.write_bytes(_esp(_by_diff() + [("QUST", "ARG_PG_PG03", _sub("VMAD", b"ARG_AliasEffects"))]))
    doc2 = {"shapes": {}}
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("alias 1")
    proven.record_hand("pg03", "stills 3", doc2, repo)
    (repo / "papyrus/ARG_AliasEffects.psc").write_text("alias 2")
    new.write_bytes(_esp(_by_diff(snam=b"b") + [("QUST", "ARG_PG_PG03", _sub("VMAD", b"ARG_AliasEffects"))]))
    doc2["exercised"] = {}
    proven.note_exercised(doc2, new, "pg01", ["CONT.SNAM"])
    [(_, _, v2)] = proven.rekey_by_diff(doc2, new, st / "proof", repo)
    assert v2 == "walk: its generic scripts changed since it was walked"


def test_a_persons_template_flags_are_told_apart_from_the_rest_of_its_acbs():
    a = bytearray(24)
    b = bytearray(a)
    b[18] = 0x10
    assert proven._part("NPC_", "ACBS", [bytes(a)], [bytes(b)]) == "NPC_.ACBS.template"
    b[8] = 5
    assert proven._part("NPC_", "ACBS", [bytes(a)], [bytes(b)]) == "NPC_.ACBS"


def test_a_hand_walk_with_fields_carries_the_other_stations_by_diff(monkeypatch, capsys):
    """Recording a hand walk with the fields it exercised runs the re-key by diff at once; nothing else is walked."""
    saved = []
    monkeypatch.setattr(proven, "load", lambda: {"shapes": {}})
    monkeypatch.setattr(proven, "save", lambda doc: saved.append(doc))
    monkeypatch.setattr(proven, "record_hand", lambda st, ev, doc, only=None: ["s1"])
    monkeypatch.setattr(proven, "note_exercised", lambda *a: None)
    monkeypatch.setattr(proven, "walked_plugin", lambda: Path("x.esp"))
    monkeypatch.setattr(proven, "rekey_by_diff", lambda doc, new: [
        ("pg01", [], "walked on it"), ("pg02", ["NPC_.SNAM"], "rekeyed"), ("pg03", [], "walk: DIAL changed")])
    assert proven.main(["--hand", "pg01", "--fields", "NPC_.SNAM", "walk 12-06"]) == 0
    out = capsys.readouterr().out
    assert "pg02: rekeyed (NPC_.SNAM)" in out and "pg03: walk: DIAL changed" in out
    assert "1 more station(s) carried by diff" in out and saved


def _esp_with_masters(masters: list[str], recs: list[tuple[str, str, bytes]]) -> bytes:
    head = b"".join(_sub("MAST", m.encode() + b"\0") for m in masters)
    plain = _esp(recs)
    return b"TES4" + struct.pack("<IIIII", len(head), 0, 0, 0, 0) + head + plain[24:]


def test_a_form_id_the_two_plugins_only_number_differently_is_no_difference():
    # a master added before another (the places' talk before the stations) moves its index: the same alias target
    old = _esp_with_masters(["Skyrim.esm", "A.esp", "B.esp"], [("QUST", "ARG_PG_PG16", _sub("ALFR", bytes([0x29, 0, 4, 2])))])
    new = _esp_with_masters(["Skyrim.esm", "B.esp", "A.esp"], [("QUST", "ARG_PG_PG16", _sub("ALFR", bytes([0x29, 0, 4, 1])))])
    assert proven.station_diff(old, new, "pg16") == set()
    other = _esp_with_masters(["Skyrim.esm", "B.esp", "A.esp"], [("QUST", "ARG_PG_PG16", _sub("ALFR", bytes([0x2A, 0, 4, 1])))])
    assert proven.station_diff(old, other, "pg16") == {"QUST.ALFR"}


def test_a_hand_pass_is_recorded_against_the_staged_plugin_never_a_later_partial_one(state):
    st, repo, esp = state
    # another lane's partial pg-test (one station) became the last green plugin after this one was staged
    part = st / "proof/ArgoniaProvingGround-bbbbbbbbbbbb.esp"
    part.write_bytes(_esp([("QUST", "ARG_PG_PG03", b"VMADARG_AliasEffects")]))
    (st / "proof/latest.json").write_text(json.dumps({"esp": str(part)}))
    doc = {"shapes": {}}
    proven.record_hand("pg01", "stills 1", doc, repo)
    assert {r["esp"] for r in doc["shapes"].values()} == {esp.name}
    # a plugin that does not hold the station is refused, whichever it is
    with pytest.raises(SystemExit, match="holds no records of pg01"):
        proven.record_hand("pg01", "stills 1", doc, repo, esp=part)


def _vmad(props):
    import struct
    def ws(s):
        return struct.pack("<H", len(s)) + s
    out = struct.pack("<hhH", 5, 2, 1) + ws(b"ARG_Info") + bytes([0]) + struct.pack("<H", len(props))
    for name, t, body in props:
        out += ws(name) + bytes([t, 1]) + body
    return out + b"\x02tail"


def test_a_vmad_that_drops_only_empty_arrays_is_the_same_and_any_other_change_is_not():
    import struct
    empty = (b"Items", 13, struct.pack("<I", 0))
    stage = (b"Stage", 3, struct.pack("<i", 20))
    old, new = _vmad([stage, empty]), _vmad([stage])
    assert proven._vmad_bare(old) == proven._vmad_bare(new)
    full = (b"Items", 13, struct.pack("<I", 1) + struct.pack("<i", 7))
    assert proven._vmad_bare(_vmad([stage, full])) != proven._vmad_bare(new)
    assert proven._vmad_bare(_vmad([(b"Stage", 3, struct.pack("<i", 30))])) != proven._vmad_bare(new)
    assert proven._vmad_bare(b"\x05") is None
