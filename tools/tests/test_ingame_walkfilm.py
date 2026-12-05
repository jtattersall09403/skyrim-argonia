"""walkfilm: the cut list, caption timing and size fit, and one real cut of a tiny synthetic recording."""
import json
import shutil
import subprocess

import pytest

from tools.ingame import walkfilm as wf


def ev(kind, t, **k):
    return {"kind": kind, "t": 1000.0 + t, **k}


def test_caption_reading_time():
    assert wf.caption_secs("short") == wf.MIN_CAPTION
    assert wf.caption_secs("x" * 100) == 5.0


def test_shots_drop_idle_and_never_reuse_footage():
    long = "The door opens onto the street and the arrival faces the market, as the plan says."
    evs = [ev("move", 10), ev("note", 11, text=long), ev("note", 12, text="Fine."), ev("move", 200)]
    sh = wf.shots(evs, 1000.0, 300.0)
    assert [s["caption"] for s in sh] == [None, long, "Fine.", None]
    for p, q in zip(sh, sh[1:]):
        assert q["a"] >= p["b"] - 1e-6            # footage runs forward only
    assert sh[1]["b"] - sh[1]["a"] == pytest.approx(wf.caption_secs(long))
    assert sh[2]["b"] - sh[2]["a"] == wf.MIN_CAPTION          # its whole reading time though it came a second after the first
    assert sum(s["b"] - s["a"] for s in sh) < 25   # the 180 s idle gap is gone


def test_moves_together_are_one_shot_and_end_is_clipped():
    sh = wf.shots([ev("move", 1), ev("move", 3), ev("note", 59, text="Last look.")], 1000.0, 60.0)
    assert sh[0] == {"a": 1.0, "b": 6.0, "caption": None}
    assert sh[-1]["b"] == 60.0 and sh[-1]["b"] - sh[-1]["a"] == wf.MIN_CAPTION


def test_fit_keeps_the_first_part_of_a_long_walk():
    sh = [{"a": i * 10.0, "b": i * 10.0 + 5, "caption": "x"} for i in range(300)]   # 1500 s
    keep, kbps = wf.fit(sh, 8)
    assert kbps == wf.MIN_KBPS and 0 < len(keep) < 100
    assert sum(s["b"] - s["a"] for s in keep) * kbps <= 28 * 8 * 1024
    assert wf.fit(sh[:10], 28)[1] == wf.MAX_KBPS


def test_srt_times_follow_the_cut():
    s = wf.srt([{"a": 5, "b": 9, "caption": None}, {"a": 20, "b": 23.5, "caption": "Hello there."}])
    assert "00:00:04,000 --> 00:00:07,500\nHello there." in s


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="no ffmpeg")
def test_cut_a_synthetic_recording(tmp_path, monkeypatch):
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    d = tmp_path / "w1"
    d.mkdir()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=15:duration=40",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=40", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", str(d / "raw.mkv")], check=True)
    evs = [{"kind": "start", "t": 999.0}, ev("move", 2, label="gate"), ev("note", 5, text="Checking the gate."),
           ev("note", 30, text="The hall is lit and the door works."), {"kind": "start", "t": 0, "t_video": 1000.0}]
    (d / "log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in evs))
    out = wf.cut("w1", target_mib=2)
    secs = wf.probe_secs(out)
    meta = json.loads((d / "film.json").read_text())
    assert secs == pytest.approx(meta["secs"], abs=0.3) and 4.5 < secs < 9.5   # the test card barely moves: its move shot is cut as still
    assert meta["sound"] and wf.has_audio(out)                 # the sound is cut with the picture
    assert not (d / "film.part.mp4").exists()                  # written whole, then renamed
    assert json.loads((tmp_path / "index.json").read_text())["w1"]["walk"] == "w1"
    assert out.stat().st_size <= 2 * 2 ** 20
    assert out.read_bytes()[:64].find(b"moov") > 0 or b"moov" in out.read_bytes()[:4096]   # faststart


def test_status_reads_size_and_length_in_one_call(monkeypatch):
    calls = []

    def run(cmd, **k):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="12582912 125 True\r\nsound: Stereo Mix (Realtek)\r\n")
    monkeypatch.setattr(wf.subprocess, "run", run)
    assert wf.remote_status("w1") == ("walkfilm: w1 12.0 MiB, 2m05s, recorder running\n"
                                      "walkfilm: sound: Stereo Mix (Realtek)")
    assert len(calls) == 1
    assert wf.status_line("w1", "1 1 False\n").endswith("sound: unknown (the recorder wrote no word)")


