"""A carried static whose mesh another mod overwrites with its shapes in another order (F131: Black Marsh's white
mangrove, whose maker's snow bark lay on GKB Green Trees' branch cards as white planes in Helstrom's crowns)."""
from types import SimpleNamespace

import pytest

from tools.places import own_bases as O

SHIPPED = ["BSX", "BSX_1", "BSX_2", "TundraDriftWood01", "BSX_3", "BSX_4", "TundraDriftWood01:0 - L1_TundraDriftWood01:0",
           "card", "card", "card", "card"]
ALT = [{"shape": n, "index": i, "txst": "Black Marsh.esm:0A53D1", "textures": {"diffuse": "snow.dds"}}
       for n, i in (("BSX_1", 6), ("BSX_2", 7), ("TundraDriftWood01", 8), ("BSX_3", 9), ("BSX_4", 10))] + [
       {"shape": "TundraDriftWood01:0 - L1_TundraDriftWood01:0", "index": 0, "txst": "Black Marsh.esm:1DE97A",
        "textures": {"diffuse": "bark.dds"}}]


def test_a_swap_whose_shape_moved_is_named_and_the_copy_puts_it_back(monkeypatch):
    monkeypatch.setattr("tools.navmesh.nif.Nif", lambda b: SimpleNamespace(shapes=lambda: SHIPPED))
    read = lambda m: b"x"
    moved = O.moved_shapes("Black Marsh.esm:1B32E2", "m.nif", ALT, read)
    assert len(moved) == 6 and sum("lands on 'card'" in m for m in moved) == 4
    drawn = O.alt_tex("Black Marsh.esm:1B32E2", ALT)
    assert O.moved_shapes("Black Marsh.esm:1B32E2", "m.nif", drawn, read) == []
    assert {(a["shape"], a["index"]) for a in drawn} == {(a["shape"], SHIPPED.index(a["shape"])) for a in ALT}


def test_every_reindex_lands_each_row_on_its_shape_in_the_shipped_mesh():
    """Read from the mesh the game loads (skipped where the asset stack is not on this machine)."""
    from tools.places.assets.resolve import default
    from tools.places.draft import io
    try:
        R = default()
    except Exception as e:  # noqa: BLE001 - no asset stack here
        pytest.skip(f"no asset stack: {e}")
    for key, st in O.STATICS.items():
        if not st.get("reindex"):
            continue
        row = io.catalogue_bases({st["copy"]}).get(st["copy"]) or {}
        b = R.read("meshes\\" + str(row.get("model", "")).replace("/", "\\")) if row.get("model") else None
        if not b:
            pytest.skip(f"{st['copy']}: its mesh is not on this machine")
        moved = O.moved_shapes(st["copy"], row["model"], O.alt_tex(st["copy"], row.get("alt_tex")), lambda m: b)
        assert moved == [], moved
