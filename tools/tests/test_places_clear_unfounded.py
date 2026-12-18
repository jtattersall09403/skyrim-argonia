"""The draft check fails a clear row that says its plant stands inside a placed footprint while no placed thing or
street is anywhere near it (rows taken from another run's output, outposts m11 and m13, 2026-12-18)."""
from tools.places.draft import clear

BASES = {"h:1": {"bounds": [[-200, -200, 0], [200, 200, 400]]}}
HUT = {"id": "p.hut", "base": "h:1", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0}


def row(ref, x):
    return {"base": "x:1", "pos": [x, 0.0, 0.0], "by": "draft", "why": "inside a placed footprint", "ref": ref}


def test_a_footprint_row_far_from_every_placed_thing_fails():
    rows = [row("in", 50.0), row("near", 400.0), row("far", 1400.0),
            dict(row("owner", 1400.0), by="owner")]
    bad = clear.unfounded(rows, [HUT], BASES, [])
    assert len(bad) == 1 and "far" in bad[0]


def test_a_street_explains_a_row():
    assert clear.unfounded([row("far", 1400.0)], [HUT], BASES, [{"points": [[1400.0, 100.0, 0.0]]}]) == []
