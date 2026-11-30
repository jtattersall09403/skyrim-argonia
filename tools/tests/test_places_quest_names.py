"""Every quest thing at a place is named in plain words with what it is for (tools/places/quest_spots.py plain,
about): never an id alone."""
from __future__ import annotations

from pathlib import Path

import pytest

from tools.places import quest_spots as Q

REPO = Path(__file__).resolve().parents[2]


def test_a_thing_named_only_in_the_records_things_takes_that_name():
    q = {"code": "MN03", "title": "The First Dream",
         "things": [{"id": "thing.mn.unbound-note", "name": "Note to the Sap-Takers"}],
         "stages": [{"id": 50, "objectives": [{"target": "thing.mn.unbound-note",
                                               "objectiveText": "Take the note from the reed hide"}]}]}
    r = {"ref": "thing.mn.unbound-note", "kind": "thing"}
    name, role, stages = Q.plain(q, r)
    assert name == "Note to the Sap-Takers" and stages == [{"stage": 50, "text": "Take the note from the reed hide"}]
    s = Q.about(name, r, q, {"need": "on a crate at the hide"}, role, stages)
    assert s == ("Note to the Sap-Takers, MN03 The First Dream: on a crate at the hide; used at stage 50: "
                 "Take the note from the reed hide")


def test_a_hostile_person_says_so_and_a_nameless_ref_is_words():
    q = {"code": "MN01", "title": "No Name on the Work Roll"}
    name, _, _ = Q.plain(q, {"ref": "npc.mn01.mudcrab-1"})
    assert name == "Mudcrab 1"
    assert Q.about("Unbound Sap-Taker", {"hostile": True}, {"code": "MN03", "title": "The First Dream"},
                   {"need": "at the reed hide"}, "Unbound sap-taker", []) == \
        "Unbound Sap-Taker (hostile), MN03 The First Dream: at the reed hide"


def test_teel_fen_weir_names_every_quest_thing():
    if not (REPO / "newworld/places/outpost-m6-m66/quests.jsonl").exists():
        pytest.skip("Teel-Fen Weir is not drafted here")
    items = Q.payload("outpost-m6-m66", url="")["items"]
    assert items and all("." not in it["name"] or " " in it["name"] for it in items)
    note = next(it for it in items if it["ref"] == "thing.mn.unbound-note")
    assert note["name"] == "Note to the Sap-Takers" and "stage 50" in note["about"]
    taker = next(it for it in items if it["ref"] == "npc.mn03.sap-taker-1")
    assert taker["about"].startswith("Unbound Sap-Taker (hostile), MN03 The First Dream")
