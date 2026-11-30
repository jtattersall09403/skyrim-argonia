"""The world's road under a place as its built ground shows it: the place's own paint laid over the world's."""
import json

from tools.places import ways

ROAD, MUD = "W.esm:000001", "W.esm:000002"


def world():
    # a road along x = 1024 (vertex column 8) in cell (0, 0), full share
    rp = ways.RoadPaint({(8, j): 1.0 for j in range(0, 33)})
    rp.road = {ROAD}
    return rp


def mud_over(x, y, size=200, texture=MUD):
    return {"id": "paint.0001", "texture": texture, "brush": "hard", "size": size, "strength": 1.0,
            "points": [[x, y, 1.0]]}


def test_a_bed_the_place_paints_out_is_no_bed_and_the_rest_of_the_road_stays():
    got = world().painted([mud_over(1024, 2048)])
    assert got.at(1024, 2048) < ways.ROAD_SHARE          # mud laid over the road where the town stands
    assert got.at(1024, 3584) == 1.0                     # the road beyond the paint is the world's
    assert world().painted([]).at(1024, 2048) == 1.0


def test_what_the_place_paints_in_a_road_texture_is_its_own_square_not_the_worlds_road():
    """A town square or street the place paints in the road's texture is the place's own ground: its stalls and
    benches stand on it by design, and the check judges pieces only against the world's road."""
    got = world().painted([mud_over(2560, 2048, texture=ROAD)])
    assert got.at(2560, 2048) == 0 and world().at(2560, 2048) == 0


def test_road_paint_reads_the_places_paint_file(tmp_path):
    cells = {"ltex": {ROAD: {"edid": "ANW_Ground_track_a"}, MUD: {"edid": "ANW_Ground_mud"}},
             "cells": [{"cell": [0, 0], "layers": [{"quad": "BottomLeft", "layer": -1, "tex": ROAD}]}]}
    g = tmp_path / "bundles" / "ground.p" / "spaces" / "exterior"
    g.mkdir(parents=True)
    (g / "terrain.json").write_text(json.dumps(cells))
    (tmp_path / "places" / "p").mkdir(parents=True)
    assert ways.road_paint("p", tmp_path / "bundles", tmp_path / "places").at(512, 512) == 1.0
    (tmp_path / "places" / "p" / "paint.jsonl").write_text(json.dumps(mud_over(512, 512, 400)) + "\n")
    assert ways.road_paint("p", tmp_path / "bundles", tmp_path / "places").at(512, 512) < ways.ROAD_SHARE
