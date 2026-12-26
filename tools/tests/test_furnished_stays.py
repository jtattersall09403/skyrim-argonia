"""A furnished room or a dressed street stays as it is: only one never furnished, or one asked for by name, is placed, and what the tools of
a run write of any other is put back."""
import json

from tools.places import furnish as command
from tools.places.placing import asked, rooms


def _place(root, **spaces):
    base = root / "newworld/places/town"
    for n, rows in spaces.items():
        (base / "spaces" / n).mkdir(parents=True, exist_ok=True)
        (base / "spaces" / n / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return base


def _lists(src, *names):
    for n in names:
        (src / n).mkdir(parents=True)
        (src / n / "furnish.json").write_text("{}")
        (src / n / "room.json").write_text('{"cost": 1}')


def test_a_furnished_room_is_placed_only_when_asked_for(tmp_path):
    _lists(tmp_path, "Old", "New")
    seals = {n: rooms.stamp(tmp_path / n) for n in ("Old", "New")}
    assert rooms.due(["Old", "New"], {}, seals, stood={"Old"}) == ["New"]
    assert rooms.due(["Old"], {}, seals, named=True, stood={"Old"}) == ["Old"]
    last = {"Old": dict(stamp=seals["Old"], verdict="clear")}
    assert rooms.due(["Old"], last, seals, named=True, stood={"Old"}) == []             # asked for, and its list is as it was placed
    assert rooms.due(["Old"], last, seals, named=True, again=True, stood={"Old"}) == ["Old"]
    assert rooms.due(["Old", "New"], last, seals, again=True, stood={"Old"}) == ["New"]         # `again` alone reaches no furnished room
    (tmp_path / "Old/furnish.json").write_text("[]")
    seals["Old"] = rooms.stamp(tmp_path / "Old")
    assert rooms.due(["Old"], last, seals, stood={"Old"}) == [] and rooms.due(["Old"], last, seals, named=True, stood={"Old"}) == ["Old"]


def test_the_placing_code_is_in_no_rooms_stamp(tmp_path, monkeypatch):
    _lists(tmp_path, "A")
    was = rooms.stamp(tmp_path / "A")
    (tmp_path / "A/room.json").write_text('{"cost": 2}')
    monkeypatch.setattr(rooms, "HERE", tmp_path / "other code")
    assert rooms.stamp(tmp_path / "A") == was
    assert rooms.due(["A"], {"A": dict(stamp=was + ".a code of before.its surroundings", verdict="clear")}, {"A": was}, named=True) == []


def test_a_room_not_written_yet_is_worked_out_again_only_when_what_stands_there_moved(tmp_path, monkeypatch):
    base = tmp_path / "base"
    (base / "A").mkdir(parents=True)
    (base / "A/taken.json").write_text("{}")
    (base / "A/laid.json").write_text('["a"]')
    now = {"A": ["a"]}
    monkeypatch.setattr(rooms.roomkey, "laid", lambda _p, n: now[n])
    last = {"A": dict(stamp="s", verdict="clear", written=False)}
    assert rooms.due(["A"], last, {"A": "s"}, place="town", base=base) == []
    now["A"] = ["b"]
    assert rooms.due(["A"], last, {"A": "s"}, place="town", base=base) == ["A"]
    now["A"], last["A"]["verdict"] = ["a"], "broke"
    assert rooms.due(["A"], last, {"A": "s"}, place="town", base=base) == ["A"]


def test_what_a_run_writes_of_rooms_nobody_asked_for_is_put_back(tmp_path):
    bench, jar = {"id": "town.b", "layout": "A", "pos": [1, 2, 3]}, {"id": "town.j", "layout": "B", "pos": [1, 2, 3]}
    tree, shrub, wall = {"id": "town.t", "layout": "quay"}, {"id": "town.s", "layout": "square"}, {"id": "town.w"}
    base = _place(tmp_path, A=[bench], B=[jar], exterior=[wall, tree, shrub])
    (base / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "under": "town.w"}) + "\n")
    stock = tmp_path / "newworld/sources/stock/places/town.json"
    stock.parent.mkdir(parents=True)
    stock.write_text(json.dumps({"containers": [{"ref": "town.j", "space": "B", "gold": 1}], "loose": []}, indent=1) + "\n")
    was_b, was_stock = (base / "spaces/B/refs.jsonl").read_bytes(), stock.read_bytes()
    with asked.alone("town", ["A"], ["quay"], root=tmp_path):
        _place(tmp_path, A=[dict(bench, pos=[9, 9, 9])], B=[], exterior=[dict(wall, pos=[0]), {"id": "town.new", "layout": "quay"}, dict(shrub, pos=[5]), {"id": "town.n2", "layout": "square"}])
        (base / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "under": "town.new"}) + "\n")
        stock.write_text(json.dumps({"containers": [], "loose": []}))
    assert (base / "spaces/B/refs.jsonl").read_bytes() == was_b and stock.read_bytes() == was_stock
    assert json.loads((base / "spaces/A/refs.jsonl").read_text())["pos"] == [9, 9, 9]
    out = [json.loads(x) for x in (base / "spaces/exterior/refs.jsonl").read_text().splitlines()]
    assert sorted(r["id"] for r in out) == ["town.new", "town.s", "town.w"] and not any("pos" in r for r in out)
    paint = [json.loads(x) for x in (base / "paint.jsonl").read_text().splitlines()]
    assert {r["under"] for r in paint} == {"town.w", "town.new"} and len({r["id"] for r in paint}) == 2


def test_the_command_works_on_what_was_never_furnished_and_goes_on_with_what_it_began(tmp_path):
    every = ["A", "B", "C"]
    assert command.opened(tmp_path, [], every, {"A"}, "rooms") == ["B", "C"]
    assert command.opened(tmp_path, ["A"], every, {"A"}, "rooms") == ["A"]
    command.began(tmp_path, ["B"], [])
    assert command.opened(tmp_path, [], every, {"A", "B", "C"}, "rooms") == ["B"]       # its rows are written and its steps are not done
    command.began(tmp_path, ["A"], [])
    command.began(tmp_path, ["B"], [], ended=True)
    assert command.opened(tmp_path, [], every, {"A", "B", "C"}, "rooms") == ["A"]
