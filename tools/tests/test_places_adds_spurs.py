"""An added door gets a spur to the network only when no walk starts from it already (a hand-laid walk stands)."""
from types import SimpleNamespace

from tools.places.draft import adds


def _st(paths):
    return SimpleNamespace(place_id="p", files={"paths": paths})


def test_a_door_with_its_own_walk_gets_no_spur():
    walk = {"id": "p.walk", "kind": "path", "from": "p.door1", "points": [[0, 0], [500, 0]]}
    street = {"id": "p.street", "kind": "street", "points": [[0, 800], [900, 800]]}
    st = _st([walk, street])
    doors = [{"id": "p.door1", "door": {"arrival": [0, 0, 0]}}, {"id": "p.door2", "door": {"arrival": [100, 700, 0]}}]
    adds.spurs(st, doors, log=lambda *_: None)
    ids = {p["id"] for p in st.files["paths"]}
    assert "p.path.add.door1" not in ids          # its own walk serves it
    assert "p.path.add.door2" in ids              # nothing starts from it: a spur to the nearest walk


def test_an_added_landmark_keeps_its_flags_through_the_add_stage():
    """A `draft.add` row's own `flags` (a landmark's visible_when_distant) stand on the row it places; a room's door
    is persistent besides."""
    dec = {"add": [{"key": "1", "base": "M:01", "kind": "building", "pos": [0, 0, 10], "space": "R",
                    "flags": ["visible_when_distant"], "why": "a landmark"},
                   {"key": "2", "base": "M:02", "kind": "door", "pos": [5, 5, 0], "space": "R",
                    "flags": ["visible_when_distant"], "room": {"copy_of": "s/c"}, "why": "a door"}]}
    got = {r["base"]: r for _, r in adds.rows("p", dec, {})}
    assert got["M:01"]["flags"] == ["visible_when_distant"]
    assert got["M:02"]["flags"] == ["persistent", "visible_when_distant"]
