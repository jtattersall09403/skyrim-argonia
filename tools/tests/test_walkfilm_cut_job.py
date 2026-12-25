"""A session's films reach the page by themselves: the session of 2026-12-09 07:57 (two parts, 2.6 GB) was recorded and
fetched and never cut, so the page kept the films of 6-7 December."""
import json
from pathlib import Path

from tools.ingame import walkfilm as W


def _part(films: Path, name: str, raw=True, session=True):
    d = films / name
    d.mkdir(parents=True)
    (d / "log.jsonl").write_text(json.dumps({"t": 1, "kind": "start", "session": session}) + "\n")
    if raw:
        (d / "raw.mkv").write_bytes(b"x")


def test_a_fetched_session_never_cut_is_found_and_one_still_recording_is_not(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "CURRENT", tmp_path / "current")
    _part(tmp_path, "session-20261209-0757")
    _part(tmp_path, "session-20261209-0757b")
    _part(tmp_path, "session-20261209-1732", raw=False)
    (tmp_path / "current").write_text("session-20261209-1732")
    (tmp_path / "session-20261209-1732" / "seg").mkdir()
    assert W.uncut_sessions(tmp_path) == ["session-20261209-0757"]
    (tmp_path / "session-20261209-0757" / W.CUT_DONE).write_text("x")
    assert W.uncut_sessions(tmp_path) == []
    (tmp_path / "current").unlink()   # 17:32 stopped: its pieces are cut by the same path
    assert W.uncut_sessions(tmp_path) == ["session-20261209-1732"]


def test_the_cut_job_runs_under_job_guard_and_the_heavy_lock_and_publishes():
    got = []
    name = W.cut_job("session-20261209-1732", run=lambda cmd, **k: got.append(cmd))
    cmd = got[0]
    assert name == "film-cut-session-20261209-1732" and cmd[0].endswith("tooling/job_guard.sh") and cmd[1:3] == ["run", name]
    assert "tools.places.heavy_lock" in cmd and cmd[-3:] == ["cut", "session-20261209-1732", "--publish"]


def test_publishing_names_the_changed_films_and_marks_the_session_cut(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    _part(tmp_path, "session-x")
    ran = []
    monkeypatch.setattr(W.subprocess, "run", lambda cmd, **k: ran.append(cmd) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})())
    monkeypatch.setattr(W, "board_poke", lambda why: ran.append(why))
    monkeypatch.setattr(W, "frame_times", lambda f: ([k / 15 for k in range(600)], 15.0))
    woke = []
    outs = [tmp_path / "session-x--helstrom" / "film.mp4", tmp_path / "session-x--quest-mn04" / "film.mp4"]
    files = W.publish("session-x", outs, page=tmp_path / "page", wake=woke.append)
    assert files == [str(tmp_path / "page" / "film" / "helstrom.mp4"), str(tmp_path / "page" / "film" / "quest-mn04.mp4")]
    assert "--out" in ran[0] and "films changed: helstrom, quest-mn04" in ran
    assert "helstrom" in woke[0] and (tmp_path / "session-x" / W.CUT_DONE).exists()


def test_stop_of_a_session_starts_the_job_instead_of_cutting_in_the_walkers_turn():
    s = Path(W.__file__).read_text()
    stop = s[s.index('elif a.cmd == "stop":'):s.index('elif a.cmd == "index":')]
    assert "cut_job(base)" in stop and "cut_session(" not in stop
    start = s[s.index('if a.cmd == "start":'):s.index('elif a.cmd == "stop":')]
    assert "uncut_sessions()" in start


def test_contact_sheets_give_each_frame_its_film_time(tmp_path, monkeypatch):
    film = tmp_path / "film.mp4"
    film.write_bytes(b"x")
    def fake(cmd, check=True):
        out = Path(cmd[-1]).parent
        for n in (1, 2):
            (out / f"sheet-{n:02d}.jpg").write_bytes(b"j")
    # 40 s at 15 frames a second: the last picture is at 39.9 s, so there is no cell of 40 s
    monkeypatch.setattr(W, "frame_times", lambda f: ([k / 15 for k in range(600)], 15.0))
    got = W.sheets(film, every=4.0, run=fake)
    assert got[1]["times_s"] == [36.0]
    assert len(got) == 2 and got[0]["times_s"][:3] == [0.0, 4.0, 8.0] and got[1]["times_s"][0] == 36.0
    assert json.loads((tmp_path / "sheets" / "sheets.json").read_text()) == got



def test_the_walks_stop_keeps_the_game_logs_with_their_sizes_and_repeats(tmp_path, monkeypatch):
    import zipfile
    monkeypatch.setattr(W, "WALK_LOGS", tmp_path)
    def get(src, dst):
        with zipfile.ZipFile(dst, "w") as z:
            z.writestr("Papyrus.0.log", "error: x 0x1A2B\nerror: x 0x3C4D\nok\n")
            z.writestr("skse64.log", "loaded\n")
        return 0
    sent = []
    k = W.keep_logs("session-x", run=lambda c: sent.append(c) or "", get=get)
    s = json.loads((tmp_path / "session-x" / "summary.json").read_text())
    assert k["kept"] and s["Papyrus.0.log"]["repeats"] == [[2, "error: x #"]] and "skse64.log" in s
    assert "Papyrus.*.log" in sent[0] and "SKSE" in sent[0]
    assert not list((tmp_path / "session-x").glob("*.zip"))
    assert W.keep_logs("y", run=lambda c: "", get=lambda s, d: 1)["kept"] is False


def test_the_hand_plugin_has_an_off_switch_read_at_start():
    root = Path(W.__file__).resolve().parents[2]
    src = (root / "skse/ArgoniaHandState/src/main.cpp").read_text()
    load = src[src.index("SKSEPluginLoad"):]
    assert 'fs::exists(DIR / "hand-off", ec)) return true;' in load
    assert load.index("hand-off") < load.index("AddEventSink") < load.index("std::thread")


def test_pieces_go_once_raw_holds_them_and_raw_goes_when_the_session_is_read(tmp_path):
    d = tmp_path / "session-x"
    (d / "seg").mkdir(parents=True)
    (d / "seg" / "1.mkv").write_bytes(b"x" * 100)
    (d / "raw.mkv").write_bytes(b"x" * 50)
    assert not W.drop_pieces(d) and (d / "seg").is_dir()     # raw short of its pieces: they stay
    (d / "raw.mkv").write_bytes(b"x" * 100)
    assert W.drop_pieces(d) and not (d / "seg").exists()
    (tmp_path / "session-xb").mkdir()
    (tmp_path / "session-xb" / "raw.mkv").write_bytes(b"x")
    import pytest
    with pytest.raises(SystemExit):
        W.inspected("session-x", tmp_path)                    # not cut: nothing deleted
    (d / W.CUT_DONE).write_text("t")
    gone = W.inspected("session-x", tmp_path)
    assert set(gone) == {d / "raw.mkv", tmp_path / "session-xb" / "raw.mkv"} and (d / W.INSPECTED).exists()


def test_inspected_never_touches_the_part_recording_now(tmp_path):
    (tmp_path / "session-y").mkdir()
    (tmp_path / "session-y" / W.CUT_DONE).write_text("t")
    (tmp_path / "session-yb" / "seg").mkdir(parents=True)
    (tmp_path / "session-yb" / "seg" / "1.mkv").write_bytes(b"x")
    (tmp_path / "current").write_text("session-yb\n")
    assert W.inspected("session-y", tmp_path) == [] and (tmp_path / "session-yb" / "seg" / "1.mkv").exists()
