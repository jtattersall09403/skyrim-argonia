"""A kit's model made again under its own name is measured again: its row's bounds are part of the cache's key."""
import json

from tools.places import assets, seat


def test_a_kit_model_made_again_is_measured_again(tmp_path, monkeypatch):
    kit, held = "argonia\\highwater\\holedark.nif", "clutter\\pot.nif"
    f = tmp_path / "footprints.json"
    f.write_text(json.dumps({kit: [[-9, -9, -9], [9, 9, 9]], held: [[0, 0, 0], [1, 1, 1]]}))   # the kit's, of an older shape
    monkeypatch.setattr("tools.navmesh.meshes.own_kit", lambda m: m.startswith("argonia"))
    monkeypatch.setattr(seat, "FOOTPRINTS", f)
    monkeypatch.setattr(seat, "_fp", None)
    monkeypatch.setattr(assets, "mesh_info", lambda m, bounds=None: {"tris": 2, "bounds": bounds})
    for b in ([[-1, 0, 0], [1, 0, 2]], [[-2, 0, 0], [2, 0, 3]]):
        assert seat.model_bounds({"model": kit, "bounds": b}) == b
    assert seat.model_bounds({"model": held, "bounds": [[5, 5, 5], [6, 6, 6]]}) == [[0, 0, 0], [1, 1, 1]]
    assert kit not in json.loads(f.read_text())
