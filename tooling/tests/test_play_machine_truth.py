"""What the play machine holds: the update's own record wins over a still's stamp of the same game files (2026-12-09:
the walk record read 498ced06d and the board 474fe1ed6 while the update had copied a0ee843d1: the same game files were
checked at many commits, and the first seal matched won)."""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import projection as P  # noqa: E402


def _world(tmp_path, monkeypatch, upd: dict):
    stills, seals = tmp_path / "stills", tmp_path / "seals"
    stills.mkdir()
    (stills / "100-a.json").write_text(json.dumps({"stamp": {"plugin": "96ae22bf55773a63ffff"}}))
    for build, commit in (("b1", "later"), ("b2", "earlier")):
        (seals / build).mkdir(parents=True)
        (seals / build / "verdicts.json").write_text(json.dumps({"commit": commit, "game_files": "96ae22bf55773a63"}))
    monkeypatch.setattr(P, "_commit_time", lambda c, repo=P.ROOT: {"later": 300.0, "earlier": 200.0, "copied": 100.0}.get(c))
    rec = tmp_path / "play-machine.json"
    rec.write_text(json.dumps(upd))
    os.utime(stills / "100-a.json", (time.time(), time.time()))   # the still taken after the update
    return dict(record=rec, stills=stills, seals=seals, deploys=tmp_path / "none.jsonl")


def test_the_update_wins_over_a_still_of_the_files_it_copied(tmp_path, monkeypatch):
    kw = _world(tmp_path, monkeypatch, {"commit": "copied", "build": "gone", "game_files": "96ae22bf55773a63",
                                        "at": "2026-12-09T17:25:38Z"})
    assert P.play_machine(**kw)["commit"] == "copied"


def test_a_stamp_says_at_least_the_earliest_commit_of_its_game_files(tmp_path, monkeypatch):
    kw = _world(tmp_path, monkeypatch, {"commit": "copied", "build": "x", "game_files": "0000aaaa00000000",
                                        "at": "2026-12-09T17:25:38Z"})
    st = P.stamped_build(kw["stills"], kw["seals"])
    assert st["commit"] == "earlier" and st["builds"] == ["b1", "b2"]
    assert P.play_machine(**kw)["commit"] == "earlier"   # other game files than the update's: the still is newer


def test_walklist_sets_the_open_records_machine_by_the_tool(tmp_path, monkeypatch):
    from tools.ingame import walklist as W
    from tools.ingame import walkrecord as R
    monkeypatch.setattr(R, "read", lambda home=None: {"machine": "498ced06d", "steps": [], "events": []})
    wrote = []
    monkeypatch.setattr(R, "write", lambda rec, home=None: wrote.append(rec))
    fake = type("P", (), {"play_machine": staticmethod(lambda: {"commit": "a0ee843d1", "at": 1.0})})
    assert W.machine_of_record(fake) == ("498ced06d", "a0ee843d1")
    assert wrote[0]["machine"] == "a0ee843d1" and wrote[0]["events"][-1]["kind"] == "machine"
