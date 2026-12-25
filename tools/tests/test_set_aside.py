"""2026-12-25: Ysan's landing was blocked for a fault of Thorn's own on main. Ysan's walking mesh joins Thorn's, so its
whole draft check plans Thorn, and Thorn's build failed. A neighbour that fails on main as it does here is set aside."""
import json
import subprocess
from types import SimpleNamespace

import pytest

from tools.places import build as B, lanecheck as L, navgroup, neighbour_land, set_aside as A, variant

WHY = "ValueError: VHGT delta 141 overflows a signed byte: heights not limited"


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "r"
    for p in ("ysan", "thorn"):
        (r / "newworld/places" / p).mkdir(parents=True)
        (r / "newworld/places" / p / "land.jsonl").write_text("{}\n")
    g = lambda *a: subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)
    g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    g("add", "-A"); g("commit", "-qm", "base"); g("branch", "base")
    (r / "newworld/places/ysan/land.jsonl").write_text('{"id": 1}\n')
    g("commit", "-qam", "ysan")
    return r


def test_a_neighbour_failing_the_same_on_main_is_mains(repo):
    same = lambda *a: ("thorn", WHY.replace("141", "139"))
    assert A.whose("thorn", WHY, [], repo, "base", same)[0]


def test_a_neighbour_this_branch_breaks_or_changed_is_the_lanes(repo):
    assert "this branch's rows break it" in A.whose("thorn", WHY, [], repo, "base", lambda *a: None)[1]
    ok, why = A.whose("thorn", WHY, [], repo, "base", lambda *a: ("thorn", "KeyError: 'pos'"))
    assert not ok and "otherwise" in why
    (repo / "newworld/places/thorn/land.jsonl").write_text('{"id": 2}\n')
    assert "changed thorn's" in A.whose("thorn", WHY, [], repo, "base", lambda *a: ("thorn", WHY))[1]


def _build(fails: str):
    calls = []

    def run(env):
        calls.append(env.get(variant.SET_ASIDE_ENV, ""))
        red = fails not in calls[-1].split(",")
        return SimpleNamespace(returncode=B.NEIGHBOUR_RC if red else 0, stdout=f"{B.PLAN_FAILED}{fails}: {WHY}\n" if red else "{}", stderr="")
    return run, calls


def test_the_place_is_built_again_without_it_and_the_finding_is_said_apart(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(L, "STATE", tmp_path)
    monkeypatch.setattr(L, "owner_of", lambda *a: ("abc Thorn", "place"))
    monkeypatch.setattr(A, "whose", lambda q, why, aside: (True, "9d0174e09"))
    run, calls = _build("thorn")
    p, red = A.build_beside_main("ysan", run, True)
    assert p.returncode == 0 and red == [] and calls == ["", "thorn"]
    said = capsys.readouterr().out
    assert said.startswith("main's: thorn's own build fails") and "VHGT delta 141" in said
    row = json.loads((tmp_path / L.MAINS).read_text())
    assert (row["place"], row["rule"]) == ("thorn", "build")
    A.build_beside_main("thorn", lambda env: SimpleNamespace(returncode=0, stdout="", stderr=""), True)
    assert L.mains_owed(tmp_path) == []             # Thorn's own build stands again: the finding is closed


def test_a_neighbour_the_lane_breaks_reddens_it_by_name(monkeypatch):
    monkeypatch.setattr(A, "whose", lambda q, why, aside: (False, "this branch's rows break it"))
    run, calls = _build("thorn")
    p, red = A.build_beside_main("ysan", run, True)
    assert p.returncode == B.NEIGHBOUR_RC and calls == [""] and red[0].startswith("build failed: its neighbour thorn: ValueError")


def test_a_place_set_aside_is_in_no_group_and_its_neighbours_plan_never_stands_for_a_whole_one(tmp_path, monkeypatch):
    for q, x in (("ysan", 0), ("thorn", 3), ("far", 40)):
        d = tmp_path / q / "spaces/exterior"
        d.mkdir(parents=True)
        (tmp_path / q / "place.json").write_text('{"kind": "kit"}')
        (d / "refs.jsonl").write_text(json.dumps({"id": q, "pos": [x * 4096 + 5, 5, 0]}) + "\n")
    monkeypatch.setattr(neighbour_land, "ground_group", lambda pid, places: [])
    monkeypatch.delenv(variant.SET_ASIDE_ENV, raising=False)
    assert navgroup.group("ysan", tmp_path, B.NAV_RING) == ["thorn", "ysan"] and B.key_suffix("ysan", tmp_path, False) == ""
    monkeypatch.setenv(variant.SET_ASIDE_ENV, "thorn")
    assert navgroup.group("ysan", tmp_path, B.NAV_RING) == []
    assert B.key_suffix("ysan", tmp_path, True) == ":nonav:without.thorn" and B.key_suffix("far", tmp_path, False) == ""
    sh = tmp_path / "sh"; sh.mkdir()
    (sh / "key.txt").write_text("k:without.thorn")
    assert not B.membership_moved("ysan", tmp_path, sh)
    monkeypatch.delenv(variant.SET_ASIDE_ENV)
    assert B.membership_moved("ysan", tmp_path, sh)


def test_only_places_that_write_a_cell_of_it_are_planned_beside_it(tmp_path, monkeypatch):
    cells = {"ysan": {(0, 0)}, "camp": {(0, 0), (1, 0)}, "near": {(5, 0)}, "far": {(40, 0)}}
    asked = []
    monkeypatch.setattr(variant, "game_places", lambda root: sorted(cells))
    monkeypatch.setattr(navgroup, "place_cells", lambda d: cells[d.name])
    monkeypatch.setattr(neighbour_land, "ground_cells", lambda d: set())
    monkeypatch.setattr(B, "unnamed_from_elsewhere", lambda q, *a: asked.append(q))
    assert B.beside(tmp_path, tmp_path, ["ysan"]) == ["ysan", "camp"]
    assert asked == ["camp", "near"]


def test_a_torn_cell_between_two_other_places_is_not_this_places(tmp_path, monkeypatch):
    monkeypatch.setattr(neighbour_land, "ground_group", lambda p, root: ["ysan", "thorn", "fort"])
    shards = []
    for p, h in (("fort", 1), ("thorn", 2), ("ysan", 3)):
        d = tmp_path / p; d.mkdir()
        rows = [{"x": 9, "y": 9, "heights": h}] if p != "ysan" else [{"x": 1, "y": 1, "heights": h}]
        (d / "plan.json").write_text(json.dumps({"land": rows}))
        shards.append(str(d / "plan.json"))
    mine, others = B.torn_for(shards, tmp_path, ["ysan"])
    assert mine == [] and others == ["cell 9,9: fort and thorn write different ground"]
    assert B.torn_for(shards, tmp_path, ["thorn"])[0] == others
