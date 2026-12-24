"""A paint row whose land texture the land table lacks is refused by the draft check; the world's own ground
materials are in the table whether or not a bundle's cells use them (the kit's earth track, 2026-12-19)."""
import json

from tools.places.assets import land
from tools.places.draft.check import unknown_paint


def test_a_paint_row_with_a_texture_we_do_not_hold_is_refused(tmp_path):
    (tmp_path / "paint.jsonl").write_text(json.dumps({"id": "paint.0001", "texture": "X.esm:000001"}) + "\n"
                                          + json.dumps({"id": "paint.0002", "texture": "Y.esm:000002"}) + "\n")
    bad = unknown_paint(tmp_path, known={"Y.esm:000002"})
    assert len(bad) == 1 and "X.esm:000001" in bad[0]


def test_the_worlds_road_materials_are_land_textures_we_hold():
    w = land.world_ltex()
    edids = {r["edid"] for r in w.values()}
    assert {"ANW_Ground_earth_track", "ANW_Ground_mud_track", "ANW_Ground_gravel_track"} <= edids
    assert w["ArgoniaNewWorld.esm:000967"]["diffuse"] == "textures/landscape/tundra02.dds"


def test_the_grassless_twin_of_every_ground_can_be_painted():
    """Paving needs a ground with no grass: the world's `~nograss` twins, drawn as the texture they are the twin of."""
    from tools.places.assets import land
    w = {v["edid"]: v["diffuse"] for v in land.world_ltex().values()}
    twins = [e for e in w if e.endswith("~nograss")]
    assert len(twins) > 10 and all(w[e] == w[e[:-8]] for e in twins if e[:-8] in w)
