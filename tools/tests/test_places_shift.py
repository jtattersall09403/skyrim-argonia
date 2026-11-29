"""A whole place moved by one vector (tools/places/shift.py): every outside row together, the inside left alone."""
import json

from tools.places import shift


def jl(rows):
    return "".join(json.dumps(r) + "\n" for r in rows)


def test_every_outside_row_moves_together_and_the_old_ground_is_let_go(tmp_path):
    p = tmp_path / "pg"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "hall").mkdir()
    (p / "agent-edits").mkdir()
    (p / "spaces" / "exterior" / "refs.jsonl").write_text(jl([
        {"id": "pg.door", "pos": [100.0, 200.0, 50.0], "door": {"to_space": "hall", "to_pos": [7.0, 8.0, 9.0],
                                                               "arrival": [100.0, 150.0, 40.0]}}]))
    (p / "spaces" / "hall" / "refs.jsonl").write_text(jl([
        {"id": "pg.in", "pos": [7.0, 8.0, 9.0], "door": {"to_space": "exterior", "to_pos": [100.0, 150.0, 40.0]}}]))
    (p / "quests.jsonl").write_text(jl([{"id": "q/a", "space": "exterior", "pos": [10.0, 10.0, 0.0]},
                                        {"id": "q/b", "space": "hall", "pos": [1.0, 1.0, 1.0]}]))
    (p / "paths.jsonl").write_text(jl([{"id": "w", "points": [[0.0, 0.0], [10.0, 0.0]]}]))
    (p / "walk.jsonl").write_text(jl([{"id": "j", "kind": "join", "space": "exterior", "points": [[1.0, 1.0, 5.0], [2.0, 2.0, 5.0]]}]))
    (p / "paint.jsonl").write_text(jl([{"id": "pt", "circle": [5.0, 5.0, 64.0], "polygon": [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]}]))
    (p / "people.jsonl").write_text(jl([{"id": "a", "work": {"space": "exterior", "pos": [3.0, 3.0]},
                                         "bed": {"space": "hall", "pos": [1.0, 1.0]},
                                         "patrol": {"points": [[0.0, 0.0], [5.0, 5.0]]}}]))
    (p / "place.json").write_text(json.dumps({"fit": {"anchor": [100.0, 100.0], "clusters": {"b01": {"to": [1.0, 2.0]}}},
                                              "draft": {"add": [{"pos": [9.0, 9.0], "room": {"arrival": [9.0, 8.0]}},
                                                                {"space": "hall", "pos": [1.0, 1.0]}]},
                                              "wholesale": {"offset": 160.0}}))
    (p / "arrival.json").write_text(json.dumps({"x": 0.0, "y": 0.0, "face": [10.0, 0.0]}))
    (p / "agent-edits" / "a.json").write_text(json.dumps({"ops": [{"op": "ref.add", "space": "exterior",
                                                                  "ref": {"id": "x", "pos": [1.0, 1.0, 1.0]}}]}))
    (p / "land.jsonl").write_text(jl([{"cell": [0, 0], "verts": [], "by": "sap"}, {"cell": [0, 0], "verts": [], "by": "agent"}]))
    (p / "clear.jsonl").write_text(jl([{"base": "b", "pos": [1.0, 1.0, 0.0], "by": "draft"}]))

    let_go = shift.shift_files(p, 1000.0, -500.0, 20.0)

    r = json.loads((p / "spaces" / "exterior" / "refs.jsonl").read_text())
    assert r["pos"] == [1100.0, -300.0, 70.0]
    assert r["door"]["arrival"] == [1100.0, -350.0, 60.0] and r["door"]["to_pos"] == [7.0, 8.0, 9.0]
    h = json.loads((p / "spaces" / "hall" / "refs.jsonl").read_text())
    assert h["pos"] == [7.0, 8.0, 9.0] and h["door"]["to_pos"] == [1100.0, -350.0, 60.0]
    q = [json.loads(ln) for ln in (p / "quests.jsonl").read_text().splitlines()]
    assert q[0]["pos"] == [1010.0, -490.0, 0.0] and q[1]["pos"] == [1.0, 1.0, 1.0]
    assert json.loads((p / "paths.jsonl").read_text())["points"] == [[1000.0, -500.0], [1010.0, -500.0]]
    assert json.loads((p / "walk.jsonl").read_text())["points"][0] == [1001.0, -499.0, 25.0]
    pt = json.loads((p / "paint.jsonl").read_text())
    assert pt["circle"] == [1005.0, -495.0, 64.0] and pt["polygon"][1] == [1001.0, -500.0]
    f = json.loads((p / "people.jsonl").read_text())
    assert f["work"]["pos"] == [1003.0, -497.0] and f["bed"]["pos"] == [1.0, 1.0]
    assert f["patrol"]["points"][1] == [1005.0, -495.0]
    pl = json.loads((p / "place.json").read_text())
    assert pl["fit"]["anchor"] == [1100.0, -400.0] and pl["fit"]["clusters"]["b01"]["to"] == [1001.0, -498.0]
    assert pl["draft"]["add"][0]["pos"] == [1009.0, -491.0] and pl["draft"]["add"][0]["room"]["arrival"] == [1009.0, -492.0]
    assert pl["draft"]["add"][1]["pos"] == [1.0, 1.0] and pl["wholesale"]["offset"] == 180.0
    a = json.loads((p / "arrival.json").read_text())
    assert (a["x"], a["y"], a["face"]) == (1000.0, -500.0, [1010.0, -500.0])
    assert json.loads((p / "agent-edits" / "a.json").read_text())["ops"][0]["ref"]["pos"] == [1001.0, -499.0, 21.0]
    assert (p / "land.jsonl").read_text() == "" and (p / "clear.jsonl").read_text() == ""
    assert [r["by"] for r in let_go["land.jsonl"]] == ["agent"] and let_go["clear.jsonl"] == []
    assert let_go["stages"] == ["sap", "clearance"]          # no carried ground: the ground stage is not run


def test_whole_numbers_keep_their_text():
    assert shift._xy([-79800, -516610, -28.2], 0.0, 0.0) == [-79800, -516610, -28.2]
    assert shift._xy([1, 2], 0.5, 0.0) == [1.5, 2]
