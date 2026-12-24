"""Sheets of minor places: the quick comparison of outlines is the province's own, and a fault is told."""
import json

from tools.newworld import outlines as O, place_sheets as S


def test_the_quick_comparison_is_the_slow_one(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "CACHE", tmp_path)
    lines = {"tower": "q0,4,30", "row": "g-10,8,6;g0,8,6;g10,8,6", "hill": "M0,40,12"}
    quick, slow = S.against("M0,38,13", lines), O.against(O.draw("M0,38,13"), lines)
    assert max(quick, key=quick.get) == "hill"
    assert all(abs(quick[i] - slow[i]) < 0.02 for i in lines)


def test_an_outline_that_cannot_be_drawn_stops_nobody(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(S, "CACHE", tmp_path)
    assert list(S.against("M0,38,13", {"bad": "q0", "hill": "M0,40,12"})) == ["hill"]
    assert "bad" in capsys.readouterr().out


def test_the_check_says_what_the_database_would_refuse_of_a_give(tmp_path, capsys):
    give = {"kind": "combat-foes", "detail": "three thieves over the rise", "setting": "nearby", "reward": "treasure"}
    f = tmp_path / "a.json"
    f.write_text(json.dumps({"places": [{"id": "outpost-m7-m77", "name": "X", "gives": [
        give, {"kind": "treasure", "detail": "their sack", "sharp": True}]}]}))
    assert S.check([str(f)])
    assert "bearing_deg" in capsys.readouterr().out


def test_a_sheet_changes_only_the_fields_it_has_and_stores_nothing_twice():
    rec = {"id": "p", "name": "P", "held_by": "the elders", "population": 9, "summary": "Old.", "lore_page": None}
    got = S.stand(rec, {"id": "p", "summary": "New.", "demographics": {"counts": {"ArgonianRace": 4}},
                        "influences": [{"role": "governs", "faction": "none", "what": "x"}]})
    assert got["summary"] == "New." and "population" not in got and got["held_by"] == "the elders"
    assert "held_by" not in S.stand(rec, {"influences": [{"role": "governs", "faction": "archwardens", "what": "its captain"}]})
