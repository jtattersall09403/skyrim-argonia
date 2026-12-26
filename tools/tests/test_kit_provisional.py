"""Rooms of a kit taken in before a stranger read them: what still stops one, its mark, and what an update makes of it."""
import json
import subprocess

import numpy as np

from tools.places import kit_provisional as P

FLOOR = np.array([[[-300, -300, 0], [300, -300, 0], [300, 300, 0]], [[-300, -300, 0], [300, 300, 0], [-300, 300, 0]]], "f8")


def test_a_room_is_stopped_by_its_files_cost_collision_and_doors_alone(tmp_path, monkeypatch):
    for m in ("Floor", "Dear"):
        (tmp_path / f"{m}.nif").write_bytes(m.encode())
    monkeypatch.setattr("tools.navmesh.nif.collision", lambda raw, whole=False: type("C", (), {"tris": FLOOR if raw == b"Floor" else np.zeros((0, 3, 3))}))
    def stat(m):
        return {"mesh": m, "type": "STAT", "position": [700, 0, 70], "yaw": 1.0, "scale": 1}
    def room(*ms, at=(10, 0, 1, 0), slot="a"):
        return [{"doors": [{"slot": slot, "arrival": at}] if slot else [], "checks": {}}, [stat(m) for m in ms]]
    got = P.unsound({"Whole": room("Floor"), "File": room("Floor", "Gone"), "Cost": room("Floor", "Dear"), "Air": room("Floor", at=(10, 0, 3, 0)),
                     "Shut": room("Floor", slot=""), "Lost": room("Floor", slot="z")}, tmp_path, {"a"}, lambda fs: {"Floor": 2, "Dear": 6001})
    assert [g.split(":")[0].split()[1] + g.split(":")[1] for g in got] == ["File files", "Cost cost", "Air collision", "Shut doors", "Lost doors"]
    # what the kit's cost record marks big (a cave's walls) may take GREAT, never more
    (tmp_path / "cost.json").write_text(json.dumps({"Dear": {"triangles": 6001, "big": True}, "Floor": {"triangles": 2}}))
    big, one = P.great(tmp_path), {"Cost": room("Floor", "Dear")}
    assert big == {"Dear"} and P.great(None) == P.great(tmp_path / "none") == set()
    assert "cost" not in str(P.unsound(one, tmp_path, {"a"}, lambda fs: {"Dear": P.GREAT}, big))
    assert "cost" in str(P.unsound(one, tmp_path, {"a"}, lambda fs: {"Dear": P.GREAT + 1}, big))


def test_the_mark_goes_when_the_reading_passes_and_only_a_stranded_player_stops_an_update(tmp_path, monkeypatch, capsys):
    f = tmp_path / "newworld/places/x/spaces/Hall/space.json"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"name": "Hall", "kit": {"room": "Hall"}}))
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)  # noqa: E731
    git("init", "-q")
    monkeypatch.setattr(P, "ROOT", tmp_path)
    monkeypatch.setattr(P.marked, "__defaults__", ((), None, tmp_path))
    for row, read, rc in ((None, "unread", 0), ({"read": "broken", "says": "a hole"}, "broken", 0), ({"read": "basic", "says": "bare"}, "basic", 0),
                          ({"read": "basic", "was": [1]}, "passed", 0), ({"read": "broken", "cured": "said so"}, "broken", 0), ({"read": "good"}, "passed", 0)):
        assert P.mark("x", "Hall", "abc", row, tmp_path) == read
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "x")
        assert P.main(["--update", "--at", "HEAD"]) == P.main(["--update"]) == rc
        assert ("Hall" in capsys.readouterr().out) == (read != "passed")
        assert P.main(["--update", "--at", "HEAD", "elsewhere"]) == 0
    monkeypatch.setattr(P.strand, "__defaults__", (tmp_path,))
    P.mark("x", "Hall", "abc", {"read": "broken", "says": "a slit of daylight"}, tmp_path)
    assert P.main(["--update"]) == 0 and "TAKEN WITH A FAULT OF LOOK: x, Hall: a slit of daylight" in capsys.readouterr().out
    assert P.main(["x", "--room", "Hall", "--strands", "a fall through the stair"]) == 0
    P.mark("x", "Hall", "abd", {"read": "good"}, tmp_path)                    # a good picture says nothing of a floor
    capsys.readouterr()
    assert P.main(["--update"]) == 1 and "STOPS THE UPDATE: x, Hall: a player is stranded or dropped: a fall through the stair" in capsys.readouterr().out
    P.main(["x", "--room", "Hall", "--strands", "no"])
    assert P.main(["--update"]) == 0 and P.marked(root=tmp_path) == []


