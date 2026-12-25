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


def test_a_copys_row_names_the_clear_set_only_where_its_maker_names_none(monkeypatch):
    """F031: every row of the reindexed copies took our clear set (the writer resolved the maker's sets against our
    masters only) and the shapes drew flat black; the read-back fails a cleared row whose maker names a real set."""
    import struct
    from types import SimpleNamespace

    from tools.places import check

    def mods(rows):
        b = struct.pack("<I", len(rows))
        for name, ix, tx in rows:
            b += struct.pack("<I", len(name)) + name.encode() + struct.pack("<Ii", tx, ix)
        return b
    clear = SimpleNamespace(sig="TXST", formid=7, edid="ArgoniaClearTextureSet_P", all=lambda s: [])
    copy = SimpleNamespace(sig="STAT", formid=9, edid="ArgoniaRockShipped_P",
                           all=lambda s: [mods([("Decal", 0, 7), ("L1_Rocks:0", 2, 7), ("L1_Rocks:1", 3, 8)])])
    pl = SimpleNamespace(records=lambda sig=None: [r for r in (clear, copy) if sig is None or r.sig == sig])
    monkeypatch.setattr("tools.argonia_world.esm.Plugin.read", lambda esp, sigs=None: pl)
    maker = {"K": [{"shape": "Decal", "index": 0, "null_set": True, "textures": None},
                   {"shape": "L1_Rocks:0", "index": 1, "textures": {"diffuse": "cave08.dds"}},
                   {"shape": "L1_Rocks:1", "index": 2, "textures": {"diffuse": "cave08.dds"}}]}
    own = [{"kind": "static", "copy": "K", "clear": "c", "edid": "ArgoniaRockShipped_P"}]
    bad = check.copy_textures_cleared(own, "x.esp", maker=lambda k: maker[k])
    assert len(bad) == 1 and "L1_Rocks:0 #2 names our clear set" in bad[0]


def test_a_base_of_ours_with_no_row_is_refused_at_the_plan():
    """A kit's refs without its kit_statics rows planned clean and stopped the writer minutes later (2026-12-25)."""
    import pytest
    from tools.places import own_bases
    with pytest.raises(ValueError, match="no row of ours makes ArgoniaOwn.esp:0FFFFF"):
        own_bases.plan_own([{"base": "ArgoniaOwn.esp:0FFFFF"}], lambda n: "P:" + n, "camp")


def test_a_static_of_ours_copies_a_record_of_the_model_its_row_shows():
    """The studio draws the row's own model and the game the copied record's: a wrong copy key stood a 24 m mud tower
    where the studio showed Highwater's boat."""
    from tools.places.draft import io
    if not io.CATALOGUE.exists():
        pytest.skip("no asset catalogue on this machine")
    rel = lambda m: m.lower().replace("\\", "/").removeprefix("meshes/")
    rows = io.catalogue_bases({s["copy"] for s in O.STATICS.values() if s.get("copy")})
    wrong = [(k, s["copy"]) for k, s in O.STATICS.items() if s.get("copy") and s.get("model") and s["copy"] in rows
             and rel(rows[s["copy"]]["model"]) != rel(s["model"])]
    assert wrong == []


def test_a_static_over_a_model_only_pack_is_made_from_its_model_with_its_swaps():
    refs = [{"id": "p.BOAT", "base": O.PLAIN_BOAT}]
    rows = O.plan_own(refs, lambda n: f"ArgoniaNWPlaces.esp:{abs(hash(n)) % 0xFFFFFF:06X}", "p")
    boat = next(r for r in rows if r["edid"].startswith("ArgoniaPlainBoat"))
    assert boat["kind"] == "modelstatic" and boat["model"] == O.STATICS[O.PLAIN_BOAT]["model"] and "copy" not in boat
    assert boat["swaps"][0][:2] == ["Shipwoodside-carved", 0] and refs[0]["base"] == boat["fk"]
