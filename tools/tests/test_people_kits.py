"""The page of the kits for every people: its publish calls stay inside one call's limits, only what changed is sent, and a
walk's files hold nothing that is not our own (issue 168)."""
import json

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
