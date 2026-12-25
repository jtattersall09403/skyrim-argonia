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


def test_only_captioned_seconds_are_in_the_film_and_footage_never_reused():
    """2026-12-11: 279 s of a 402 s walk film carried no caption. A second with no caption is not in the film."""
    long = "The door opens onto the street and the arrival faces the market, as the plan says."
    evs = [ev("move", 10), ev("note", 11, text=long), ev("note", 12, text="Fine."), ev("move", 200)]
    sh = wf.shots(evs, 1000.0, 300.0)
    assert [s["caption"] for s in sh] == [long, "Fine."]
    for p, q in zip(sh, sh[1:]):
        assert q["a"] >= p["b"] - 1e-6            # footage runs forward only
    assert sh[0]["b"] - sh[0]["a"] == pytest.approx(wf.caption_secs(long))   # its reading time, though the next came a second after
    assert sh[1]["b"] == pytest.approx(12 + wf.SHOT_TAIL)                     # the last runs its tail
    assert all(s["caption"] for s in sh)


def test_a_shot_runs_from_its_caption_to_the_next_so_the_approach_is_in_it():
    """2026-12-11 walk 3: the cut kept 12 s after each caption and the walk to the thing, after a 4 to 5 s hold, fell
    outside it: every kept second a still view. A caption opens a shot that lasts until the walker's next caption."""
    evs = [ev("note", 5, text="The Feather Exchange. We go in by its door."), ev("move", 8, label="fe-a"),
           ev("move", 30, label="fe-b"), ev("note", 59, text="Inside the door.")]
    sh = wf.shots(evs, 1000.0, 120.0)
    assert sh[0]["a"] == pytest.approx(4.0) and sh[0]["b"] == pytest.approx(58.0)     # the approach is in it
    assert sh[-1]["b"] == pytest.approx(59 + wf.SHOT_TAIL)
    rep = wf.shot_report(sh, [(4.0, 58.0)])
    assert rep[0]["fail"] and not rep[0]["long"]          # it says an approach and nothing moved
    assert not wf.shot_report(sh, [])[0]["fail"]


def test_the_console_the_stills_show_is_cut_and_talk_is_not():
    evs = [ev("note", 0, text="Ishaxa at her counter."), ev("move", 10, label="talk"), ev("move-end", 14, label="talk"),
           ev("move", 15, label="cons"), ev("move-end", 16, label="cons"), ev("move", 20, label="close"),
           ev("move-end", 21, label="close"), ev("note", 30, text="Out.")]
    states = {"talk": {"menu": True}, "cons": {"menu": True, "console": True}, "close": {"menu": False}}
    assert wf.menu_spans(evs, state_of=lambda e: states.get(e["label"])) == [(1015.0, 1016.0 + wf.CONSOLE_SETTLE)]
    assert wf.menu_spans(evs, state_of=lambda e: states.get(e["label"]), talk=True)[0][0] == 1010.0


def test_each_console_move_is_cut_out_by_itself_to_a_settle_after_its_end():
    """The walker marked 57 spans by hand on 2026-12-11 and console text still showed for 20 s: hand.sh says which
    moves open the console and when each ends, and the cut leaves them out with no mark."""
    evs = [ev("note", 0, text="Here."), ev("move", 10, label="mv", console=True), ev("move-end", 14, label="mv"),
           ev("move", 20, label="look", console=False), ev("move-end", 22, label="look")]
    assert wf.cut_outs(evs) == [(1010.0, 1014.0 + wf.CONSOLE_SETTLE)]
    sh = wf.drop_spans([{"a": 8.0, "b": 18.0, "caption": "c"}], [(a - 1000.0, b - 1000.0) for a, b in wf.cut_outs(evs)])
    assert sh == [{"a": 8.0, "b": 10.0, "caption": "c"}, {"a": 15.5, "b": 18.0, "caption": "c"}]
    s = (wf.Path(wf.__file__).with_name("hand.sh")).read_text()
    assert '"console": %s' in s and '"kind": "move-end"' in s and "-Console" in s


