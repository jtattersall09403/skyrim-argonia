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


def test_a_discarded_session_owes_nothing(tmp_path):
    w = _session(tmp_path, {})
    assert W.owed(w, tmp_path) == ["quest-MN01"]
    (tmp_path / w / "log.jsonl").write_text(json.dumps({"kind": "discard", "why": "raw gone", "owed": ["quest-MN01"]}) + "\n")
    assert W.owed(w, tmp_path) == []
    assert W.discarded(w, tmp_path) == "raw gone"
