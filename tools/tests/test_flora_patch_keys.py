"""The flora-patch stage's reads and its per-cell keys: a change outside what a plant's placing reads stales no plant,
and a change of one cell's inputs re-places that cell alone (tools/newworld/place/patch.py cell_key)."""
import numpy as np

from tools.navmesh import placed, pose
from tools.newworld import rebuild
from tools.newworld.place import patch


def _reads(name):
    return rebuild.Tree().by_name[name].reads


def test_placement_stages_do_not_read_the_navmesh_shard_reader():
    # placed.py holds how the navmesh reads its shards (REACH_ROWS); a plant's placing uses only pose.py
    for name in ("place", "flora-patch", "dressing"):
        assert "src:tools/navmesh/placed.py" not in _reads(name), name
        assert "src:tools/navmesh/pose.py" in _reads(name), name


def test_placed_reexports_pose():
    assert placed.rotation is pose.rotation and placed.world_tris is pose.world_tris
    assert pose.__file__ and any(p.name == "pose.py" for p in placed.ROW_CODE)  # the navmesh rows still key on it


def test_cell_skip_names_are_reads_of_the_stage():
    reads = set(_reads("flora-patch"))
    assert set(patch.CELL_READS_SKIP) <= reads


class _W:
    ox, oy = 0.0, 4096.0 * 8
    grid, build_id = {}, "t"

    def __init__(self):
        self.h = np.zeros((300, 300), np.float32)
        for g in patch.GROUND:
            setattr(self, g, np.zeros((300, 300), np.uint8))


def test_cell_key_moves_with_its_own_ground_only(monkeypatch):
    w = _W()
    monkeypatch.setattr(patch.P, "_W", w)
    monkeypatch.setattr(patch.P, "STEEP_COVER", None)
    monkeypatch.setattr(patch.P, "_R", _Roads())
    a, b = patch.cell_key("c", 2, 4, [], {}), patch.cell_key("c", 5, 4, [], {})
    w.h[(int(w.oy - 4 * 4096) // 128) - 5, int(2 * 4096 // 128) + 5] = 9.0  # inside cell (2, 4)
    assert patch.cell_key("c", 2, 4, [], {}) != a
    assert patch.cell_key("c", 5, 4, [], {}) == b          # three cells east: past its window
    assert patch.cell_key("d", 5, 4, [], {}) != b          # the common inputs move every cell


class _Roads:
    def __init__(self, *xy):
        self.pts = np.array(xy or [(1e7, 1e7)], float)
        self.edge = np.full(len(self.pts), 2.0)


def test_a_new_road_moves_only_the_cells_it_passes(monkeypatch):
    # 2026-12-26: a road joining two places in the east made every patched plant of the province (12,868 cells) stale
    monkeypatch.setattr(patch.P, "_W", _W())
    monkeypatch.setattr(patch.P, "STEEP_COVER", None)
    monkeypatch.setattr(patch.P, "_R", _Roads())
    a, b = patch.cell_key("c", 2, 4, [], {}), patch.cell_key("c", 7, 4, [], {})
    monkeypatch.setattr(patch.P, "_R", _Roads((1e7, 1e7), (2.5 * 4096, 4.5 * 4096)))
    assert patch.cell_key("c", 2, 4, [], {}) != a
    assert patch.cell_key("c", 7, 4, [], {}) == b


def _palette(model=b"nif", tris=1.0, where="Mod A"):
    from types import SimpleNamespace as N
    return N(rec={"1:a.esp": {"model": "tree.nif", "obnd": [0] * 6, "path": where}}, usable={"t"}, dress_ok=set(),
             resolver=N(read=lambda m: model), collision=lambda k: np.full((1, 3, 3), tris))


def test_the_installed_mods_reach_a_cell_only_through_its_plants(monkeypatch):
    monkeypatch.setattr(patch.P, "_W", _W())

    def key(pal, moved=""):
        monkeypatch.setattr(patch.P, "_P", pal)
        monkeypatch.setattr(rebuild.Tree, "digest", lambda self, spec: "moved" if spec == moved else "fixed")
        return patch.common_key()
    a = key(_palette())
    for spec in (*patch.AS_PALETTE, *patch.AS_ROADS):       # a texture mod, an edit to a mesh reader, a road far off
        assert key(_palette(), spec) == a, spec
    assert key(_palette(where="Mod B")) == a
    assert key(_palette(model=b"other")) != a and key(_palette(tris=2.0)) != a
    assert key(_palette(), "src:tools/newworld/place/place.py") != a


def test_what_the_key_reads_otherwise_is_a_read_of_the_stage():
    assert {*patch.AS_PALETTE, *patch.AS_ROADS} <= set(_reads("flora-patch"))


def test_a_kept_cell_that_comes_out_otherwise_moves_none(monkeypatch, tmp_path):
    base, cache = tmp_path / "base", tmp_path / "cache"
    base.mkdir(), cache.mkdir()
    (base / "manifest.json").write_text("{}")
    rows = tmp_path / "patches.jsonl"
    rows.write_text('{"cells": [[2, 4], [7, 4]], "why": "w", "by": "t"}\n')
    far = np.array([[1e7, 1e7, 2.0]])
    monkeypatch.setattr(patch.P, "_init", lambda: None)
    monkeypatch.setattr(patch.P, "_W", _W())
    monkeypatch.setattr(patch.P, "_P", None)
    monkeypatch.setattr(patch.P, "_R", _Roads())
    monkeypatch.setattr(patch.openpad, "lift", lambda *a: 0)
    monkeypatch.setattr(patch, "enumerate_habitats", lambda man: [])
    monkeypatch.setattr(patch, "common_key", lambda recorded=None: "old" if recorded is not None else "new")
    monkeypatch.setattr(patch, "roads_at", lambda head: far)
    monkeypatch.setattr(patch.P, "STEEP_COVER", None)
    for x in (2, 7):
        (cache / f"{patch.cell_key('old', x, 4, [], {}, roads=False)}.json").write_text("[1]")
    monkeypatch.setattr(patch, "replace", lambda *a: [2])
    assert patch.migrate({}, "h", base, rows, cache)["moved"] == 0
    monkeypatch.setattr(patch, "replace", lambda *a: [1])
    assert patch.migrate({}, "h", base, rows, cache)["moved"] == 2
    assert (cache / f"{patch.cell_key('new', 2, 4, [], {})}.json").exists()
