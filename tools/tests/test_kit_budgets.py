"""tools/kits/budgets.py: the counting, on made data (the game's files are not on every machine)."""
import struct

from tools.kits import budgets as B


def test_a_texture_head_gives_its_size_and_format():
    b = bytearray(b"DDS " + bytes(144))
    struct.pack_into("<II", b, 12, 1024, 2048)
    b[84:88] = b"DXT5"
    assert B.dds_head(bytes(b)) == (2048, 1024, "BC3")
    assert B.dds_head(b"nothing") is None


def test_a_square_of_cells_counts_every_placed_copy_and_each_texture_once():
    bases = {1: ("STAT", "a"), 2: ("LIGH", 0x400), 3: ("STAT", "marker")}
    mesh = {"a": {"tris": 10, "shapes": 2, "tex": ["t"]}}
    c = B.cost([1, 1, 2, 3, B.OCCLUDER], bases, mesh, lambda t: (2048, 2048, "BC1"))
    assert (c["refs"], c["tris"], c["draws"], c["models"]) == (2, 20, 4, 1)
    assert (c["lights"], c["shadow_lights"], c["occluders"]) == (1, 1, 1)
    assert (c["textures"], c["texture_mb"]) == (1, 3)


def test_the_spread_reads_its_middle_and_its_ninth_tenth():
    assert B.quant(list(range(1, 11)), .5) == 6
    assert B.quant([None, 5], .9) == 5
    assert B.quant([], .5) is None


def test_no_picture_starts_blender_outside_the_admission(monkeypatch, tmp_path):
    from pathlib import Path

    from tools.kits import __main__ as M
    (tmp_path / ".argonia" / "bin").mkdir(parents=True)
    (tmp_path / ".argonia" / "bin" / "heavy").touch()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert M.blender_line("block.py", "x")[0].endswith("bin/heavy")
    for f in Path(M.__file__).parent.glob("*.py"):
        assert f.name == "__main__.py" or "[BLENDER" not in f.read_text(), f.name
