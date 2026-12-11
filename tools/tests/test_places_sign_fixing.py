"""signhang.sign_faults: every sign set meets a wall, post or the ground by its real triangles; its pieces meet one
another; a blade sign clears a walker's head; a banner's cloth through its sway (read from its animation) clears the
ground and every solid it does not hang by. And the rod of a flat hanging fitted to its cloth's width."""
import math
import struct

import numpy as np
import pytest

from tools.places import signhang as sh


def box(x0, x1, y0, y1, z0, z1) -> np.ndarray:
    c = np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4),
         (1, 5, 7), (1, 7, 3)]
    return c[np.array(f)]


def sheet(w=90.0, h=186.0) -> np.ndarray:
    """A plumb cloth in the model's YZ plane, its top edge at z 0."""
    a, b, c, d = [0, -w / 2, 0], [0, w / 2, 0], [0, w / 2, -h], [0, -w / 2, -h]
    return np.array([[a, b, c], [a, c, d]], float)


MODELS = {"wall.nif": box(-50, 0, -200, 200, 0, 400),           # a wall, its face at x 0 facing +x
          "beam.nif": box(0, 60, -5, 5, -5, 5),                   # a beam 60 long out along +x from its origin
          "disc.nif": box(-2, 2, -15, 15, -30, 0),                # a disc hanging under its origin
          "banner.nif": sheet(),
          "stall.nif": box(-40, 40, -40, 40, 0, 250)}
BASES = {"wall": {"edid": "MudWall", "model": "wall.nif"}, "beam": {"edid": "CypressStockadeWoodbeam04", "model": "beam.nif"},
         "disc": {"edid": "ArgoniaSignDiscSmith", "model": "disc.nif"},
         "ban": {"edid": "ArgoniaTradeBannerReedMatLodge", "model": "banner.nif", "type": "STAT"},
         "stall": {"edid": "Stall", "model": "stall.nif"}}


class Flat:
    def __init__(self, z=0.0):
        self.z = z

    def height(self, x, y):
        return self.z


@pytest.fixture(autouse=True)
def models(monkeypatch):
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: MODELS.get(str(m)))
    monkeypatch.setattr(sh, "_nif_bytes", lambda m: b"")
    monkeypatch.setattr(sh, "_SKINNED", {})
    monkeypatch.setattr(sh, "_SWING", {"banner.nif": 0.0})


def row(rid, base, pos, kind="static"):
    return {"id": rid, "base": base, "kind": kind, "pos": list(map(float, pos)), "rot": [0, 0, 0], "scale": 1.0}


def disc_set(dx=0.0, dz=0.0):
    return [row("p.SIGNSMITHBEAM", "beam", [-1 + dx, 0, 300 + dz]),
            row("p.SIGNSMITHDISCA", "disc", [50 + dx, 0, 295 + dz], "clutter")]


def test_a_beam_let_into_the_wall_holds_its_sign():
    refs = [row("p.WALL", "wall", [0, 0, 0], "building")] + disc_set()
    assert sh.sign_faults(refs, BASES, Flat()) == []


def test_a_beam_short_of_the_wall_is_not_fixed_and_far_off_hangs_in_the_air():
    got = sh.sign_faults([row("p.WALL", "wall", [0, 0, 0], "building")] + disc_set(dx=12), BASES, Flat())
    assert len(got) == 1 and "not fixed, its nearest surface 11 off (p.WALL)" in got[0]
    got = sh.sign_faults([row("p.WALL", "wall", [0, 0, 0], "building")] + disc_set(dx=80), BASES, Flat())
    assert len(got) == 1 and "hangs in the air" in got[0]


def test_a_disc_off_its_beam_hangs_apart_from_its_set():
    refs = [row("p.WALL", "wall", [0, 0, 0], "building")] + disc_set()
    refs[-1]["pos"][2] -= 20
    got = sh.sign_faults(refs, BASES, Flat())
    assert any("p.SIGNSMITH: pieces apart" in f for f in got)
    assert any("SIGNSMITHDISCA: hangs in the air" in f for f in got)


