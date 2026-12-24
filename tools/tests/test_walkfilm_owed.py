"""Every place and quest a session filmed on purpose has a film from it (owner, chat 2026-12-12: "one film on the
artifact per place and per quest, always the most recent"); the raw recording stays until then."""
import json

import pytest

from tools.ingame import walkfilm as W


def _session(tmp_path, index):
    d = tmp_path / "session-20261212-0514"
    d.mkdir()
    (d / W.CUT_DONE).write_text("x")
    (d / "raw.mkv").write_bytes(b"r")
    (d / "chapters.json").write_text(json.dumps([{"subject": "quest-MN01", "hand": True},
                                                 {"subject": "m13", "hand": False}]))
    (tmp_path / "index.json").write_text(json.dumps(index))
    return d.name


def test_owed_lists_a_quest_filmed_with_no_film_from_the_session(tmp_path):
    w = _session(tmp_path, {"quest-MN01": {"walk": "session-20261207-1301--quest-MN01"}})
    assert W.owed(w, tmp_path) == ["quest-MN01"]
    (tmp_path / "index.json").write_text(json.dumps({"quest-MN01": {"walk": f"{w}--quest-MN01"}}))
    assert W.owed(w, tmp_path) == []


def test_inspected_keeps_the_raw_while_a_film_is_owed_unless_discarded(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    w = _session(tmp_path, {})
    with pytest.raises(SystemExit, match="quest-MN01"):
        W.inspected(w, tmp_path)
    assert (tmp_path / w / "raw.mkv").exists()
    W.inspected(w, tmp_path, discard="test")
    assert not (tmp_path / w / "raw.mkv").exists()
    assert '"discard"' in W.log_path(w).read_text()


def _uncut(tmp_path, *events):
    w = _session(tmp_path, {})
    for f in (W.CUT_DONE, "chapters.json"):
        (tmp_path / w / f).unlink()
    (tmp_path / w / "log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    return w


def test_a_session_with_nothing_to_cut_is_discarded_by_its_reason(tmp_path, monkeypatch):
    """A crashed session, menu only: the cut refuses it for want of a chapter, so it could never be cleared."""
    monkeypatch.setattr(W, "FILMS", tmp_path)
    monkeypatch.setattr(W, "STILLS", tmp_path / "none")
    w = _uncut(tmp_path, {"t": 5.0, "kind": "start", "session": True}, {"t": 6.0, "kind": "move", "label": "menu"})
    with pytest.raises(SystemExit, match="not cut yet"):
        W.inspected(w, tmp_path)
    W.inspected(w, tmp_path, discard="the game crashed at the menu")
    assert not (tmp_path / w / "raw.mkv").exists() and W.owed(w, tmp_path) == []


def test_an_uncut_session_that_was_somewhere_is_never_discarded(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    monkeypatch.setattr(W, "STILLS", tmp_path / "none")
    w = _uncut(tmp_path, {"t": 5.0, "kind": "start"}, {"t": 6.0, "kind": "mark", "place": "gideon"})
    with pytest.raises(SystemExit, match="was at gideon"):
        W.inspected(w, tmp_path, discard="tired of it")
    assert (tmp_path / w / "raw.mkv").exists()


def test_a_cards_place_walked_with_no_mark_is_said():
    t = 1798064000.0          # 2026-12-23T22:13:20Z
    rec = {"started": "2026-12-23T22:00:00Z", "steps": [{"card": "fault:gideon:F1", "place": "gideon"},
           {"card": "place:giovesse", "place": "giovesse"}, {"card": "quest:MN01", "place": "m13", "quest": "MN01"}]}
    chs = [{"subject": "gideon", "place": "gideon", "hand": True}, {"subject": "giovesse", "place": "giovesse", "hand": False}]
    assert W.unmarked(chs, (t, t + 60), rec) == {"giovesse": ["place:giovesse"]}
    assert W.unmarked(chs, (t - 9000, t - 8000), rec) == {} and W.unmarked(chs, (t, t + 60), None) == {}


def test_a_discarded_session_owes_nothing(tmp_path):
    w = _session(tmp_path, {})
    assert W.owed(w, tmp_path) == ["quest-MN01"]
    (tmp_path / w / "log.jsonl").write_text(json.dumps({"kind": "discard", "why": "raw gone", "owed": ["quest-MN01"]}) + "\n")
    assert W.owed(w, tmp_path) == []
    assert W.discarded(w, tmp_path) == "raw gone"
