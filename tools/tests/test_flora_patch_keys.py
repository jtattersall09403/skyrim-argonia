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
    a, b = patch.cell_key("c", 2, 4, [], {}), patch.cell_key("c", 5, 4, [], {})
    w.h[(int(w.oy - 4 * 4096) // 128) - 5, int(2 * 4096 // 128) + 5] = 9.0  # inside cell (2, 4)
    assert patch.cell_key("c", 2, 4, [], {}) != a
    assert patch.cell_key("c", 5, 4, [], {}) == b          # three cells east: past its window
    assert patch.cell_key("d", 5, 4, [], {}) != b          # the common inputs move every cell
