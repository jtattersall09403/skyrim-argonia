"""Cards put on the play machine after a session began join it (2026-12-09: the captive and door-depth asks were on
the machine but not in the 17:32 record, so `walklist begin` refused them)."""
from tools.ingame import walklist as W
from tools.ingame import walkrecord as R


def _card(cid):
    return {"card": cid, "kind": "ask", "place": "helstrom", "title": cid, "look": "", "stand": None, "fresh": False}


def test_resume_joins_the_cards_the_record_lacks_touching_nothing_judged(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "HOME", tmp_path)
    monkeypatch.setattr(W, "forms_dir", lambda: tmp_path)
    rec = R.new("s1", [_card("ask:a"), _card("ask:b")], tmp_path, "abc")
    rec["steps"][0].update(state="seen", stills=[12], words="right")
    R.write(rec)
    g = {"cards": [_card("ask:a"), _card("ask:b"), _card("ask:captive-and-regard")]}
    assert W.join(g) == ["ask:captive-and-regard"]
    got = R.read()
    assert [x["card"] for x in got["steps"]] == ["ask:a", "ask:b", "ask:captive-and-regard"]
    assert got["steps"][0]["state"] == "seen" and got["steps"][0]["stills"] == [12]   # nothing judged touched
    assert got["steps"][2]["state"] == "todo" and got["steps"][2]["n"] == 3
    assert W.join(g) == []   # joined once


def test_a_session_started_again_on_an_open_record_joins_instead_of_refusing(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "HOME", tmp_path)
    monkeypatch.setattr(W, "forms_dir", lambda: tmp_path)
    R.new("s1", [_card("ask:a")], tmp_path, "abc")
    fake = type("P", (), {"play_machine": staticmethod(lambda: {"commit": "abc"})})
    monkeypatch.setattr(W, "projection", lambda: fake)
    got = W.session(g={"cards": [_card("ask:a"), _card("ask:door")]})
    assert [x["card"] for x in got["steps"]] == ["ask:a", "ask:door"] and got["session"] == "s1"