def test_a_blade_sign_under_a_walkers_head_fails():
    got = sh.sign_faults([row("p.WALL", "wall", [0, 0, 0], "building")] + disc_set(dz=-170), BASES, Flat())
    assert len(got) == 1 and "under a walker's head" in got[0]


def test_a_banner_into_the_ground_or_through_a_stall_fails_and_one_clear_passes():
    wall = row("p.WALL", "wall", [0, 0, 0], "building")
    ok = row("p.FLAGBANNER", "ban", [1, 0, 300], "clutter")
    assert sh.sign_faults([wall, ok], BASES, Flat()) == []
    low = row("p.FLAGBANNER", "ban", [1, 0, 150], "clutter")
    got = sh.sign_faults([wall, low], BASES, Flat())
    assert len(got) == 1 and "at rest (it does not sway), reaches -36 over the ground" in got[0]
    stall = row("p.STALL", "stall", [1, 60, 0], "building")
    got = sh.sign_faults([wall, ok, stall], BASES, Flat())
    assert len(got) == 1 and "crosses p.STALL" in got[0]


def test_a_banner_whose_animation_cannot_be_read_is_taken_to_swing_its_length_any_way(monkeypatch):
    monkeypatch.setattr(sh, "_SWING", {"banner.nif": None})
    wall = row("p.WALL", "wall", [0, 0, 0], "building")
    got = sh.sign_faults([wall, row("p.FLAGBANNER", "ban", [1, 0, 200], "clutter")], BASES, Flat(40.0))
    assert any("swung its full length any way" in f for f in got)


def _xyz_block(values_per_axis):
    out = struct.pack("<II", 1, 4)
    for vals in values_per_axis:
        out += struct.pack("<II", len(vals), 1) + b"".join(struct.pack("<ff", t, v) for t, v in enumerate(vals))
    return out


def test_the_sway_is_the_widest_span_of_any_keyed_rotation():
    assert sh._key_span(_xyz_block([[0, 0], [0, 0], [-3.124, -3.124]]), 0) == 0.0       # GenericBannerRed01: one pose
    assert math.isclose(sh._key_span(_xyz_block([[0, math.radians(20)], [0, 0], [0, 0]]), 0), 20.0, abs_tol=1e-3)


def test_findings_owed_by_the_place_are_left_and_new_ones_fail(tmp_path):
    f = "sign p.SIGNSMITHBEAM, p.SIGNSMITHDISCA: not fixed, its nearest surface 11 off (p.WALL): set its beam"
    (tmp_path / sh.OWED).write_text('{"key": "%s", "why": "w"}\n' % sh.key_of(f.replace("11", "14")))
    assert sh.ratchet([f], tmp_path) == []
    assert sh.ratchet([f.replace("not fixed", "hangs in the air")], tmp_path)


def test_a_flat_hanging_s_rod_is_a_hand_longer_than_its_cloth_is_wide():
    bounds = {sh.BEAM: [[-11, -71, -9], [11, 71, 9]], sh.ROPE: [[-2, -6, -62], [1, 2, 0]]}
    face = box(-20, 10, -15, 15, -500, 500)
    rows = {r["id"][len("p.SIGNT"):]: r for r in sh.flat_on_rod("p", "T", "b", sheet(), 0, [10, 0, 300], 90, face,
                                                                bounds, "w", 1.2)}
    assert rows["ROD"]["scale"] * 142 >= 90 * 1.2 + 2 * sh.ROD_MARGIN - 0.5


