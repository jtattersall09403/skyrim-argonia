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