def test_a_staged_room_is_marked_from_the_checkout_its_models_link_into(tmp_path, monkeypatch, capsys):
    """Thorn's rooms are staged outside their checkout, and its `Canal04.1` is our `Canal04_1`."""
    from tools.places import kit_intake as K
    kit, stage = tmp_path / "kit", tmp_path / "stage"
    for d in (kit / "tools", kit / "work/Data", kit / "cities/x/draft", stage):
        d.mkdir(parents=True)
    (kit / "tools/register.py").write_text("")
    (kit / "cities/x/draft/seen.json").write_text(json.dumps([{"room": "Hall.1", "read": "broken", "says": "a hole"}]))
    for a in (("init", "-q"), ("add", "-A"), ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")):
        subprocess.run(["git", "-C", str(kit), *a], check=True)
    (stage / "Data").symlink_to(kit / "work/Data")
    got = []
    monkeypatch.setattr(P, "mark", lambda place, n, commit, row: got.append((n, len(commit), (row or {}).get("read"))) or "x")
    K.provisional(stage, "x", ["Hall_1", "Loft"])
    assert got == [("Hall_1", 40, "broken"), ("Loft", 40, None)]


def test_an_outside_goes_in_with_pictures_owed_by_the_leads_dated_order_alone(tmp_path):
    bad = ["a/p04.jpg: broken: a slit", "a/p05.jpg: no stranger has read it", "in no picture: fields: X", "cost: triangles over"]
    late, stops = P.owed(bad, "lead, 2026-12-25 01:05Z: taken in now")
    assert late == bad[:3] and stops == bad[3:]                                     # its cost still stops it
    for order in ("it is small", "lead: now", ""):
        try:
            P.owed(bad, order)
        except SystemExit:
            continue
        raise AssertionError(order)


def test_the_kits_walk_is_looked_at_and_never_stops_an_intake():
    walk = ["the walk, each line to look at: cure what a player meets, and leave what is meant", "a solid hangs in the way: X, 14 walked points",
            "98,450 walked points from 14 standing points and doors, 1 faults", "in Hall: 818 walked points from 10 standing points and doors, 0 faults"]
    stops = ["a/p04.jpg: broken: a slit", "cost: triangles over"]
    assert P.without_the_walk(walk + stops) == (stops, walk)
    assert P.without_the_walk(stops) == (stops, []) and P.without_the_walk(walk) == ([], walk)


def test_an_outsides_mark_stands_in_its_place_file(tmp_path):
    f = tmp_path / "newworld/places/x/place.json"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"kit": {"commit": "a"}}))
    P.mark("x", P.OUTSIDE, "abc", {"read": "broken", "says": "1 owed: p04.jpg: broken"}, tmp_path)
    assert [(p, n, m["reading"]) for p, n, m in P.marked(root=tmp_path)] == [("x", "exterior", "broken")]
    P.mark("x", P.OUTSIDE, "abc", {"read": "broken", "left": "lead, 2026-12-25: small"}, tmp_path)
    assert P.marked(root=tmp_path) == [] and json.loads(f.read_text()) == {"kit": {"commit": "a"}}


def test_the_worst_picture_speaks_for_a_room_and_a_ruled_mark_passes():
    rows = [{"read": "broken", "left": "lead"}, {"read": "basic", "was": [1]}, {"read": "good"}]
    assert P.reading(P.worst(rows))[0] == "passed" and P.worst([]) is None
    assert P.reading(P.worst([*rows, {"read": "broken", "says": "a hole"}, {"read": "good"}])) == ("broken", "a hole")