def test_the_cut_says_its_numbers_and_files_them():
    evs = [ev("note", 0, text="Here."), ev("move", 10, label="mv", console=True), ev("move-end", 14, label="mv")]
    sh = wf.shots(evs, 1000.0, 100.0)
    n = wf.film_numbers(evs, 1000.0, 100.0, sh)
    assert n["captions"] == 1 and n["console_cut_outs"] == 1 and n["dropped_uncaptioned_s"] == pytest.approx(100 - n["kept_s"])
    src = wf.Path(wf.__file__).read_text()
    assert '"numbers": nums' in src and "dropped" in src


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
    assert secs == pytest.approx(meta["secs"], abs=0.3) and 0 < secs < 37   # each caption's shot to the next, its dead frames out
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


def test_freezes_are_read_and_cut_after_each_shots_reading_time():
    log = "[freezedetect] lavfi.freezedetect.freeze_start: 12.5\n[freezedetect] lavfi.freezedetect.freeze_end: 20\n" \
          "[freezedetect] lavfi.freezedetect.freeze_start: 30"
    still = wf.parse_freezes(log)
    assert still == [(12.5, 20.0), (30.0, float("inf"))]
    sh = [{"a": 10, "b": 22, "caption": None}, {"a": 25, "b": 33, "caption": "Reading."}, {"a": 29, "b": 35, "caption": None}]
    got = wf.drop_still(sh, still)
    assert [(s["a"], s["b"]) for s in got] == [(10, 12.9), (20, 22), (25, 30.4), (29, 31.0)]   # a caption keeps its reading time, then its dead frames go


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
    assert events == [("2026-12-05-ashgate", {"kind": "start", "place": "outpost-m13-m65",
                                              "cards": ["talk:outpost-m13-m65"]})]
    with pytest.raises(SystemExit, match="names no known place"):
        wf.main(["start", "outpost-m13-m65-2", "--place", "not-a-place"])


def test_parts_of_one_walk_are_kept_and_joined_in_order(tmp_path, monkeypatch):
    """helstrom-3 then helstrom-3b is one film of two parts; a new walk replaces it whole."""
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    for w in ("helstrom-3", "helstrom-3b", "helstrom-4"):
        (tmp_path / w).mkdir()
        (tmp_path / w / "film.mp4").write_bytes(b"f")
    assert not wf.is_part(None, "helstrom-3", [])
    idx = wf.record("helstrom", "helstrom-3", {"made": "1", "secs": 10, "shots": 2, "mib": 1.0, "sound": False}, tmp_path)
    old = idx["helstrom"]
    assert wf.is_part(old, "helstrom-3b", []) and not wf.is_part(old, "helstrom-4", [])
    assert wf.is_part(old, "x", [{"kind": "start", "continue": True}])
    idx = wf.record("helstrom", "helstrom-3b", {"made": "2", "secs": 5, "shots": 1, "mib": 0.5, "sound": False}, tmp_path, True)
    e = idx["helstrom"]
    assert [p["walk"] for p in e["parts"]] == ["helstrom-3", "helstrom-3b"] and e["file"] == "helstrom-3/joined.mp4"
    assert (e["secs"], e["shots"], e["made"]) == (15.0, 3, "2") and (tmp_path / "helstrom-3" / "film.mp4").exists()
    idx = wf.record("helstrom", "helstrom-3b", {"made": "3", "secs": 6, "shots": 1, "mib": 0.5, "sound": False}, tmp_path, True)
    assert [p["secs"] for p in idx["helstrom"]["parts"]] == [10, 6]      # a re-cut replaces only its part
    idx = wf.record("helstrom", "helstrom-4", {"made": "4", "secs": 1, "shots": 1, "mib": 0.1, "sound": False}, tmp_path)
    assert len(idx["helstrom"]["parts"]) == 1 and not (tmp_path / "helstrom-3" / "film.mp4").exists()


