"""The ground under a built place stays through a world run: a road's bed gives way to it, and a move nobody ordered fails
the run (26 Dec 2026: hills and road beds had moved the ground under eleven places, by up to 29 m)."""
import json

import numpy as np
import pytest

from tools.newworld import rebuild
from tools.newworld.world import place_ground as P

ROAD = {(x, y): -80 for x in range(161, 192) for y in range(163, 168)}


def bed(out, verts):
    (out / "roadkit").mkdir(exist_ok=True)
    (out / "roadkit/ground_patches.jsonl").write_text(
        json.dumps({"cell": [5, 5], "verts": [[y - 160, x - 160, d] for (x, y), d in verts.items()]}) + "\n")


@pytest.fixture
def world(tmp_path):
    out, repo = tmp_path / "out", tmp_path / "repo"
    (out / "plugin/land").mkdir(parents=True)
    (out / "plugin/land/manifest.json").write_text(json.dumps({"grid": {"height": 321, "width": 321, "origin_x": 0, "origin_y": 40960}}))
    np.save(out / "plugin/land/limited.npy", np.full((321, 321), 100, np.float32))
    (repo / "newworld/places/p/spaces/exterior").mkdir(parents=True)
    (repo / "newworld/sources/roads").mkdir(parents=True)
    # a hut on the quad whose corner is vertex (165, 165), in cell (5, 5); the road's bed runs along y = 165
    (repo / "newworld/places/p/spaces/exterior/refs.jsonl").write_text(
        json.dumps({"id": "hut", "kind": "building", "pos": [165.5 * 128, 165.5 * 128, 800]}) + "\n")
    before = P.heights(out, repo)
    bed(out, ROAD)
    return out, repo, before


def test_a_bed_under_a_place_fails_and_the_held_ground_stays(world):
    out, repo, before = world
    bad, said = P.compare(before, P.heights(out, repo), 0, 320, ["p"], repo)
    assert bad == ["p"] and "NOT ORDERED" in said[0] and "own land 4" in said[0]
    f = repo / "held.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in P.hold(before, out, ["p"], repo)))
    v = dict(ROAD)
    for k, (d, w) in P.held(f).items():
        v[k] = v.get(k, 0) * (1 - w) + d * w
    bed(out, v)
    now = P.heights(out, repo)
    for a, b in P.under(repo / "newworld/places/p"):
        assert now[320 - b, a] == before[320 - b, a]
    assert now[320 - 165, 185] == before[320 - 165, 185] - 10          # away from the place the bed is as its line asks


def test_the_ground_at_a_laid_road_piece_is_the_roads(world):
    out, repo, before = world
    (out / "plugin/refs/roads").mkdir(parents=True)
    f, piece = out / "plugin/refs/roads/cy+005.jsonl", {"x": 165 * 128, "y": 165 * 128, "z": 720}
    f.write_text(json.dumps(piece) + "\n")
    assert (165, 165) not in {(a, b) for r in P.hold(before, out, ["p"], repo) for a, b, *_ in r["verts"]}
    f.write_text(json.dumps({**piece, "z": 1000}) + "\n")              # a deck clear of the land needs no bed
    assert (165, 165) in {(a, b) for r in P.hold(before, out, ["p"], repo) for a, b, *_ in r["verts"]}


def test_an_order_covers_one_run_and_no_more_than_it_says(world):
    out, repo, before = world
    now = P.heights(out, repo)
    row = {"place": "p", "before": P.digest(before), "up_to_m": 1.15, "vertices": 155, "why": "his road", "under_things": True}
    o = repo / "newworld/sources/ground_ordered.jsonl"
    for change, bad in (({}, []), ({"under_things": False}, ["p"]), ({"vertices": 154}, ["p"]), ({"up_to_m": 1.0}, ["p"]), ({"before": "x"}, ["p"])):
        o.write_text(json.dumps({**row, **change}) + "\n")
        assert P.compare(before, now, 0, 320, ["p"], repo)[0] == bad, change


def test_ground_nobody_ordered_moved_stops_the_run_before_any_place_is_levelled(monkeypatch):
    class T:
        stages, by_name, repo = rebuild.STAGES, {s.name: s for s in rebuild.STAGES}, P.REPO
    said = []
    monkeypatch.setattr(rebuild, "trial", lambda t: False)
    monkeypatch.setattr(rebuild, "ground_moved", lambda t: 1)
    monkeypatch.setattr(rebuild, "level_places", lambda *a, **k: said.append("levelled") or (0, []))
    assert rebuild.world_moved(T(), {"ran": ["esm"], "red": [], "tracked_changes": [" M x"]}) == 1 and not said
