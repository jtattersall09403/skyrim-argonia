"""The Hist's sick and dead looks (tools/places/hist_states.py), the texture sets and statics that carry them
(own_bases), and the states that show them at the two places with a Hist (place-story, quest states)."""
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from tools.places import hist_states, own_bases, states

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"


def fixture(size=32) -> Image.Image:
    """A tiny bark-like source: brown with darker stripes, an alpha cut-out in one corner (a crown's leaves)."""
    y, x = np.mgrid[0:size, 0:size]
    r = 90 + 30 * np.sin(x / 3.0)
    a = np.where((x < size // 2) & (y < size // 2), 0, 255)
    return Image.fromarray(np.stack([r, r * 0.7, r * 0.5, a], -1).astype(np.uint8), "RGBA")


def digest(look: str) -> str:
    return hashlib.sha256(hist_states.make(fixture(), look, 7, size=32).tobytes()).hexdigest()[:16]


def test_each_look_is_deterministic_and_differs_from_the_source():
    src = np.asarray(fixture(), np.float32)
    for look in hist_states.LOOKS:
        assert digest(look) == digest(look)
        out = np.asarray(hist_states.make(fixture(), look, 7, size=32), np.float32)
        assert out.shape == src.shape
        assert np.abs(out[..., :3] - src[..., :3]).mean() > 10, look


def test_the_fixture_hashes_are_pinned():
    """A change to a look changes its hash: re-pin tools/tests/fixtures/hist_states_hashes.json on purpose."""
    got = {look: digest(look) for look in hist_states.LOOKS}
    pinned = json.loads((Path(__file__).parent / "fixtures" / "hist_states_hashes.json").read_text())
    assert got == pinned


def test_sick_leaves_are_thinned_and_yellowed():
    src = fixture(64)
    out = np.asarray(hist_states.make(src, "sick_leaves", 3, size=64), np.float32)
    a0 = (np.asarray(src)[..., 3] > 128).mean()
    assert (out[..., 3] > 128).mean() < a0 * 0.7          # about half the crown cut away
    rgb = out[..., :3][out[..., 3] > 128]
    assert (rgb[:, 0] > rgb[:, 2] + 40).mean() > 0.9      # warm yellow-brown, not green


def test_sick_bark_has_dark_lesions_and_dead_bark_is_pale():
    src = fixture(64)
    sick = np.asarray(hist_states.make(src, "sick_bark", 3, size=64), np.float32)[..., :3].mean(-1)
    dead = np.asarray(hist_states.make(src, "dead_bark", 3, size=64), np.float32)[..., :3].mean(-1)
    assert (sick < 40).mean() > 0.05                       # black lesions
    assert dead.mean() > np.asarray(src, np.float32)[..., :3].mean() + 30   # bleached


def test_the_dds_reads_back_as_the_image_with_its_mips():
    im = hist_states.make(fixture(), "sick_bark", 7, size=32)
    raw = hist_states.dds(im)
    assert raw[:4] == b"DDS " and int.from_bytes(raw[28:32], "little") == 6     # 32 .. 1: six levels
    back = Image.open(io.BytesIO(raw))
    back.load()
    assert back.convert("RGBA").tobytes() == im.tobytes()


def test_build_makes_then_keeps(tmp_path):
    class R:
        def read(self, key):
            return hist_states.dds(fixture(16))
    first = hist_states.build(tmp_path, R())
    assert set(first.values()) == {"made"}
    assert set(hist_states.build(tmp_path, R()).values()) == {"kept"}
    assert all((tmp_path / hist_states.FOLDER / o).exists() for o in hist_states.PARAMS)


def test_every_texture_set_names_a_made_output_or_a_source():
    from tools.newart import banners, signs
    made = set(hist_states.PARAMS) | {banners.texture_path(p["id"]) for p in banners.spec()["pieces"]}
    made |= {signs.texture_path(p["id"]) for p in signs.pieces()}   # the made trade signs, from their record
    for k, t in own_bases.TEXTURE_SETS.items():
        if t["diffuse"].startswith("textures/argonia/"):
            assert t["diffuse"] in made, k


def test_the_state_statics_swap_every_shape_of_the_model():
    rows = {r["key"]: r for r in own_bases.own_rows()}
    sick01 = rows[own_bases.HIST_TREE01_SICK]["alt_tex"]
    assert {(a["shape"], a["index"]) for a in sick01} == set(own_bases.TREE01_BARK + own_bases.TREE01_CROWN + own_bases.TREE01_VINES)
    assert all(a["textures"]["diffuse"].startswith("textures/argonia/hist/sick_") for a in sick01)
    dead = own_bases.alt_tex("King of the Murkmire.esp:52D306", [
        {"shape": "cedartree1:1", "index": 3, "txst": "Skyrim.esm:000028", "textures": None, "null_set": True}])
    by = {(a["shape"], a["index"]): a for a in dead}
    assert by[("cedartree1:1", 3)]["textures"]["diffuse"] == "textures/sky/alpha.dds"
    assert by[("Scene Root:16", 0)]["textures"]["diffuse"] == "textures/argonia/hist/dead_bark.dds"


def test_plan_own_writes_the_sets_and_the_swaps():
    n = iter(range(100))
    out = own_bases.plan_own([{"base": own_bases.HIST_TREE04_SICK}, {"base": "King of the Murkmire.esp:551538"},
                              {"base": own_bases.FOUL_POOL}], lambda name: f"P:{next(n):06X}", "x")
    st = {r["edid"]: r for r in out if r["kind"] == "static"}
    sets = {r["fk"]: r for r in out if r["kind"] == "txst"}
    sick = st["ArgoniaHistTree04Sick_X"]
    assert "clear" not in sick and [s[:2] for s in sick["swaps"]] == [["2 0", 0], ["Plane.001", 1]]
    assert sets[sick["swaps"][0][2]]["normal"].endswith("crackedbark_n.dds")
    assert st["ArgoniaHistTree04Dead_X"]["clear"] in sets
    assert any(r["kind"] == "water" and r["edid"] == "ArgoniaHistSapFoulWater_X" for r in out)


def test_each_hist_place_shows_sick_healed_and_dead():
    for place, sick, living, dead in (
            ("jal-veesa", "jal-veesa.STATE.SICKHIST", "jal-veesa.7SWK29SQSJ276Q5JVM1M6FCTK4", "jal-veesa.STATE.DEADHIST"),
            ("outpost-m6-m66", "outpost-m6-m66.TF70YOUNGHISTSICK", "outpost-m6-m66.TF70YOUNGHIST",
             "outpost-m6-m66.TF70YOUNGHISTDEAD")):
        pdir = PLACES / place
        assert states.faults(pdir) == []
        st = states.load(pdir)
        shown = {s["id"]: set(states.resolve(pdir, s["id"])["shown"]) for s in st}
        hidden = {s["id"]: set(states.resolve(pdir, s["id"])["hidden"]) for s in st}
        start = states.default(st)["id"]
        healed = next(s["id"] for s in st if s["id"] == "hist-healed")
        gone = next(s["id"] for s in st if s["id"] == "hist-dead")
        assert sick in shown[start] and living in hidden[start] and dead in hidden[start]
        assert living in shown[healed] and sick in hidden[healed] and dead in hidden[healed]
        assert dead in shown[gone] and sick in hidden[gone] and living in hidden[gone]
