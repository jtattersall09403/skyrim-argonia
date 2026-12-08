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


def _cloth(mark_lum: float, trim: bool = True):
    """An indigo cloth 400 square with a mark in a box at its middle, a bright zigzag trim crossing the ring below."""
    import numpy as np
    from PIL import Image
    a = np.full((400, 400), 60.0)
    rng = np.random.default_rng(0)
    a += rng.normal(0, 2, a.shape)                     # the weave
    a[170:230, 185:215] = mark_lum                     # the mark's stroke
    if trim:
        for x in range(120, 280, 20):
            a[255:265, x:x + 10] = 200.0               # a gold trim inside the ring
    return Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")


def test_a_mark_that_reads_passes_though_a_trim_crosses_the_cloth_round_it():
    from tools.newart.banners import emblem_contrast
    box = [0.4, 0.4, 0.6, 0.6]
    mark, plain, ratio = emblem_contrast(_cloth(180.0), box)
    assert ratio >= 1.5


def test_a_faint_mark_fails():
    from tools.newart.banners import emblem_contrast
    mark, plain, ratio = emblem_contrast(_cloth(66.0, trim=False), [0.4, 0.4, 0.6, 0.6])
    assert ratio < 1.5


def test_the_xanmeer_cloths_mark_reads_in_its_own_surround():
    """The Xanmeer banner's texture is an atlas: its cloth is one piece of the sheet, its trim close round the mark."""
    import pytest
    from PIL import Image
    from tools.newart import banners as B
    f = B.folder() / B.texture_path("xeech-leel-xanmeer")
    st = B.folder() / "stamps.json"
    if not f.exists() or not st.exists():
        pytest.skip("the built banner textures are not in this tree")
    import json
    from tools.places.assets.dds import decode
    im = decode(f.read_bytes()); im = im if isinstance(im, Image.Image) else Image.fromarray(im)
    box = json.loads(st.read_text())["xeech-leel-xanmeer"]["box"]
    assert B.emblem_contrast(im, box)[2] >= 1.5
