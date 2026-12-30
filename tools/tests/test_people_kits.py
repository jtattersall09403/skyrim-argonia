"""The page of the kits for every people: its publish calls stay inside one call's limits, only what changed is sent, and a
walk's files hold nothing that is not our own (issue 168)."""
import json
import os
import subprocess

import pytest

from tools.newworld.design_pages import people_kits as P


def test_the_calls_hold_every_changed_file_once_and_the_page_last(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "CALL_BYTES", 1000)
    (tmp_path / "x").mkdir()
    for n in range(5):
        (tmp_path / f"x/{n}.bin").write_bytes(bytes([n]) * 400)
    (tmp_path / "index.html").write_text("page")
    got = P.calls(tmp_path, {"x/0.bin": P.digest(tmp_path / "x/0.bin"), "x/old.bin": "gone"})
    sent = [f["as"] for c in got for f in c["files"]]
    assert sorted(sent) == ["index.html", *(f"x/{n}.bin" for n in range(1, 5))] and sent[-1] == "index.html"
    assert all(sum((tmp_path / f["as"]).stat().st_size for f in c["files"]) <= 1000 for c in got)
    assert [c["remove"] for c in got][-1] == ["x/old.bin"] and not any(c["remove"] for c in got[:-1])


def test_pictures_are_found_again_in_their_pack(tmp_path):
    for n in "ab":
        (tmp_path / f"{n}.jpg").write_bytes(b"\xff\xd8" + n.encode() * 9)
    rows = P.pack([tmp_path / "a.jpg", tmp_path / "b.jpg"], tmp_path / "p.bin")
    data = (tmp_path / "p.bin").read_bytes()
    assert [data[a:a + n] for a, n in rows] == [b"\xff\xd8" + b"a" * 9, b"\xff\xd8" + b"b" * 9]
    (tmp_path / "c.jpg").write_bytes(b"DDS ")
    with pytest.raises(SystemExit):
        P.pack([tmp_path / "c.jpg"], tmp_path / "q.bin")


def test_a_walk_with_a_sheet_that_is_not_ours_is_refused(tmp_path):
    say = lambda sheet: (tmp_path / "scene.json").write_text(json.dumps({"materials": [{"sheet": sheet}], "sheets": {}}))
    say("argonia\\xanmeer\\xanwall")
    assert P.ours(tmp_path) == []
    say("architecture\\whiterun\\wrwood01")
    assert P.ours(tmp_path) == ["architecture\\whiterun\\wrwood01"]
    say("explorer\\leaves")
    (tmp_path / "bucket01.nif").write_bytes(b"")
    assert P.ours(tmp_path) == ["bucket01.nif"]


def test_every_people_has_one_kit():
    who = {p["id"] for p in json.loads((P.ROOT / "newworld/sources/styles/identities.json").read_text())["peoples"]}
    named = [p for v in P.KITS.values() for p in v[2].split()]
    assert len(named) == len(set(named)) and set(named) == who


def test_the_sheets_of_a_scene_take_a_pictures_name(tmp_path):
    (tmp_path / "sheets.bin").write_bytes(b"RIFF....WEBP")
    (tmp_path / "scene.json").write_text('{"sheets": {"a": {"c": ["sheets.bin", 0, 12, "image/webp"]}}}')
    P.named(tmp_path)
    assert (tmp_path / "sheets.webp").exists() and '["sheets.webp", 0' in (tmp_path / "scene.json").read_text() and not (tmp_path / "sheets.bin").exists()


def _git(at, *words):
    subprocess.run(["git", "-C", str(at), "-c", "user.name=a", "-c", "user.email=a@b", *words], check=True, capture_output=True)


def test_a_place_has_its_latest_readings_score_and_a_verdict_alone_has_none(tmp_path):
    d = tmp_path / "docs/identities/red-clay/studies"
    (d / "close").mkdir(parents=True)
    _git(tmp_path, "init", "-q")
    rows = [{"of": ["hill"], "close": "close/hill.json"}, {"of": ["Burrow"], "close": "close/burrow.json"}, {"of": ["Burrow"], "close": "close/last room.json"},
            {"of": ["Hall - the school"], "close": "close/Hall - the school.json"}, {"of": ["Hall"], "close": "close/Hall.json"}, {"of": ["bath"], "verdict": "equal"}, {"of": ["gone"], "close": "close/hill.json"}]
    (d / "studies.json").write_text(json.dumps(rows))
    say = lambda name, whole, *squares: (d / "close" / name).write_text(json.dumps({"whole": {"score": whole}, "squares": [{"score": q} for q in squares]}))
    say("burrow.json", 70, 70)
    say("Hall - the school.json", 60, 60)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "1", "--date", "2026-12-30T10:00:00Z")
    say("hill.json", 95, 96, None, 97)
    say("last room.json", 90, 80, 91)
    say("Hall.json", 96, 96)
    _git(tmp_path, "add", "-A")
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=a", "-c", "user.email=a@b", "commit", "-qm", "2"], check=True, capture_output=True, env={**os.environ, "GIT_COMMITTER_DATE": "2036-12-30T11:00:00Z"})
    got = P.readings("red-clay", ["hill", "Burrow", "Hall", "bath"], tmp_path)
    assert {k: (v["score"], v["detail"], P.passes(v)) for k, v in got.items()} == {"hill": (95, 96, True), "Burrow": (90, 86, False), "Hall": (96, 96, False)}
    assert [o["score"] for o in got["Burrow"]["other"]] == [70] and [o["part"] for o in got["Hall"]["other"]] == ["the school"]


def test_the_page_has_every_score_one_viewer_and_a_kit_without_scores(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_VIEWER", str(tmp_path / "v"))
    (tmp_path / "v").mkdir()
    for n in P.VIEWER:
        (tmp_path / "v" / n).write_text("//")
    monkeypatch.setattr(P, "STORE", tmp_path / "store")
    for lane in ("xanmeer", "ayleid"):
        at = tmp_path / "store" / lane
        (at / "pit").mkdir(parents=True)
        (at / "explorer.js").write_text("// an old one")
        (at / "pit/scene.json").write_text(json.dumps({"rooms": {"Cave": {"title": "The cave"}}, "views": [{"name": "in it", "room": "Cave"}, {"name": "from afar", "room": None}]}))
        (at / "kit.json").write_text(json.dumps({"scenes": [{"id": "pit", "title": "A pit", "line": "", "peoples": [], "pictures": [{"name": n, "real": False, "at": [0, 1]} for n in ("from afar", "in it")]}]}))
    (tmp_path / "store/xanmeer/scores.json").write_text(json.dumps({"pit": {"score": 97, "detail": 95, "other": []}}))
    got = P.data(tmp_path / "store", tmp_path / "out")
    assert sorted(str(f.relative_to(tmp_path / "out")) for f in (tmp_path / "out").rglob("*.js")) == ["x/explorer.js", "x/water.js"]
    a, b = (k["scenes"][0] for k in got["kits"])
    assert [(p["title"], p.get("score"), p["pass"]) for p in a["places"]] == [("A pit", 97, True), ("The cave", None, False)]
    assert [p["of"] for p in a["pictures"]] == ["pit", "Cave"] and not any(p["pass"] for p in b["places"])
    assert "2 of the twelve kits" in got["lead"] and "None of them is finished" in got["lead"] and "1 of them pass" in got["lead"]