def test_a_bellied_cloth_hangs_by_its_head_on_the_rod():
    """A cloth whose lower part bellies back toward the wall rests its top band on the rod's front, its belly nearer
    the wall, never its head standing off the rod."""
    bounds = {sh.BEAM: [[-11, -71, -9], [11, 71, 9]], sh.ROPE: [[-2, -6, -62], [1, 2, 0]]}
    a, b = [0, -45, 0], [0, 45, 0]
    c, d = [8, 45, -100], [8, -45, -100]
    e, f = [8, 45, -186], [8, -45, -186]
    cloth = np.array([[a, b, c], [a, c, d], [d, c, e], [d, e, f]], float)
    MODELS["belly.nif"] = cloth
    BASES["belly"] = {"edid": "ArgoniaTradeBannerBelly", "model": "belly.nif", "type": "STAT"}
    post = box(-30, 10, -15, 15, -500, 500)
    rows = {r["id"][len("p.SIGNT"):]: r for r in sh.flat_on_rod("p", "T", "belly", cloth, 0, [10, 0, 300], 90, post,
                                                                bounds, "w", 1.0)}
    rows["ROD"]["base"] = "beam2"
    MODELS["beam2.nif"] = box(-11, 11, -71, 71, -9, 9)
    BASES["beam2"] = {"edid": "CypressStockadeWoodbeam04", "model": "beam2.nif"}
    cl = sh._world(rows["BANNER"], cloth).reshape(-1, 3, 3)
    rod = sh._world(rows["ROD"], MODELS["beam2.nif"]).reshape(-1, 3, 3)
    assert sh._gap(cl, rod) <= sh.TOUCH


def test_in_a_room_only_our_rows_are_judged_against_every_wall():
    """A room has no ground: its floor and walls are its solids. Our hanging is judged; the source's own hanging,
    its maker's work, is not, though it may be a surface ours hangs from; a wall piece whose origin lies far from its
    faces is still found by its real reach."""
    MODELS["bigwall.nif"] = box(2950, 3000, -200, 200, 0, 400)        # its face at x 0, its origin 3000 away
    BASES["bigwall"] = {"edid": "RoomWall", "model": "bigwall.nif"}
    wall = row("src.WALL", "bigwall", [-3000, 0, 0], "static")
    theirs = row("src.BANNER", "ban", [200, 0, 300], "clutter")        # the source's own, hanging free
    ours = disc_set()
    assert sh.sign_faults([wall, theirs] + ours, BASES, None, {r["id"] for r in ours}) == []
    ours[0]["pos"][0] += 12
    got = sh.sign_faults([wall, theirs] + ours, BASES, None, {r["id"] for r in ours})
    assert len(got) == 1 and "not fixed" in got[0] and "src.BANNER" not in got[0]


def test_a_wall_sized_static_filed_as_clutter_holds_a_sign_and_a_small_one_does_not(monkeypatch):
    bases = {**BASES, "pwall": dict(BASES["wall"], type="Static"), "cup": {"edid": "Cup", "model": "cup.nif", "type": "Static"}}
    assert sh.sign_faults([row("p.WALL", "pwall", [0, 0, 0], "clutter")] + disc_set(), bases, Flat()) == []
    monkeypatch.setitem(MODELS, "cup.nif", box(-2, 2, -5, 5, 280, 310))
    got = sh.sign_faults([row("p.CUP", "cup", [0, 0, 0], "clutter")] + disc_set(), bases, Flat())
    assert len(got) == 1 and "p.CUP" not in got[0]


def test_a_banner_the_palette_replaces_fails_where_the_place_hangs_the_palette_one():
    from tools.places import signhang
    palette = [{"key": "Own.esp:00D01A", "name": "Xanmeer cloth", "replaces": "King of the Murkmire's Xanmeer banner "
                "(King of the Murkmire.esp:4B5B24) at a xanmeer"}]
    hall = {"Hall": [{"id": "a", "base": "Own.esp:00D01A"}, {"id": "b", "base": "King of the Murkmire.esp:4B5B24"}]}
    got = signhang.palette_missed(hall, palette)
    assert len(got) == 1 and "banner b" in got[0]
    elsewhere = {"Hall": [{"id": "b", "base": "King of the Murkmire.esp:4B5B24"}]}
    assert signhang.palette_missed(elsewhere, palette) == []      # a place that hangs none of it keeps the maker's


