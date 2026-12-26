"""A thing that stands through a wall of its room is found in the place files, and only its room is placed again."""
import json

import numpy as np
import pytest

pytest.importorskip("embreex")
from tools.places import draft_bundle, layout
from tools.places.placing import walled as W
from tools.places.placing.geom import box


@pytest.fixture
def room(monkeypatch):
    shapes = {"planks": box(-0.5, -0.1, 0.0, 0.5, 0.1, 0.2), "wall": box(0.0, -3.0, 0.0, 0.1, 3.0, 3.0), "tall": np.array([[[0.05, -9, -1], [0.05, 9, -1], [0.05, 0, 9]]], float), "chest": box(-0.3, -0.3, 0.0, 0.3, 0.3, 0.6),
              "mist": box(-5, -5, 0, 5, 5, 2), "bunch": box(-0.1, -0.1, 0, 0.1, 0.1, 0.5), "floor": box(-5, -5, -0.2, 5, 5, 0.0), "roof": box(-5, -5, 2.0, 5, 5, 2.2)}
    monkeypatch.setattr(W, "drawn", lambda b: shapes[b].reshape(-1, 3, 3) * 70)
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {b: {"edid": b, "model": ("effects/" if b == "mist" else "a/") + b, "kind": "plant" if b == "bunch" else "static"} for b in shapes})
    monkeypatch.setattr(layout, "architecture", lambda p, t: p["edid"] in ("wall", "tall", "floor", "roof", "mist"))
    monkeypatch.setattr(W, "hanging", lambda: {"bunch": "a bunch"})
    for f in (W.free,):
        f.cache_clear()
    yield lambda *of: [dict(id=f"p.{b}{n}", base=b, pos=[v * 70 for v in at], **({"layout": "R"} if b in ("chest", "bunch", "planks") else {})) for n, (b, *at) in enumerate(of)]
    W.free.cache_clear()


def through(rows):
    return [r["id"] for r, _n, _w in W.through(rows)]


def test_a_chest_in_a_wall_is_found_and_one_against_it_is_not(room):
    assert through(room(("wall", 0, 0, 0), ("floor", 0, 0, 0), ("chest", 0.1, 0, 0))) == ["p.chest2"]
    assert through(room(("wall", 0, 0, 0), ("floor", 0, 0, 0), ("chest", 0.41, 0, 0))) == []


def test_a_tall_thin_face_is_no_more_missed_than_another(room):
    assert through(room(("tall", 0, 0, 0), ("chest", 0.1, 0, 0))) == ["p.chest1"]


def test_a_thing_a_wall_made_again_cuts_is_moved_the_least_way_clear_with_what_lies_on_it(room, tmp_path, monkeypatch):
    """Gideon's rooms came back with walls a centimetre in and other benches in the ring: 33 things stood through them."""
    rows = room(("wall", 0, 0, 0), ("floor", 0, 0, 0), ("chest", 0.35, 0, 0), ("chest", 0.35, 0.65, 0), ("bunch", 0.4, 0, 0.55))
    assert [q["id"] for q in W.laden(rows, rows[2])] == ["p.bunch4"]
    x, y, z = W.eased(rows, rows[2], [rows[4]])
    assert 0.04 <= x <= 0.09 and abs(y) < 0.05 and z == 0          # out of the wall, not into the chest beside it
    f = tmp_path / "newworld/places/town/spaces/R/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    monkeypatch.setattr(W, "stood", lambda g: [json.loads(q) for q in g.read_text().splitlines()])
    monkeypatch.setattr(W, "__file__", str(tmp_path / "a/b/c/walled.py"))
    W.ease("town", ["R"])
    now = [json.loads(q) for q in f.read_text().splitlines()]
    assert through(now) == [] and now[4]["pos"][0] - rows[4]["pos"][0] == pytest.approx(now[2]["pos"][0] - rows[2]["pos"][0], abs=0.02)
    assert now[3]["pos"][1] == rows[3]["pos"][1]


def test_a_shell_made_again_has_its_room_read_again(tmp_path, monkeypatch):
    from tools.places import kit_intake
    (tmp_path / "atlas").mkdir()
    for n in ("city.json", "city0.bin"):
        (tmp_path / "atlas" / n).write_text("a")
    monkeypatch.setattr(kit_intake, "room_dir", lambda place, room: tmp_path)
    was = W.shell("town", "R")
    (tmp_path / "atlas/city0.bin").write_text("another bench")
    assert W.shell("town", "R") != was


def test_mist_is_no_wall_and_a_bunch_hangs_by_its_top(room):
    assert through(room(("floor", 0, 0, 0), ("mist", 0, 0, 0), ("chest", 0, 0, 0))) == []
    assert through(room(("roof", 0, 0, 0), ("bunch", 0, 0, 1.58))) == []
    assert through(room(("roof", 0, 0, 0), ("bunch", 0, 0, 1.75))) == ["p.bunch1"]


def test_a_fallen_plank_is_of_the_wreck_and_lies_in_its_walls(room):
    assert through(room(("wall", 0, 0, 0), ("planks", 0, 0, 1))) == []


def test_only_the_room_at_fault_is_placed_again(tmp_path, monkeypatch):
    from tools.places.placing import rooms
    monkeypatch.setattr(W.Path, "home", staticmethod(lambda: tmp_path))
    log = tmp_path / ".argonia/scratch/furnish/town/rooms.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text("".join(json.dumps(dict(room=n, stamp="a.b", verdict="clear", written=True)) + "\n" for n in ("A", "B")))
    W.send_back("town", ["B"])
    W.send_back("town", ["B"])
    said = [json.loads(q) for q in log.read_text().splitlines()]
    last = {r["room"]: r for r in said}
    assert len(said) == 3 and rooms.stale(last["B"], "a.b", keep=True) and not rooms.stale(last["A"], "a.b", keep=True)