def test_a_quest_walk_is_filed_beside_the_place_films(tmp_path, monkeypatch):
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    ev = [{"kind": "start", "place": "ashgate", "quest": "mn01"}]
    assert wf.subject_of("mn01-1", ev) == "quest-mn01" and wf.subject_of("ashgate-2", []) == "ashgate"
    for w in ("mn01-1", "ashgate-2"):
        (tmp_path / w).mkdir()
        (tmp_path / w / "film.mp4").write_bytes(b"f")
    m = {"made": "1", "secs": 60, "shots": 2, "mib": 1.0, "sound": False}
    wf.record("ashgate", "ashgate-2", m, tmp_path)
    wf.record("quest-mn01", "mn01-1", m, tmp_path, quest="mn01", place="ashgate")
    monkeypatch.setattr(wf, "whole", lambda p: True)
    got = wf.copy_latest(tmp_path / "page", tmp_path)
    assert got["quest-mn01"]["quest"] == "mn01" and got["quest-mn01"]["starts_in"] == "ashgate"
    assert got["quest-mn01"]["file"] == "quest-mn01.mp4" and got["ashgate"]["quest"] is None
    assert (tmp_path / "page" / "quest-mn01.mp4").exists()


def test_start_files_a_quest_walk_under_its_quest(tmp_path, monkeypatch):
    q = tmp_path / "quest.jsonl"
    q.write_text(json.dumps({"id": "quest.mn.mn01", "code": "MN01", "title": "A Name for the Marsh",
                             "settlement": "place.x.ashgate"}) + "\n")
    monkeypatch.setattr(wf, "QUESTS", q)
    assert wf.quest_for_start("mn01") == "mn01" and wf.quest_title("mn01") == "A Name for the Marsh"
    with pytest.raises(SystemExit):
        wf.quest_for_start("nope")


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg")
def test_join_makes_one_film_of_the_parts(tmp_path):
    for w in ("a-1", "a-1b"):
        (tmp_path / w).mkdir()
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        "testsrc=s=160x90:d=1:r=15", "-pix_fmt", "yuv420p", str(tmp_path / w / "film.mp4")], check=True)
    idx = wf.record("a", "a-1", {"made": "1", "secs": 1, "shots": 1, "mib": 0.01, "sound": False}, tmp_path)
    idx = wf.record("a", "a-1b", {"made": "2", "secs": 1, "shots": 1, "mib": 0.01, "sound": False}, tmp_path, True)
    out = wf.join(tmp_path, idx["a"])
    assert 1.8 < wf.probe_secs(out) < 2.3 and not wf.has_audio(out)


def test_a_walk_with_no_caption_gets_no_subtitles_filter():
    shots = [{"a": 1.0, "b": 2.0, "caption": ""}]
    assert "subtitles" not in wf.graph(shots, False)
    assert "subtitles" in wf.graph([{"a": 1.0, "b": 2.0, "caption": "pg08"}], False)


def test_a_walk_passes_only_at_its_end_with_nothing_forced():
    from tools.ingame import walkfilm as W
    fault = {"kind": "fault", "text": "a sign floats", "blocking": False}
    block = {"kind": "fault", "text": "Sesk never speaks", "blocking": True}
    forced = {"kind": "forced", "line": "setstage ARG_MN04 20", "why": "Sesk never speaks", "state": "stage 20"}
    end = {"kind": "end"}
    ok, text = W.result([fault, block, forced, end])
    assert not ok and "1 forced" in text and "BLOCK  Sesk never speaks" in text
    assert not W.result([fault])[0]                       # the last stage not reached
    ok, text = W.result([fault, end])
    assert ok and text.endswith("stands") and "faults 1 (0 blocking)" in text