def test_freezes_are_read_and_cut_from_moves_only():
    log = "[freezedetect] lavfi.freezedetect.freeze_start: 12.5\n[freezedetect] lavfi.freezedetect.freeze_end: 20\n" \
          "[freezedetect] lavfi.freezedetect.freeze_start: 30"
    still = wf.parse_freezes(log)
    assert still == [(12.5, 20.0), (30.0, float("inf"))]
    sh = [{"a": 10, "b": 22, "caption": None}, {"a": 25, "b": 33, "caption": "Reading."}, {"a": 29, "b": 35, "caption": None}]
    got = wf.drop_still(sh, still)
    assert [(s["a"], s["b"]) for s in got] == [(10, 12.9), (20, 22), (25, 33), (29, 30.4)]


def test_fit_takes_the_sound_out_of_the_budget():
    sh = [{"a": 0, "b": 100, "caption": "x"}]
    assert wf.fit(sh, 8, 48)[1] == wf.fit(sh, 8)[1] - 48
    assert "aselect" in wf.graph(sh, True) and "aselect" not in wf.graph(sh, False)


def test_a_place_keeps_only_its_latest_film(tmp_path, monkeypatch):
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    assert wf.place_of("jal-veesa-2", []) == "jal-veesa"
    assert wf.place_of("x", [{"kind": "start", "place": "helstrom"}]) == "helstrom"
    for w in ("jal-veesa-1", "jal-veesa-2"):
        (tmp_path / w).mkdir()
        (tmp_path / w / "film.mp4").write_bytes(b"f")
    wf.record("jal-veesa", "jal-veesa-1", {"made": "1"})
    idx = wf.record("jal-veesa", "jal-veesa-2", {"made": "2"})
    assert idx["jal-veesa"]["walk"] == "jal-veesa-2" and not (tmp_path / "jal-veesa-1" / "film.mp4").exists()
    out = tmp_path / "page"
    monkeypatch.setattr(wf, "whole", lambda p: False)          # still being written: not copied
    said = []
    assert wf.copy_latest(out, say=said.append) == {} and "no film" in said[0]
    monkeypatch.setattr(wf, "whole", lambda p: True)
    assert wf.copy_latest(out)["jal-veesa"]["file"] == "jal-veesa.mp4" and (out / "jal-veesa.mp4").exists()
    monkeypatch.setattr(wf, "whole", lambda p: False)          # a later broken film keeps the good copy
    assert "jal-veesa" in wf.copy_latest(out, say=said.append) and "keeps its last copy" in said[-1]


def test_start_files_the_walk_under_a_known_place(tmp_path, monkeypatch):
    """A walk that names no known place is refused at start; --place names the place the Atlas will show."""
    places = tmp_path / "newworld" / "places"
    (places / "outpost-m13-m65").mkdir(parents=True)
    (places / "outpost-m13-m65" / "place.json").write_text("{}")
    monkeypatch.setattr(wf, "REPO", tmp_path)
    monkeypatch.setattr(wf, "running", lambda: None)
    monkeypatch.setattr(wf, "remote_start", lambda walk: None)
    monkeypatch.setattr(wf, "CURRENT", tmp_path / "current")
    events = []
    monkeypatch.setattr(wf, "append", lambda walk, ev: events.append((walk, ev)))
    assert wf.known_places() == {"outpost-m13-m65"}
    with pytest.raises(SystemExit, match="names no known place"):
        wf.main(["start", "2026-12-05-ashgate"])
    assert events == []
    assert wf.main(["start", "2026-12-05-ashgate", "--place", "outpost-m13-m65"]) == 0
    assert events == [("2026-12-05-ashgate", {"kind": "start", "place": "outpost-m13-m65"})]
    with pytest.raises(SystemExit, match="names no known place"):
        wf.main(["start", "outpost-m13-m65-2", "--place", "not-a-place"])