def test_a_sign_on_its_own_post_stands_clear_of_the_building_beside_it():
    MODELS["post.nif"] = box(-5, 5, -5, 5, -20, 300)
    BASES["post"] = {"edid": "01lightpost", "model": "post.nif"}
    wall = row("p.HUT", "wall", [0, 0, 0], "building")

    def post_set(x):
        return [row("p.SIGNSAPPOST", "post", [x, 0, 0]),
                row("p.SIGNSAPBEAM", "beam", [x + 4, 0, 280]),
                row("p.SIGNSAPDISCA", "disc", [x + 50, 0, 275], "clutter")]
    close = sh.sign_faults([wall, *post_set(6)], BASES, Flat())
    assert any("stands" in f and "p.HUT" in f and "clear" in f for f in close)
    assert not any("p.HUT" in f for f in sh.sign_faults([wall, *post_set(80)], BASES, Flat()))


def test_a_disc_pressed_on_the_wall_with_its_beam_in_the_air_fails_by_its_mount():
    """The disc touches the wall, so the set reads fixed; but its beam's end is in the air and the disc hangs by its
    face (Chuxee's stall sign, 2026-12-10)."""
    refs = [row("p.WALL", "wall", [0, 0, 0], "building"), row("p.SIGNSMITHBEAM", "beam", [4, 0, 300]),
            row("p.SIGNSMITHDISCA", "disc", [2.5, 0, 295], "clutter")]
    got = " ".join(sh.sign_faults(refs, BASES, Flat()))
    assert "neither end let into" in got and "SIGNSMITHDISCA lies against p.WALL" in got


def test_a_banner_resting_on_its_pedestal_and_a_set_as_the_source_hung_it_pass_the_mount():
    ped = row("p.PED", "stall", [0, 60, 0], "static")
    rod = row("p.SIGNXROD", "beam", [-30, 0, 245])
    pole = row("p.SIGNXPOLE", "stall", [0, 0, 0], "static")
    ban = row("p.SIGNXBANNER", "ban", [0, 0, 300], "clutter")
    got = sh.mount_faults([rod, pole, ban], {r["id"]: sh._mesh(r, BASES) for r in (rod, pole, ban)}, BASES,
                          lambda w, reach: [(ped, sh._mesh(ped, BASES), None, None)], [rod, pole, ban, ped])
    assert got == []
    carried = [dict(r, src="Black Marsh.esm:000001") for r in (rod, ban)]
    assert sh.mount_faults(carried, {r["id"]: sh._mesh(r, BASES) for r in carried}, BASES, lambda w, reach: [], carried) == []


def test_a_banner_neither_on_the_palette_nor_looked_at_and_kept_fails():
    """Item 118.33: two Curse of Cipactli Xanmeer banners (blue, a red slash, a sun) hung at Helstrom's arrival, caught
    by nothing; a palette piece, a listed kept source banner and a banner's bare anchor or bar pass."""
    bases = {"src:XAN": {"edid": "CIPHTBMXanLongBannerB2", "model": "cip/banners/xanlong.nif"},
             "pal:SIS": {"edid": "ArgoniaBannerSiseiXul"}, "sk:BLUE": {"edid": "GenericBannerBlue01"},
             "sk:BAR": {"edid": "XanmeerBannerAnchor", "model": "dlc2dweclutterbannerbar01.nif"}}
    spaces = {"exterior": [{"id": "x", "base": "src:XAN"}, {"id": "s", "base": "pal:SIS"},
                           {"id": "b", "base": "sk:BLUE"}, {"id": "a", "base": "sk:BAR"}]}
    got = sh.banner_unlisted(spaces, bases, kept={"sk:BLUE": {}}, palette={"pal:SIS"})
    assert len(got) == 1 and got[0].startswith("banner x")