def test_a_turn_names_the_cards_it_checks(tmp_path, monkeypatch):
    """The cards a turn checks: given with --cards, or by themselves from the ledgers (a quest's card and the cured
    rows its walks found; a place's cured rows and its dialogue); `checking` adds more while the walk records."""
    places = tmp_path / "newworld" / "places"
    for p, rows in (("helstrom", [{"id": "F001", "state": "cured"}, {"id": "F002", "state": "open"},
                                  {"id": "F003", "state": "cured", "quest": "MN04"}]),
                    ("jal", [{"id": "F009", "state": "cured", "quest": "MN04"}])):
        (places / p).mkdir(parents=True)
        (places / p / "walk-faults.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert wf.turn_cards("helstrom", None, places) == ["talk:helstrom", "fault:helstrom:F001", "fault:helstrom:F003"]
    assert wf.turn_cards("helstrom", "mn04", places) == ["quest:MN04", "fault:helstrom:F003", "fault:jal:F009"]
    (places / "helstrom" / "place.json").write_text("{}")
    monkeypatch.setattr(wf, "REPO", tmp_path)
    monkeypatch.setattr(wf, "remote_start", lambda walk: None)
    monkeypatch.setattr(wf, "CURRENT", tmp_path / "current")
    events = []
    monkeypatch.setattr(wf, "append", lambda walk, ev: events.append((walk, ev)))
    monkeypatch.setattr(wf, "running", lambda: None)
    wf.main(["start", "helstrom-9", "--cards", "ask:local-map", "item:118.31"])
    assert events[-1][1]["cards"] == ["ask:local-map", "item:118.31"]
    monkeypatch.setattr(wf, "running", lambda: "helstrom-9")
    wf.main(["checking", "fault:helstrom:F001"])
    assert events[-1] == ("helstrom-9", {"kind": "checking", "cards": ["fault:helstrom:F001"]})


def test_a_span_marked_cut_out_leaves_the_film_and_its_captions(tmp_path, monkeypatch):
    """Owner, 2026-12-10: films are for him to watch and follow; no footage pressed against a trunk or a wall. The
    walker marks the span; the cut leaves it out and the captions stay in step with what is left."""
    events = [ev("note", 10, text="The gate."), ev("cut-out", 20, edge="start", why="camera in a trunk"),
              ev("move", 25, label="w"), ev("note", 30, text="Still in the trunk."), ev("cut-out", 60, edge="end"),
              ev("note", 70, text="The market.")]
    spans = [(a - 1000.0, b - 1000.0) for a, b in wf.cut_outs(events)]
    assert spans == [(20.0, 60.0)]
    sh = wf.drop_spans(wf.shots(events, 1000.0, 200.0), spans)
    assert [s["caption"] for s in sh] == ["The gate.", "The market."]
    assert all(s["b"] <= 20.0 or s["a"] >= 60.0 for s in sh)
    assert "Still in the trunk" not in wf.srt(sh)


def test_a_cut_out_span_holding_a_fault_is_refused_and_kept(tmp_path, monkeypatch):
    """A fault's own footage is never cut: the span is voided and stays in the film."""
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    monkeypatch.setattr(wf, "running", lambda: "w-1")
    monkeypatch.setattr(wf, "board_poke", lambda *a: None)
    assert wf.main(["cut-out", "start", "camera against a wall"]) == 0
    wf.append("w-1", {"kind": "judged", "card": "helstrom", "verdict": "reopen", "still": "s1"})
    with pytest.raises(SystemExit, match="never cut"):
        wf.main(["cut-out", "end"])
    assert wf.cut_outs(wf.walk_logs("w-1")) == []
    assert wf.main(["cut-out", "start", "a long console fix"]) == 0
    assert wf.main(["cut-out", "end"]) == 0
    assert len(wf.cut_outs(wf.walk_logs("w-1"))) == 1


def test_a_showcase_records_the_whole_screen_at_30_fps(monkeypatch):
    """Owner, 2026-12-10: "I need the showcase film to be high definition as well." The walk films' settings stay."""
    sent = []
    monkeypatch.setattr(wf.subprocess, "run", lambda cmd, **k: sent.append(cmd[-1]))
    wf.remote_start("show-1", showcase=True)
    wf.remote_start("walk-1")
    show, walk = sent
    assert "framerate=30" in show and "scale=-2:720" not in show and "-crf 18" in show and "160k" in show
    assert "framerate=15" in walk and "scale=-2:720" in walk and "-crf 26" in walk


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_showcase_is_cut_at_1080p_and_its_parts_join_into_the_film(tmp_path, monkeypatch):
    monkeypatch.setattr(wf, "FILMS", tmp_path)
    d = tmp_path / "show-1"; d.mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=8", "-f", "lavfi", "-i",
                    "sine=d=8", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(d / "raw.mkv")], check=True)
    evs = [ev("start", 0, showcase=True), *[ev("note", k, text="The heart of the town, its square and its Hist.")
                                             for k in range(1, 8, 2)], ev("start", 8, t_video=1000.0)]
    wf.log_path("show-1").write_text("".join(json.dumps(e) + "\n" for e in evs))
    monkeypatch.setattr(wf, "freezes", lambda raw: [])
    wf.cut("show-1")
    film = d / "film.mp4"
    got = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=height,r_frame_rate,profile", "-of", "csv=p=0", str(film)], capture_output=True, text=True).stdout
    assert "1080" in got and "30/1" in got and "High" in got
    man = json.loads((tmp_path / "showcase/show-1/film.json").read_text())
    assert man["whole"] == str(film) and man["codecs"].startswith('video/mp4; codecs="avc1.64')
    parts = wf.showcase_parts(film, tmp_path / "small", part_mib=film.stat().st_size / 2 ** 20 / 2.5)
    assert len(parts["parts"]) > 1
    joined = tmp_path / "joined.mp4"
    joined.write_bytes(b"".join((tmp_path / "small" / f).read_bytes() for f in [parts["init"], *parts["parts"]]))
    assert subprocess.run(["ffmpeg", "-v", "error", "-i", str(joined), "-f", "null", "-"]).returncode == 0
    assert abs(wf.probe_secs(joined) - wf.probe_secs(film)) < 0.2
    page = wf.copy_showcase(tmp_path / "out", tmp_path)
    assert page["init"] == "showcase/init.mp4" and (tmp_path / "out" / page["parts"][0]).exists()


