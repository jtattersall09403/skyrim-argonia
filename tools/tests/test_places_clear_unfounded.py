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


def test_a_world_thing_is_cleared_where_the_place_took_the_ground_from_under_it():
    bases = {"t:1": {"bounds": [[-50, -50, -40], [50, 50, 900]]}}
    def thing(ref, x, kind="tree"):
        return {"id": ref, "base": "t:1", "kind": kind, "pos": [x, 0.0, 1000.0]}
    after = {0.0: 100.0, 1.0: 990.0, 2.0: 965.0, 3.0: 1400.0, 4.0: 100.0, 5.0: 100.0}
    world = [thing("high", 0.0), thing("hardly moved", 1.0), thing("roots reach", 2.0), thing("buried", 3.0),
             thing("rock", 4.0, "rock"), thing("gone", 5.0)]
    rows = clear.hung(world, {"gone"}, bases, lambda x, y: 1000.0, lambda x, y: after[x])
    assert [r["ref"] for r in rows] == ["high", "rock"]
    assert all(r["why"] in clear.STAGE_WHYS for r in rows)
