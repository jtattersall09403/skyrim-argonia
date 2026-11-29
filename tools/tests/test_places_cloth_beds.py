"""The beds without fur (own_bases.BEDS): copies of held bed furniture whose pelt parts wear a held cloth. Each is the
source's record field for field but for its key, editor id and the swapped parts' textures; its texture sets resolve in
the load order; the catalogue carries it; the swap pass offers it for a bed by wealth band."""
import os
from pathlib import Path

import pytest

from tools.places import own_bases, swap

DATA = Path(os.environ.get("ARGONIA_DATA", Path.home() / "games" / "skyrimse" / "Data"))
HAVE_GAME = (DATA / "Skyrim.esm").exists()


def test_every_bed_swaps_only_its_cover_parts_to_a_cloth_set_with_the_cloths_own_normal():
    cloth_sets = {k for k, *_ in own_bases.BED_CLOTHS.values()}
    assert own_bases.CLEAR_TXST in cloth_sets
    for k, b in own_bases.BEDS.items():
        assert b["swaps"], k
        for shape, index, txst in b["swaps"]:
            assert txst in cloth_sets
            t = own_bases.TEXTURE_SETS[txst]
            assert "pelt" not in (t.get("normal") or "") and "pelt" not in t["diffuse"]
            assert ("BedPelt01" in shape) or shape.endswith(":6"), (k, shape)
        assert b["wealth"] in swap.BANDS and (b["wealth"] == "poor") == (b["cloth"] == "Bare") and b["size"] in ("single", "double")
        assert b["model"] in own_bases.FUR_BED_MODELS


def test_keys_are_unique_and_clear_of_our_other_bases():
    keys = list(own_bases.BEDS) + list(own_bases.TEXTURE_SETS) + list(own_bases.STATICS) + list(own_bases.TWINS)
    assert len(keys) == len(set(keys))


def test_each_band_offers_two_or_three_cloths_in_single_and_double():
    for band in ("rich", "middle"):
        for size in ("single", "double"):
            cloths = {b["cloth"] for b in own_bases.BEDS.values() if b["wealth"] == band and b["size"] == size}
            assert len(cloths) >= 2, (band, size)
    assert {g["wealth"] for g in own_bases.HELD_BEDS.values()} >= {"rich", "poor"}


def test_plan_writes_the_cloth_texture_set_once_and_points_the_bed_at_it():
    a, b = "ArgoniaOwn.esp:000A48", "ArgoniaOwn.esp:000A4C"   # two beds in the same cloth
    refs = [{"base": a}, {"base": b}, {"base": a}]
    rows = own_bases.plan_own(refs, lambda n: f"P.esp:{abs(hash(n)) % 0xFFFFFF:06X}", "test-place")
    txst = [r for r in rows if r["kind"] == "txst"]
    furn = [r for r in rows if r["kind"] == "furniture"]
    assert len(txst) == 1 and len(furn) == 2
    assert all(s[2] == txst[0]["fk"] for f in furn for s in f["swaps"])
    assert {f["copy"] for f in furn} == {own_bases.BEDS[a]["copy"], own_bases.BEDS[b]["copy"]}
    assert {r["base"] for r in refs} == {f["fk"] for f in furn}


def test_catalogue_rows_carry_the_cloth_as_alternate_textures():
    rows = {r["key"]: r for r in own_bases.own_rows()}
    for k, b in own_bases.BEDS.items():
        r = rows[k]
        assert r["type"] == "FURN" and r["model"] == b["model"]
        assert [(a["shape"], a["index"]) for a in r["alt_tex"]] == [(s, i) for s, i, _ in b["swaps"]]


def test_the_swap_pass_reads_held_fur_beds_as_fur_and_ours_as_not():
    for k, b in own_bases.BEDS.items():
        assert swap.culture({"key": k, "model": b["model"], "edid": b["edid"], "plugin": own_bases.PLUGIN}) != "fur"
        assert swap.culture({"key": b["copy"], "model": b["model"], "edid": "x", "plugin": "King of the Murkmire.esp"}) == "fur"


def test_graded_beds_offer_the_bands_size_first():
    bases = {r["key"]: r for r in own_bases.own_rows()}
    double = {"key": "x", "bounds": [[-116, -94, 0], [119, 89, 74]], "edid": "Bed"}
    got = swap.graded_beds(double, bases, "middle")
    assert got and all(r["wealth"] == "middle" for r in got)
    assert got[0]["bed"] == "double"
    poor = {r["key"] for r in swap.graded_beds(double, bases, "poor")}
    assert poor and all(k == own_bases.HAMMOCK_BED or own_bases.BEDS[k]["cloth"] == "Bare" for k in poor)
    # the same model in another cloth is a candidate; the same look is not
    orig = dict(bases["ArgoniaOwn.esp:000A48"], key="ArgoniaOwn.esp:000A48")
    pool = [bases["ArgoniaOwn.esp:000A49"], bases["ArgoniaOwn.esp:000A48"]]
    assert [r["key"] for r in swap.rank(orig, pool)] == ["ArgoniaOwn.esp:000A49"]


@pytest.mark.skipif(not HAVE_GAME, reason="needs the game's and the mods' files (the build machine)")
def test_texture_sets_resolve_in_the_load_order():
    assert own_bases.texture_files_missing() == []


@pytest.mark.skipif(not HAVE_GAME, reason="needs the game's and the mods' plugins and the C# tool (the build machine)")
def test_each_bed_is_its_source_field_for_field():
    got = own_bases.furniture_check()
    assert len(got) == len(own_bases.FURNITURE)
    model_file = {f["edid"]: f.get("model_file") for f in own_bases.FURNITURE.values()}
    for r in got:
        assert r["fields_equal"], r
        if model_file[r["edid"]]:   # the hammock bed: another model with the same sleep markers
            assert r["model_file"].replace("\\", "/").lower().endswith(model_file[r["edid"]]), r
        else:
            assert r["model_file_equal"] and r["model_data_equal"] and r["other_alt_equal"], r
        assert r["unmasked_equal"] is False, r          # the comparison sees the editor id: it is not blind
        assert r["markers"] >= 1, r                     # someone can lie in it
    by = {r["edid"]: r for r in got}
    for b in own_bases.BEDS.values():
        assert sorted(map(tuple, by[b["edid"]]["swaps"])) == sorted(map(tuple, b["swaps"]))