def test_walklists_save_at_a_cards_begin_is_a_console_use_even_in_an_old_log():
    """walk-20261211: its three runs of console text were walklist's saves at each card's begin."""
    evs = [ev("move", 10, label="save-s_001"), ev("move", 17, label="save-s_001-closed"), ev("note", 25, text="Here.")]
    spans = wf.console_spans(evs)
    assert spans == [(1010.0, 1017.0 + wf.CLOSE_MOVE + wf.CONSOLE_SETTLE)]          # the note after it keeps its view


def test_a_check_is_kept_whole_or_left_out_whole_never_trimmed_inside():
    """Owner, 2026-12-11: "I would rather see fewer checks mostly whole rather than little bits of many checks." The
    cut kept shots from the first until the size ran out, so a check's opening caption stayed and its act was cut."""
    evs = [ev("note", 0, text="The Feather Exchange. We go in."), ev("note", 30, text="Ishaxa at her counter."),
           ev("move", 60, label="mv", console=True), ev("move-end", 64, label="mv"),
           ev("note", 70, text="The Xanmeer's door."), ev("note", 100, text="Meeja-Tsoi at her stand.")]
    sh = wf.shots(evs, 1000.0, 140.0)
    assert [s["check"] for s in sh] == ["0", "0", "1", "1"]      # a console move between captions: the next check
    keep, _ = wf.fit(sh, target_mib=75 * wf.MIN_KBPS / (8 * 1024 * 0.92))   # room for about 75 s at the lowest rate
    checks = {s["check"] for s in keep}
    assert checks and all(sum(1 for s in keep if s["check"] == c) == sum(1 for s in sh if s["check"] == c) for c in checks)
    assert wf.fit.dropped                                         # the other check is left out whole and said


def test_dead_frames_go_after_a_captions_reading_time():
    sh = [{"a": 0.0, "b": 60.0, "caption": "In by the door.", "check": "1"}]
    got = wf.drop_still(sh, [(10.0, 50.0)])
    assert sum(s["b"] - s["a"] for s in got) < 30 and got[0]["a"] == 0.0 and all(s["caption"] for s in got)
