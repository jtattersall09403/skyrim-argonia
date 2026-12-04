import pytest
"""The recent stills each place shows (tools/newworld/stills.py): only judged stills, good only from a proven walk,
newest first, at most three each; the manifest carries captions and spots, never image bytes."""
import json
from pathlib import Path

from tools.newworld import stills


def still(d: Path, name: str, taken: str, pos=(1.0, 2.0, 3.0), heading=90.0, inside=False):
    (d / f"{name}.jpg").write_bytes(b"x")
    (d / f"{name}.json").write_text(json.dumps({"taken": taken, "state": {
        "pos": list(pos), "facing": {"x": 0.0, "z": heading}, "worldspace": "" if inside else "W", "inside": inside}}))


def row(fid, state, n, name, log, what="a crate floats"):
    return {"id": fid, "state": state, "what": what, "still": n, "name": name, "log": log}


def setup(tmp: Path):
    root, sd = tmp / "repo", tmp / "stills"
    (root / "newworld/places/tp").mkdir(parents=True)
    sd.mkdir()
    for k in range(1, 8):
        still(sd, f"10{k}-s", f"2026-12-0{k}T10:00:00Z", pos=(k * 5000.0, 2.0, 3.0))
    rows = [
        row("F001", "open", 101, "101-s", [{"state": "open", "still": 101}]),
        row("F002", "open", 102, "102-s", [{"state": "open", "still": 102}]),
        row("F003", "reopened", 103, "103-s", [{"state": "open", "still": 103}, {"state": "cured"},
                                               {"state": "reopened", "still": 106, "name": "106-s", "what": "it came back"}]),
        row("F004", "open", 104, "104-s", [{"state": "open", "still": 104}]),
        row("F005", "seen", 105, "105-s", [{"state": "open", "still": 105}, {"state": "cured"},
                                           {"state": "seen", "still": 107, "name": "107-s"}]),
        row("F006", "seen", 101, "101-s", [{"state": "open", "still": 101}, {"state": "cured"},
                                           {"state": "seen", "still": 102, "name": "102-s", "void": "old build"}]),
        row("F007", "cured", 105, "105-s", [{"state": "open", "still": 105}, {"state": "cured"}]),
    ]
    (root / "newworld/places/tp/walk-faults.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (root / "newworld/places/walks.jsonl").write_text(
        json.dumps({"walk": "a", "stills": "107-107", "plugin_hash": "P", "tree_hash": "T"}) + "\n"
        + json.dumps({"walk": "b", "stills": "101-106"}) + "\n")
    return root, sd


def test_pick_rule(tmp_path):
    root, sd = setup(tmp_path)
    got = stills.pick("tp", root, sd)
    # bad: open and reopened, a reopened row by its reopen still, newest first, three at most
    assert [x["still"] for x in got["bad"]] == ["106-s", "104-s", "102-s"]
    assert got["bad"][0]["what"] == ["It came back"] and got["bad"][0]["state"] == "reopened"
    # good: seen on a proven walk only; a void seen and a cure not yet seen never count
    assert [x["still"] for x in got["good"]] == ["107-s"]


def test_unproven_walk_gives_no_good(tmp_path):
    root, sd = setup(tmp_path)
    (root / "newworld/places/walks.jsonl").write_text(json.dumps({"walk": "a", "stills": "107-107"}) + "\n")
    assert stills.pick("tp", root, sd)["good"] == []


def test_a_still_with_no_file_is_never_shown(tmp_path):
    root, sd = setup(tmp_path)
    (sd / "106-s.jpg").unlink()
    assert "106-s" not in [x["still"] for x in stills.pick("tp", root, sd)["bad"]]


def test_plain_caption():
    assert stills.plain("415/416/417 r2c2-r2c3: two discs stand on the street. (inspector reading 2, out)") == \
        "Two discs stand on the street."
    assert stills.plain("A tree grows out of the stair (868)") == "A tree grows out of the stair"
    assert stills.plain("421 r2c2: a leaf floating (also 416 r1c1: a leaf on a stalk)") == "A leaf floating"


