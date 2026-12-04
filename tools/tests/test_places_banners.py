"""Banners (tools/places/signhang.py): each model's own lean (the hide banner none), a skinned banner hung at no tilt
as the game poses it, a base with no extent in its record given its mesh's, a banner hung again plumb and clear of its
post through its swing, and the check that fails a cloth crossing its post."""
import math

import numpy as np

from tools.places import signhang
from tools.places.draft import io


def cloth(lean_deg: float) -> np.ndarray:
    """A cloth 90 wide (model Y) and 186 long down -Z from its top edge, leaning lean_deg toward -X, as the models do."""
    a = math.radians(lean_deg)
    bot = np.array([-186 * math.sin(a), 0, -186 * math.cos(a)])
    c = [np.array([0, -45, 0.0]), np.array([0, 45, 0.0]), bot + [0, 45, 0], bot + [0, -45, 0]]
    return np.array([[c[0], c[1], c[2]], [c[0], c[2], c[3]]])


def post() -> np.ndarray:
    """A square post 20 across and 400 tall at the origin."""
    c = np.array([[x, y, z] for z in (0, 400) for y in (-10, 10) for x in (-10, 10)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4),
         (1, 5, 7), (1, 7, 3)]
    return c[np.array(f)]


MODELS = {"banner.nif": cloth(27.0), "hide.nif": cloth(0.0), "post.nif": post()}
BASES = {"inc": {"edid": "ArgoniaPackBannerIncaendoBanner32", "model": "Incaendo/Banners/banner.nif", "type": "STAT"},
         "hide": {"edid": "00GV_Banner01", "model": "gv_meshes/argoniannest/hide.nif", "type": "MSTT"},
         "post": {"edid": "MudHutWalkwayPole", "model": "post.nif"}}


def across(R: np.ndarray) -> np.ndarray:
    """The level direction through the cloth (square to its width): a plumb cloth has no extent along it."""
    w = R[:, 1]
    n = np.cross([0.0, 0.0, 1.0], w)
    return n / np.linalg.norm(n)


def _tris(m, wood=False):
    return MODELS.get(str(m).split("/")[-1])


def test_each_banner_model_has_its_own_lean_measured_from_its_mesh(monkeypatch):
    monkeypatch.setattr("tools.places.look.outline.model_tris", _tris)
    assert signhang.lean_of(BASES["inc"]) == 27.0
    assert signhang.lean_of(BASES["hide"]) == 0.0


def test_a_base_with_no_extent_in_its_record_takes_its_meshs(monkeypatch):
    monkeypatch.setattr("tools.places.seat.model_bounds", lambda b: [[-102.3, -45.5, -183.7], [-3.6, 44.1, 3.0]])
    got = io.real_bounds({"k": {"edid": "00GV_Banner01", "model": "x.nif", "bounds": [[0, 0, 0], [0, 0, 0]]},
                          "j": {"edid": "Post", "model": "y.nif", "bounds": [[-1, -1, 0], [1, 1, 9]]}})
    assert got["k"]["bounds"] == [[-102.3, -45.5, -183.7], [-3.6, 44.1, 3.0]]
    assert got["j"]["bounds"] == [[-1, -1, 0], [1, 1, 9]]


def test_a_banner_is_hung_again_plumb_and_its_swing_clear_of_its_post(monkeypatch):
    monkeypatch.setattr("tools.places.look.outline.model_tris", _tris)
    pole = {"id": "p.POLE", "base": "post", "kind": "building", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}
    # the hide banner tilted by the Incaendo lean correction, its cloth 15 off the post's face
    ban = {"id": "p.SIGNWARDENSBANNER", "base": "hide", "kind": "clutter", "pos": [25.0, 0.0, 380.0],
           "rot": [0.0, 0.47124, 0.0], "scale": 0.5}
    refs = [pole, ban]
    T = MODELS["hide.nif"]
    assert signhang.faults(refs, BASES)                      # its swing crosses the post
    got = signhang.rehang(ban, BASES["hide"], T, refs, BASES)
    R = np.asarray(signhang.xform.rotation(got["rot"]), float)
    P = T.reshape(-1, 3) @ (R * 0.5).T + got["pos"]
    assert np.ptp(P @ across(R)) < 1.0                            # plumb: the cloth is a flat sheet, no lean through it
    moved = dict(ban, **got)
    clear = signhang._clearance(signhang.cloth_poses(moved, BASES["hide"], T), signhang._world(pole, post()).reshape(-1, 3, 3))
    assert clear >= signhang.SWING_CLEAR + signhang.SAMPLE
    assert not signhang.faults([pole, moved], BASES)
    top0 = signhang._world(ban, T)
    assert abs(P[:, 2].max() - top0[:, 2].max()) < 1.0       # it hangs from the same height


def test_the_incaendo_banner_keeps_its_lean_correction_and_does_not_sway(monkeypatch):
    monkeypatch.setattr("tools.places.look.outline.model_tris", _tris)
    ban = {"id": "p.SIGNWAYINBANNER", "base": "inc", "kind": "clutter", "pos": [500.0, 0.0, 300.0],
           "rot": [0.0, 0.0, 0.0], "scale": 0.7}
    got = signhang.rehang(ban, BASES["inc"], MODELS["banner.nif"], [ban], BASES)
    R = np.asarray(signhang.xform.rotation(got["rot"]), float)
    P = MODELS["banner.nif"].reshape(-1, 3) @ (R * 0.7).T
    assert np.ptp(P @ across(R)) < 1.0
    assert len(signhang.cloth_poses(ban, BASES["inc"], MODELS["banner.nif"])) == 1


def test_a_skinned_banner_hangs_at_no_tilt_as_the_game_poses_it_and_takes_no_swing(monkeypatch):
    """Skyrim's GenericBannerRed01 (and both banners copied from it) is skinned: its bind pose leans 27 degrees but its
    bones hang it plumb, and Bethesda places it with no X or Y turn. A record tilt taking out the bind pose's lean
    leans it 27 degrees in the game, through its post (Reed-Sill Weir's way-in banner, walk still 642)."""
    monkeypatch.setattr("tools.places.look.outline.model_tris", _tris)
    monkeypatch.setattr(signhang, "_SKINNED", {})
    monkeypatch.setattr(signhang, "_nif_bytes", lambda m: b"NiSkinInstance" if "banner.nif" in m else b"")
    gen = {"edid": "ArgoniaPackBannerIncaendoBanner32", "model": "Incaendo/Banners/banner.nif", "type": "MSTT"}
    assert signhang.skinned(gen) and signhang.lean_of(gen) == 0.0 and not signhang.sways(gen)
    T = signhang.cloth_tris(gen)
    assert np.ptp(T.reshape(-1, 3)[:, 0]) < 1.0                   # drawn plumb: no extent through the cloth
    assert abs(T.reshape(-1, 3)[:, 2].max()) < 1.0                # from the same top edge
    ban = {"id": "p.SIGNWAYINBANNER", "base": "gen", "kind": "clutter", "pos": [25.0, 0.0, 380.0],
           "rot": [0.47124, 0.0, 1.5708], "scale": 0.7}
    got = signhang.rehang(ban, gen, T, [ban], {"gen": gen})
    assert got["rot"][0] == 0.0 and got["rot"][1] == 0.0         # no tilt in the record
    assert abs(got["rot"][2] - 1.5708) < 1e-4                     # its heading kept
    assert len(signhang.cloth_poses(ban, gen, T)) == 1