def test_captions_are_drawn_at_the_top_never_over_the_games_dialogue():
    """Owner, 2026-12-11: "need to make sure agents captions don't cover up dialogue at the bottom of the screen"."""
    g = wf.graph([{"a": 0.0, "b": 5.0, "caption": "Ishaxa at her counter."}], False)
    assert "Alignment=6" in g and "MarginV=18" not in g


def test_talk_on_screen_is_kept_and_a_look_is_held_but_staring_is_cut():
    """Owner, 2026-12-11: "I want the action and the movement and the dialogue, plus pauses with the view on visual
    things that need to be checked"; the walker thinking with the view sitting still is cut."""
    sh = [{"a": 0.0, "b": 60.0, "caption": "Ishaxa talks.", "check": "1"},
          {"a": 60.0, "b": 120.0, "caption": "The burner holds its fire.", "check": "1", "look": True},
          {"a": 120.0, "b": 180.0, "caption": "On to the door.", "check": "1"}]
    still = [(0.0, 180.0)]
    got = wf.drop_still(sh, still, talk=[(5.0, 25.0)])
    secs = lambda lo, hi: sum(max(0, min(hi, s["b"]) - max(lo, s["a"])) for s in got)
    assert secs(5, 25) == 20                                            # words on screen: kept whole
    assert secs(60, 120) == pytest.approx(wf.caption_secs("The burner holds its fire.") + wf.LOOK_HOLD, abs=0.5)
    assert secs(120, 180) < wf.caption_secs("On to the door.") + 1      # staring after the reading time: cut
    assert all(s["caption"] for s in got)


def test_menu_spans_cut_the_console_and_keep_talk():
    evs = [ev("move", 10, label="a"), ev("move-end", 12, label="a"), ev("move", 20, label="b"), ev("move-end", 22, label="b")]
    st = {"a": {"menu": True, "console": True}, "b": {"menu": True}}
    assert wf.menu_spans(evs, state_of=lambda e: st[e["label"]])[0][0] == 1010
    assert wf.menu_spans(evs, state_of=lambda e: st[e["label"]], talk=True)[0][0] == 1020


def test_a_note_said_in_a_console_moves_settle_opens_on_the_first_frame_after():
    """2026-12-25: a note said 0.08 s after a console move ended fell in its settle and went with its whole shot."""
    evs = [ev("move", 10, label="fair", console=True), ev("move-end", 20, label="fair"), ev("note", 20.1, text="The bridge."),
           ev("note", 40, text="Said as it is cut."), ev("cut-out", 39, edge="start"), ev("cut-out", 50, edge="end")]
    sh = wf.cut_shots(evs, 1000.0, wf.shots(evs, 1000.0, 100.0), [])
    assert [(s["a"], s["caption"]) for s in sh] == [(20 + wf.CONSOLE_SETTLE, "The bridge.")]
    assert [x.split("Z ")[1] for x in wf.unsaid(evs, sh)] == ["Said as it is cut."]


def test_a_mark_by_hand_stands_over_the_stills_until_the_next():
    """2026-12-25: Gideon's east bridge lies nearer Castle Giovesse's arrival than its own."""
    evs = [ev("mark", 1, place="gideon"), ev("mark", 5, place="giovesse", auto=True), ev("mark", 9, place="thorn")]
    chs = wf.chapters(evs)
    assert [c["subject"] for c in chs] == ["gideon", "thorn"]
    assert wf.filed_as_marked(evs, chs) == {"giovesse": ["gideon"]}


def test_captions_are_timed_by_the_pictures_a_shot_plays():
    times = [round(k / 15, 3) for k in range(900)]
    sh = wf.on_frames([{"a": 10.0, "b": 14.07, "caption": "one"}, {"a": 20.0, "b": 24.07, "caption": "two"}], times, 15.0)
    for s in sh:     # the pictures ffmpeg's `between` picks are the ones counted, none on an edge
        assert sum(s["a"] <= t <= s["b"] for t in times) == round(s["secs"] * 15)
    assert "--> 00:00:04,067" in wf.srt(sh) and "00:00:04,067 -->" in wf.srt(sh)