def test_manifest_has_captions_and_spots_not_bytes(tmp_path, monkeypatch):
    from PIL import Image
    root, sd = setup(tmp_path)
    (root / "newworld/places/tp/place.json").write_text("{}")
    (root / "newworld/places/tp/ledger.jsonl").write_text("")
    for p in sd.glob("*.jpg"):
        Image.new("RGB", (2000, 1000), (90, 120, 60)).save(p)
    man = stills.build(tmp_path / "out", root, sd, tmp_path / "air")
    e = man["places"][0]
    assert e["place"] == "tp" and e["aerial"] is None   # no approved view from the air
    x = e["bad"][0]
    assert x["w"] == 1280 and x["h"] == 640 and x["bytes"] < 200_000 and x["kind"] == "in game"
    assert x["pos"] == [30000.0, 2.0, 3.0] and x["heading"] == 90.0 and x["outside"]
    assert x["caption"].startswith("Still to fix, seen again after a fix: It came back.")
    text = (tmp_path / "out" / "manifest.json").read_text()
    assert json.loads(text) == man and "base64" not in text


def test_aerial_used_only_when_its_hash_is_approved(tmp_path):
    from PIL import Image
    root, sd = setup(tmp_path)
    (root / "newworld/places/tp/place.json").write_text("{}")
    (root / "newworld/places/tp/ledger.jsonl").write_text("")
    for p in sd.glob("*.jpg"):
        Image.new("RGB", (64, 32)).save(p)
    air = tmp_path / "air"
    air.mkdir()
    Image.new("RGB", (1920, 1344)).save(air / "tp.candidate.jpg")
    with pytest.raises(SystemExit):     # a candidate not from the game is never approved
        stills.approve("tp", "reader: whole, lit, nothing broken", root, air)
    (air / "tp.candidate.json").write_text(json.dumps({"from": "se", "still": "901-aerial-tp", "kind": "in game"}))
    stills.approve("tp", "reader: whole, lit, nothing broken", root, air)
    got = stills.build(tmp_path / "o1", root, sd, air)["places"][0]["aerial"]
    assert got["file"] == "tp/aerial.jpg" and got["kind"] == "in game" and "studio" not in got["caption"]
    rec = json.loads((root / stills.AERIALS).read_text())
    rec["tp"]["kind"] = "studio"                                     # an approval of a studio view is not shown
    (root / stills.AERIALS).write_text(json.dumps(rec))
    assert stills.build(tmp_path / "o3", root, sd, air)["places"][0]["aerial"] is None
    rec["tp"]["kind"] = "in game"
    (root / stills.AERIALS).write_text(json.dumps(rec))
    Image.new("RGB", (1920, 1344), (255, 0, 0)).save(air / "tp.jpg")   # a new image nobody read
    assert stills.build(tmp_path / "o2", root, sd, air)["places"][0]["aerial"] is None


def test_a_good_still_showing_an_open_fault_is_bad(tmp_path):
    root, sd = setup(tmp_path)
    still(sd, "107-s", "2026-12-07T10:00:00Z", pos=(20500.0, 2.0, 3.0), heading=100.0)   # 5 m from 104-s, same way
    got = stills.pick("tp", root, sd)
    assert got["good"] == []
    x = next(x for x in got["bad"] if x["still"] == "107-s")
    assert x["rows"] == ["F004"] and x["what"] == ["A crate floats"]


def test_a_near_still_facing_away_stays_good(tmp_path):
    root, sd = setup(tmp_path)
    still(sd, "107-s", "2026-12-07T10:00:00Z", pos=(20500.0, 2.0, 3.0), heading=270.0)
    assert [x["still"] for x in stills.pick("tp", root, sd)["good"]] == ["107-s"]


def test_good_caption_is_short_and_says_fixed():
    x = {"what": [stills.short("Black banners with white crests: holes showing sky (broken texture), seven unrelated")],
         "taken": "2026-12-04T12:00:00Z", "state": "seen"}
    c = stills.caption("P", x, "good")
    assert c.startswith("Fixed, no longer seen here: black banners with white crests.") and "holes" not in c
