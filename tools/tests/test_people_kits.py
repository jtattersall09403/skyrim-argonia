"""The page of the kits for every people: its publish calls stay inside one call's limits, only what changed is sent, and a
walk's files hold nothing that is not our own (issue 168)."""
import json
import os
import subprocess
from pathlib import Path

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
    assert got[0]["remove"] == ["x/old.bin"] and not any(c["remove"] for c in got[1:])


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
    say("held\\crate01")
    assert P.ours(tmp_path) == ["held\\crate01"] and P.ours(tmp_path, {"held\\crate01"}) == [] and P.ours(tmp_path, {"held\\crate02"})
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
        (at / "pit/scene.json").write_text(json.dumps({"sheets": {}, "rooms": {"Cave": {"title": "The cave"}}, "views": [{"name": "in it", "room": "Cave"}, {"name": "from afar", "room": None}]}))
        (at / "kit.json").write_text(json.dumps({"scenes": [{"id": "pit", "title": "A pit", "line": "", "peoples": [], "pictures": [{"name": n, "real": False, "at": [0, 1]} for n in ("from afar", "in it")]}]}))
    (tmp_path / "store/xanmeer/scores.json").write_text(json.dumps({"pit": {"score": 97, "detail": 95, "other": []}}))
    got = P.data(tmp_path / "store", tmp_path / "out")
    assert sorted(str(f.relative_to(tmp_path / "out")) for f in (tmp_path / "out").rglob("*.js")) == ["x/explorer.js", "x/water.js"]
    a, b = (k["scenes"][0] for k in got["kits"])
    assert [(p["title"], p.get("score"), p["pass"]) for p in a["places"]] == [("A pit", 97, True), ("The cave", None, False)]
    assert [p["of"] for p in a["pictures"]] == ["pit", "Cave"] and not any(p["pass"] for p in b["places"])
    assert "2 of the twelve kits" in got["lead"] and "None of them is finished" in got["lead"] and "1 of them pass" in got["lead"]


@pytest.mark.parametrize("worth", [0, 1 << 30])
def test_a_sheet_worn_in_several_scenes_of_a_page_is_read_back_the_same(tmp_path, monkeypatch, worth):
    monkeypatch.setattr(P, "WORTH", worth)
    monkeypatch.setattr(P, "SHEETS_BYTES", 75)
    rock, own, bump = b"RIFFrock" * 9, b"RIFFown", b"\xff\xd8bump"
    wears = {"xanmeer/a": [rock, bump], "xanmeer/b": [bump, rock, own], "ayleid/c": [own, rock]}
    for scene, parts in wears.items():
        (tmp_path / scene).mkdir(parents=True)
        (tmp_path / scene / "sheets.webp").write_bytes(b"".join(parts))
        at = [sum(map(len, parts[:n])) for n in range(len(parts))]
        (tmp_path / scene / "scene.json").write_text(json.dumps({"sheets": {str(n): {"c": ["sheets.webp", at[n], len(p), "image/webp"]} for n, p in enumerate(parts)}}))
    size = P.share(tmp_path)
    for scene, parts in wears.items():
        said = json.loads((tmp_path / scene / "scene.json").read_text())["sheets"]
        assert [(tmp_path / scene / f).read_bytes()[o:o + n] for f, o, n, _ in (said[str(k)]["c"] for k in range(len(parts)))] == parts
        assert size[scene] >= sum(map(len, parts))
    held = sum(f.stat().st_size for f in tmp_path.rglob("sheets*"))
    assert held == (len(rock) + len(own) + len(bump) if not worth else sum(len(p) for v in wears.values() for p in v))


def test_every_kit_stands_on_one_page_and_is_a_link_on_the_others(tmp_path, monkeypatch):
    on = [k for q in P.pages() for k in q["kits"]]
    assert sorted(on) == sorted(P.KITS)
    rows = [{"page": "one", "link": "https://claude.ai/artifact/1", "kits": ["xanmeer"]}, {"page": "two", "link": "https://claude.ai/artifact/2", "kits": ["ayleid"]}]
    monkeypatch.setattr(P, "pages", lambda: rows)
    monkeypatch.setenv("ARGONIA_VIEWER", str(tmp_path))
    for n in P.VIEWER:
        (tmp_path / n).write_text("//")
    for lane in ("xanmeer", "ayleid"):
        (tmp_path / "store" / lane).mkdir(parents=True)
        (tmp_path / "store" / lane / "kit.json").write_text(json.dumps({"scenes": []}))
    (tmp_path / "out").mkdir()
    got = {k["id"]: k.get("href") for k in P.data(tmp_path / "store", tmp_path / "out", rows[1] )["every"]}
    assert got["ayleid"] == "#kit-ayleid" and got["xanmeer"] == "https://claude.ai/artifact/1#kit-xanmeer" and got["velothi"] is None and len(got) == len(P.KITS)


