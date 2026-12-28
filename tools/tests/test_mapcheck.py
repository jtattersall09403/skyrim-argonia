"""The world map's own files are read for its trees, buildings and roads (tools/newworld/world/mapcheck.py)."""
import json

import numpy as np

from tools.newworld.world import farheight, mapcheck


def quad(x, y, w, z=0.0, h=900.0):
    return [(x - w / 2, y, z), (x + w / 2, y, z), (x - w / 2, y, z + h), (x + w / 2, y, z + h)]


def tiles(monkeypatch, tmp_path, verts):
    """One LOD16 block file of those vertices (none: no file)."""
    f = tmp_path / "W.16.0.0.bto"
    f.write_bytes(b"x")
    monkeypatch.setattr(farheight, "bto", lambda raw: np.array(verts, float))
    return {(0, 0): f} if verts else {}


def test_a_map_without_its_leafy_trees_fails(monkeypatch, tmp_path):
    trees = {(0, 0): [{"edid": "Oak", "x": 1000.0 * i, "y": 500.0, "z": 0.0, "scale": 1.0} for i in range(1, 11)]}
    full = [v for t in trees[0, 0] for v in quad(t["x"], t["y"], 400.0)]
    assert not mapcheck.trees_fault(trees, tiles(monkeypatch, tmp_path, full), {"oak": 400.0})
    # the trees at LOD4 alone, as the map had them: no file, or a file of cliffs
    assert mapcheck.trees_fault(trees, {}, {"oak": 400.0})
    assert mapcheck.trees_fault(trees, tiles(monkeypatch, tmp_path, [(3000.0, 9000.0, 0.0)] * 50), {"oak": 400.0})
    assert mapcheck.trees_fault({}, {}, {})                          # nothing looked for is no pass


def test_a_map_without_a_places_buildings_fails_naming_them(monkeypatch, tmp_path):
    hall = {"edid": "Hall", "model": "hall.nif", "tris": 100, "at": (5000.0, 5000.0), "z": 0.0, "off": 0.0, "reach": 800.0, "low": 0, "high": 700}
    verts = [(4500.0 + 10 * i, 5000.0, 7.0 * i) for i in range(100)]
    assert not mapcheck.buildings_fault([hall], tiles(monkeypatch, tmp_path, verts))
    got = mapcheck.buildings_fault([hall], tiles(monkeypatch, tmp_path, [(60000.0, 100.0, 0.0)] * 100))
    assert len(got) == 1 and "Hall" in got[0]


def test_a_road_as_pale_as_its_ground_is_not_on_the_map():
    from tools.newworld import maproads
    cover = np.zeros((64, 64))
    cover[30, :] = 0.9
    for shade in (0.4, 0.15):
        ground = np.full((64, 64, 3), shade)
        assert not mapcheck.road_reads(*mapcheck.road_tone(ground, cover)[1:])
        assert mapcheck.road_reads(*mapcheck.road_tone(maproads.emphasise(ground, cover), cover)[1:])
    assert not mapcheck.road_reads(0.6, 0.15)                        # a dark line on dark ground is not seen in the game


def test_a_leafy_kind_absent_from_the_map_or_in_anothers_leaves_fails_by_name(monkeypatch, tmp_path):
    trees = {(0, 0): [{"edid": e, "x": 1000.0 * i, "y": y, "z": 0.0, "scale": 2.0} for e, y in (("Oak", 500.0), ("Ash", 9000.0)) for i in range(1, 6)]}
    wide, tex = {"oak": 400.0, "ash": 400.0}, {"oak": "textures\\oak.dds", "ash": "textures\\ash.dds"}
    at = {"textures\\oak.dds": ("textures\\atlas.dds", 0.0, 0.0, 0.5, 0.5), "textures\\ash.dds": ("textures\\atlas.dds", 0.5, 0.0, 1.0, 0.5)}

    def run(shapes):
        monkeypatch.setattr(mapcheck, "shapes", lambda raw: [(np.array([v for t in trees[0, 0] if t["edid"] in ks for v in quad(t["x"], t["y"], 800.0)], float),
                                                              np.array([uv] * 4 * 5 * len(ks), float), "textures\\atlas.dds") for ks, uv in shapes])
        return mapcheck.kinds_fault(trees, tiles(monkeypatch, tmp_path, [(0.0, 0.0, 0.0)]), wide, tex, at, tmp_path / "kinds.txt")
    assert not run([(("Oak",), (0.2, 0.2)), (("Ash",), (0.7, 0.2))])
    assert (tmp_path / "kinds.txt").read_text().splitlines()[1] == "Oak\t5\t5\t5\t5"
    got = run([(("Oak",), (0.2, 0.2))])
    assert len(got) == 1 and "Ash" in got[0]
    assert "wear" in run([(("Oak", "Ash"), (0.2, 0.2))])[0]         # the ash drawn with the oak's leaves
    assert len(mapcheck.kinds_fault(trees, {}, wide, tex, at, None)) == 2


