"""The factions' banners (docs/phases/nw-art.md A6): their records, the statics of ours over the held banner model, the
piece index rows a drafter finds, and the worn dye of emblem.py."""
import json
from pathlib import Path

import numpy as np

from tools.places import own_bases
from tools.places.assets.catalogue import descriptor

SPEC = json.loads((Path(__file__).resolve().parents[2] / "newworld/sources/art/faction-banners.json").read_text())


def test_each_banner_a_static_of_ours_with_its_cloth_swapped():
    n = len(SPEC["pieces"])
    assert n >= 9 and [p["id"] for p in SPEC["pieces"][:9]][0] == "archwardens"   # the approved nine come first
    keys = [p["key"] for p in SPEC["pieces"]] + [p["txst"] for p in SPEC["pieces"]]
    others = set(own_bases.STATICS) | set(own_bases.FURNITURE) | set(own_bases.TWINS) | set(own_bases.PACK_STATICS) \
        | set(own_bases.ACTIVATORS) | set(own_bases.WATER) | set(own_bases.MATERIALS)
    assert len(set(keys)) == 2 * n and not set(keys) & others
    for p in SPEC["pieces"]:
        b = own_bases.BANNERS[p["key"]]
        assert b["edid"].startswith("ArgoniaBanner") and b["model"].lower() == own_bases.still_model(p["model"].removeprefix("meshes/"), p["key"]).lower()
        (shape, index, txst), = b["swaps"]
        assert (shape, index) == tuple(SPEC["shape"]) and txst == p["txst"]
        t = own_bases.TEXTURE_SETS[txst]
        assert t["diffuse"] == f"textures/argonia/banners/{p['id']}.dds" and t["normal"] == (p.get("normal") or SPEC["normal"])


def test_a_drafter_reads_whose_it_is_and_where_it_hangs():
    rows = {r["key"]: r for r in own_bases.own_rows()}
    for p in SPEC["pieces"]:
        r = rows[p["key"]]
        assert r["type"] == "STAT" and r["alt_tex"][0]["textures"]["diffuse"].endswith(p["id"] + ".dds")
        text = descriptor(r, "Argonia")
        assert "faction banner" in text and p["faction"] in text and "replaces" in text


def test_a_place_using_a_banner_gets_its_texture_set_and_static():
    key = SPEC["pieces"][2]["key"]
    refs = [{"base": key}, {"base": key}]
    out = own_bases.plan_own(refs, lambda n: "P:" + n, "soulrest")
    kinds = [o["kind"] for o in out]
    assert kinds == ["txst", "modelactivator"]
    st = out[1]
    assert st["edid"] == "ArgoniaBannerLampbearers_Soulrest" and st["swaps"] == [[*SPEC["shape"], out[0]["fk"]]]
    assert out[0]["normal"] == SPEC["normal"] and refs[0]["base"] == st["fk"]


def test_worn_dye_is_fixed_by_its_seed_and_keeps_to_the_mark():
    from tools.newart.emblem import worn
    a = np.zeros((128, 128)); a[40:90, 30:100] = 0.9; a[20:24, 10:120] = 0.9
    lum = 128 + 20 * np.random.default_rng(1).standard_normal((128, 128))
    w = {"warp": 3, "warp_px": 30, "swell": 3, "edge": 1, "fine": 0.5, "fine_px": 8, "patches": 0.5, "patch_px": 40,
         "breaks": 0.5, "bleed": 0.25}
    x, y = worn(a, lum, "lamp", w), worn(a, lum, "lamp", w)
    assert np.array_equal(x, y) and 0 <= x.min() and x.max() <= 1
    assert x[60:70, 50:80].mean() > 0.3                        # the heavy body still reads
    assert x[:10].max() == 0 and x[110:].max() == 0             # nothing far from the mark is dyed
    assert x[40:90, 30:100].std() > a[40:90, 30:100].std()     # no longer an even wash