def test_the_view_a_score_is_of_is_our_half_of_its_pair(tmp_path, monkeypatch):
    from PIL import Image
    repo = tmp_path / "kit"
    pairs, studies = repo / "cities/show-red-clay/progress/pairs", repo / "docs/identities/red-clay/studies"
    pairs.mkdir(parents=True)
    studies.mkdir(parents=True)
    im = Image.new("RGB", (320, 90), "red")
    im.paste("blue", (160, 0, 320, 90))
    im.save(pairs / "hill.jpg", quality=95)
    im.save(pairs / "Burrow.jpg", quality=95)
    (studies / "studies.json").write_text(json.dumps([{"of": ["Burrow"], "picture": "b.jpg"}, {"of": ["hill"], "picture": "hill.jpg", "close": "close/hill.json"}, {"of": ["Other"]}]))
    for w in (["init", "-q"], ["add", "."], ["-c", "user.name=a", "-c", "user.email=a@b", "commit", "-qm", "a"], ["update-ref", "refs/remotes/origin/kits/id-red-clay", "HEAD"]):
        subprocess.run(["git", "-C", str(repo), *w], check=True)
    monkeypatch.setattr(P, "REPO", repo)
    got = P.compared("red-clay", {"id": "hill", "rooms": ["Burrow"]}, tmp_path)
    assert [(q[0], q[3]) for q in got] == [("the view its score is of", None), ("the view set beside its study", "Burrow")]
    red, _, blue = Image.open(got[0][1]).getpixel((5, 45))
    assert blue > 200 and red < 60
    assert P.studied(repo, "red-clay") and not P.studied(repo, "ayleid") and P.compared("ayleid", {"id": "x"}, tmp_path) == []


def test_only_its_own_checkouts_are_taken_away(tmp_path, monkeypatch):
    (tmp_path / "kits/velothi").mkdir(parents=True)
    (tmp_path / "work").mkdir()
    monkeypatch.setattr(P, "CHECKOUTS", tmp_path / "kits")
    monkeypatch.setattr(P.subprocess, "run", lambda *a, **k: None)
    monkeypatch.chdir(tmp_path / "work")
    for other in (Path(""), tmp_path / "work", tmp_path / "kits"):
        with pytest.raises(SystemExit):
            P.away(other)
    assert (tmp_path / "work").exists()
    P.away(tmp_path / "kits/velothi")
    assert not (tmp_path / "kits/velothi").exists()


def test_a_scene_is_the_same_whenever_it_was_packed_and_its_pictures_come_back(tmp_path):
    row = {"world": {"file": "world.bin", "at": 0, "bytes": 12}, "rooms": {}, "sheets": "sheets.bin"}
    for name, when, sheets in (("a", b"1111", "sheets.bin"), ("b", b"2222", "sheets.webp")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "scene.json").write_text(json.dumps(row | {"sheets": sheets}))
        (tmp_path / name / "world.bin").write_bytes(b"head" + when + b"body")
        (tmp_path / name / sheets).write_bytes(b"RIFF")
    assert P.print_of(tmp_path / "a") == P.print_of(tmp_path / "b")
    (tmp_path / "b/world.bin").write_bytes(b"head2222BODY")
    assert P.print_of(tmp_path / "a") != P.print_of(tmp_path / "b")
    (tmp_path / "pictures-a.jpg").write_bytes(b"onetwo")
    (tmp_path / "rooms-a.jpg").write_bytes(b"three")
    got = P.unpacked(tmp_path, {"id": "a", "pictures": [{"name": "x", "real": False, "room": None, "at": [3, 3]}, {"name": "y", "real": True, "room": "R", "at": [0, 5]}]}, tmp_path / "out")
    assert [(n, f.read_bytes(), r, q) for n, f, r, q in got] == [("x", b"two", False, None), ("y", b"three", True, "R")]


def _packed(at, world=b"head0000world", cave=b"head0000cave.", den=b"head0000den..", rock=b"RIFFrock", eye=0):
    """A packed scene of an outside and two rooms; the den alone wears the second sheet."""
    at.mkdir(parents=True)
    (at / "world.bin").write_bytes(world)
    (at / "rooms.bin").write_bytes(cave + den)
    (at / "sheets.webp").write_bytes(b"RIFFreed" + rock)
    part = lambda m, f, o, n: {"meshes": [{"m": m}], "file": f, "at": o, "bytes": n}
    (at / "scene.json").write_text(json.dumps({
        "hour": "day", "materials": [{"sheet": "reed"}, {"sheet": "rock"}], "sheets": {"reed": {"c": ["sheets.webp", 0, 8, "image/webp"]}, "rock": {"c": ["sheets.webp", 8, 8, "image/webp"]}},
        "world": part(0, "world.bin", 0, 13), "rooms": {"Cave": part(0, "rooms.bin", 0, 13), "Den": part(1, "rooms.bin", 13, 13)},
        "views": [{"name": "from afar", "room": None, "eye": [0]}, {"name": "in the cave", "room": "Cave", "eye": [eye]}, {"name": "in the den", "room": "Den", "eye": [0]}]}))
    return at


