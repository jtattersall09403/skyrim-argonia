"""A new person of ours at a place whom an objective sends the player to talk with waits at her post at any hour over
the objective's stages (owner #128 item 75: MN05's Keel-Raa was not in the Boatmen's Lodge when the owner came)."""
from tools.questform import rules


def _form(waits=None, place="helstrom"):
    person = {"id": "p", "kind": "person", "enabled": True,
              "placement": {"base": {"kind": "template_person", "id": "103512:Skyrim.esm"},
                            "anchor": {"place": place, "rule": "navmesh"}}}
    if waits:
        person["waits"] = waits
    return {"quest": {"id": "quest.t"}, "stages": [{"number": n, "results": [], "ending": "none"} for n in (10, 20, 30)],
            "refs": [person], "triggers": [], "must_live": [],
            "lines": [{"id": "l", "speaker": "p", "first_stage": 20, "last_stage": 20, "conditions": [], "results": []}],
            "objectives": [{"number": 1, "shown_at": [20], "completed_at": [], "targets": ["p"]}]}


def test_a_sought_new_person_without_waits_is_refused():
    assert rules._sought(rules.Form(_form()))[0][0] == "sought-waits"


def test_waits_over_the_window_passes_and_the_proving_ground_is_exempt():
    assert rules._sought(rules.Form(_form({"from": 20, "to": 30, "at": "x"}))) == []
    assert rules._sought(rules.Form(_form(place="proving-ground"))) == []
