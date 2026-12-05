"""walkfilm: the cut list, caption timing and size fit, and one real cut of a tiny synthetic recording."""
import json
import shutil
import subprocess

import pytest

from tools.ingame import walkfilm as wf


def ev(kind, t, **k):
    return {"kind": kind, "t": 1000.0 + t, **k}


def test_caption_reading_time():
    assert wf.caption_secs("short") == 3.0
    assert wf.caption_secs("x" * 70) == 5.0


def test_shots_drop_idle_and_never_reuse_footage():
    long = "The door opens onto the street and the arrival faces the market, as the plan says."
    evs = [ev("move", 10), ev("note", 11, text=long), ev("note", 12, text="Fine."), ev("move", 200)]
    sh = wf.shots(evs, 1000.0, 300.0)
    assert [s["caption"] for s in sh] == [None, long, "Fine.", None]
    for p, q in zip(sh, sh[1:]):
        assert q["a"] >= p["b"] - 1e-6            # footage runs forward only
    assert sh[1]["b"] - sh[1]["a"] == pytest.approx(wf.caption_secs(long))
    assert sh[2]["b"] - sh[2]["a"] == 3.0          # its whole reading time though it came a second after the first
    assert sum(s["b"] - s["a"] for s in sh) < 25   # the 180 s idle gap is gone


def test_moves_together_are_one_shot_and_end_is_clipped():
    sh = wf.shots([ev("move", 1), ev("move", 3), ev("note", 59, text="Last look.")], 1000.0, 60.0)
    assert sh[0] == {"a": 1.0, "b": 7.0, "caption": None}
    assert sh[-1]["b"] == 60.0 and sh[-1]["b"] - sh[-1]["a"] == 3.0


def test_fit_keeps_the_first_part_of_a_long_walk():
    sh = [{"a": i * 10.0, "b": i * 10.0 + 5, "caption": "x"} for i in range(100)]   # 500 s
    keep, kbps = wf.fit(sh, 28)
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
                    "-c:v", "libx264", "-preset", "ultrafast", str(d / "raw.mkv")], check=True)
    evs = [{"kind": "start", "t": 999.0}, ev("move", 2, label="gate"), ev("note", 5, text="Checking the gate."),
           ev("note", 30, text="The hall is lit and the door works."), {"kind": "start", "t": 0, "t_video": 1000.0}]
    (d / "log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in evs))
    out = wf.cut("w1", target_mib=2)
    secs = wf.probe_secs(out)
    meta = json.loads((d / "film.json").read_text())
    assert secs == pytest.approx(meta["secs"], abs=0.3) and 9 < secs < 12
    assert out.stat().st_size <= 2 * 2 ** 20
    assert out.read_bytes()[:64].find(b"moov") > 0 or b"moov" in out.read_bytes()[:4096]   # faststart


def test_status_reads_size_and_length_in_one_call(monkeypatch):
    calls = []

    def run(cmd, **k):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="12582912 125 True\r\n")
    monkeypatch.setattr(wf.subprocess, "run", run)
    assert wf.remote_status("w1") == "walkfilm: w1 12.0 MiB, 2m05s, recorder running"
    assert len(calls) == 1