def test_a_leafy_tree_in_crossed_cards_or_without_its_crown_fails(monkeypatch, tmp_path):
    from tools.newworld.world import farland, maptrees
    (tmp_path / "crowns").mkdir()
    (tmp_path / "export").mkdir()
    (tmp_path / "export/LODGen_SSE_Export_W.txt").write_text("x")
    roof = [[-300, -300, 500], [300, -300, 500], [300, 300, 500], [-300, 300, 500], [0, 0, 800]]
    (tmp_path / "crowns/crowns.json").write_text(json.dumps({"kinds": {"oak": {"points": roof, "roof": 5}}}))
    trees = {(0, 0): [{"edid": "Oak", "x": 1500.0 * i, "y": 500.0, "z": 0.0, "scale": 1.0} for i in range(1, 11)]}
    rows = [["k"] * 9 + ["Oak", "", "", "oak.nif", "a.dds", "a.dds", "meshes\\argonia\\maptrees\\oak.nif"]]
    monkeypatch.setattr(farland, "read_export", lambda f: ([], rows))
    f = tmp_path / "W.16.0.0.bto"
    f.write_bytes(b"x")
    worn = np.array([np.array(p) + (t["x"], t["y"], 0) for t in trees[0, 0] for p in roof], float)
    held = [(worn, None, maptrees.TEXTURE)]
    monkeypatch.setattr(mapcheck, "shapes", lambda raw: held)
    assert not mapcheck.crowns_fault(trees, {(0, 0): f}, tmp_path, tmp_path / "kinds.txt")
    held[0] = (worn, None, "textures\\terrain\\lodgen\\oak.dds")                 # there, but not in its crown
    assert any("Oak" in x for x in mapcheck.crowns_fault(trees, {(0, 0): f}, tmp_path, None))
    held[0] = (worn, None, maptrees.TEXTURE)
    rows[0][15] = "a.dds"
    assert any("crossed cards" in x for x in mapcheck.crowns_fault(trees, {(0, 0): f}, tmp_path, None))


def test_a_leaning_mast_is_looked_for_where_it_leans():
    s = mapcheck.stood([0.0, 0.0, 100.0], [1.5708, 0.0, 0.0], 1.0, [-10, -10, 0, 10, 10, 1000])
    assert s["off"] + s["reach"] > 990 and s["high"] < 20


def test_a_built_place_with_nothing_on_the_map_or_its_hist_left_off_fails_by_name():
    built = {"a": (0.0, 0.0, 100.0), "b": (50000.0, 0.0, 100.0)}
    refs = [{"mask": "P.esp;00000901", "base": "x", "model": "argonia\\trees\\Hist trees\\HistTree01.nif", "obnd": [-900, -900, 0, 900, 900, 1700], "scale": 1.0,
             "pos": [10.0, 10.0, 0.0], "edid": "Hist"}]
    doc = {"stand_ins": [], "bases": [{"cls": "place", "source": "places:x", "edid": "Hist", "mech": "none", "why": "over", "lod16": False, "magnitude": 3000}]}
    hall = {"edid": "Hall", "model": "hall.nif", "spot": (5.0, 5.0)}
    got = mapcheck.places_fault(built, refs, doc, [hall], [])
    assert len(got) == 2 and "b is not on the map" in got[0] and "a: 1 of Hist" in got[1]
    doc["stand_ins"] = [{"ref": "p.esp:000901", "pos": [10.0, 10.0, 0.0]}]
    assert len(mapcheck.places_fault(built, refs, doc, [hall, {**hall, "spot": (50000.0, 5.0)}], [])) == 0
    assert "a is not on the map" in mapcheck.places_fault(built, refs, doc, [hall], ["Hall (hall.nif) at 5, 5: 0 vertices"])[0]