def test_only_the_views_and_rooms_whose_bytes_changed_are_drawn_again(tmp_path):
    old = _packed(tmp_path / "old")
    of = lambda name, **k: P.changed(_packed(tmp_path / name, **k), old)
    assert of("same", world=b"head1111world") == {"views": [], "rooms": []}          # packed at another hour
    assert of("outside", world=b"head0000WORLD") == {"views": [1], "rooms": []}
    assert of("cave", cave=b"head0000CAVE.") == {"views": [2], "rooms": ["Cave"]}
    assert of("sheet", rock=b"RIFFROCK") == {"views": [3], "rooms": ["Den"]}
    assert of("eye", eye=1) == {"views": [2], "rooms": ["Cave"]}
    assert P.changed(old, None) == {"views": [1, 2, 3], "rooms": ["Cave", "Den"]}


def test_a_room_that_breaks_is_told_ends_the_drawing_with_1_and_keeps_its_picture(tmp_path, monkeypatch, capsys):
    from PIL import Image
    monkeypatch.setattr(P, "STORE", tmp_path / "store")
    monkeypatch.setattr(P, "STILLS", tmp_path / "stills")
    monkeypatch.setattr(P, "compared", lambda *a: [])
    monkeypatch.setattr(P, "page", lambda *a: 0)
    shown, kit = tmp_path / "store/xanmeer", tmp_path / "kit"
    _packed(shown / "pit")
    colours = {}
    for n in ("afar", "cave", "den", "Cave", "Den", "new"):
        Image.new("RGB", (32, 18), (len(colours) * 40, 90, 20)).save(tmp_path / f"{n}.jpg")
        colours[n] = (tmp_path / f"{n}.jpg").read_bytes()
    views = json.loads((shown / "pit/scene.json").read_text())["views"]
    scene = {"id": "pit", "title": "A pit", "line": "", "peoples": [], "rooms": ["Cave", "Den"], "views": views}
    pics = [("from afar", tmp_path / "afar.jpg", False, None), ("in the cave", tmp_path / "cave.jpg", False, "Cave"), ("in the den", tmp_path / "den.jpg", False, "Den"),
            ("in the cave", tmp_path / "Cave.jpg", True, "Cave"), ("in the den", tmp_path / "Den.jpg", True, "Den")]
    row = {k: scene[k] for k in ("id", "title", "line", "peoples")} | {"pictures": P.written("xanmeer", scene, pics, shown), "owed": {"views": [{"name": "from afar"}], "rooms": ["Cave", "Den"]}}
    (shown / "kit.json").write_text(json.dumps({"scenes": [row], "pin": "1"}))
    (kit / "cities/show-xanmeer").mkdir(parents=True)
    (kit / "cities/show-xanmeer/scenes.json").write_text(json.dumps({"scenes": [scene]}))
    asked = []

    def run(*words, **_):
        asked.append([str(w) for w in words])
        if "stills" in words:                      # the cave is drawn, the den breaks
            (at := tmp_path / "stills/show-xanmeer/pictures").mkdir(parents=True)
            (at / "Cave-1.jpg").write_bytes(colours["new"])
            (at / "pictures.json").write_text(json.dumps({"Cave": [{"file": "Cave-1.jpg", "name": "in the cave"}], "Den": []}))
            return 1
        (at := kit / "work/drawn/pictures").mkdir(parents=True)
        (at / "pit-1.jpg").write_bytes(colours["new"])
        return 0
    monkeypatch.setattr(P, "run", run)
    assert P.draw("xanmeer", kit) == 1
    assert "NOT DRAWN" in (said := capsys.readouterr().out) and said.strip().endswith("owes these: Den")
    assert any(w[-2:] == ["--views", "pit:1"] for w in asked) and any("Cave,Den" in w for w in asked)
    got = json.loads((shown / "kit.json").read_text())["scenes"][0]
    assert got["owed"] == {"views": [], "rooms": ["Den"]}
    assert [(n, f.read_bytes()) for n, f, _, _ in P.unpacked(shown, got, tmp_path / "again")] == [
        ("from afar", colours["new"]), ("in the cave", colours["cave"]), ("in the den", colours["den"]), ("in the cave", colours["new"]), ("in the den", colours["Den"])]
