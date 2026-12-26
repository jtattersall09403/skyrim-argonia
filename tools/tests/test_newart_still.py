"""Nothing of ours set to stay put falls at cell load (tools/newart/still.py, tools/places/draft/falls.py): the woven
sign disc's held model carries a moving clutter body the game dropped under every trade sign; each base of ours places
a still copy instead. Reads the player's own held models; skipped on a machine without them."""
import pytest

from tools.newart import still
from tools.places import own_bases
from tools.places.assets.resolve import default, norm
from tools.places.draft import falls

DISC = "GV_Meshes/ArgonianNest/WallHanging01.nif"


def _held(model):
    data = default().read(norm(model, "meshes"))
    if data is None:
        pytest.skip(f"{model} is not held on this machine")
    return data


def test_the_held_disc_falls_and_its_copy_stays():
    held = _held(DISC)
    assert [(b.layer, b.motion) for b in still.falls(held)] == [(4, 2)]   # clutter layer, a moving body
    copy = still.fixed(held)
    assert still.falls(copy) == [] and len(copy) == len(held)
    assert [(b.layer, b.motion, b.quality, b.mass) for b in still.bodies(copy)] == [(1, still.FIXED, still.QUAL_FIXED, 0.0)]


def test_bethesdas_hinged_sign_and_statics_stay():
    assert still.falls(_held("clutter/signage/whiterun/signwralchemyshop01.nif")) == []   # board hinged to a fixed bracket
    assert still.falls(_held("clutter/barrel01.nif")) == []
    assert still.falls(_held("clutter/basket01.nif"))                                     # loose clutter settles


def test_every_disc_sign_places_the_still_copy():
    discs = {k: s for k, s in own_bases.SIGNS.items() if "wallhanging01" in s["model"].lower()}
    assert discs and all(s["model"] == ("argonia/sway/" if k in own_bases.SWAY_BASES else "argonia/still/") + DISC.lower()
                         for k, s in discs.items())


def test_no_base_of_ours_set_to_stay_falls():
    _held(DISC)
    rows = [r for r in own_bases.own_rows() if r["type"] in falls.STAYS and r.get("model")]
    unread = [r["model"] for r in rows if default().read(norm(r["model"], "meshes")) is None
              and r["model"].startswith(still.PREFIX)]
    assert unread == [], "a still copy does not resolve"
    assert [f"{r['edid']} {r['model']}" for r in rows if falls.moving(r["model"])] == []


SIGN = "clutter/signage/whiterun/signwralchemyshop01.nif"


def test_bethesdas_sign_hangs_its_board_on_a_limited_hinge():
    """The values the swaying copy follows, read from Skyrim's own sign."""
    held = _held(SIGN)
    board, bracket = sorted(still.bodies(held), key=lambda b: b.motion)
    assert (board.layer, board.motion, board.quality, board.mass) == (4, 3, 4, 5.0)
    assert (bracket.layer, bracket.motion, bracket.mass) == (1, still.FIXED, 0.0)
    (c,) = still.constraints(held)
    assert c["type"] == "bhkLimitedHingeConstraint" and c["bodies"] == [board.block, bracket.block]
    assert [round(x, 4) for x in c["limits"]] == [-1.3963, 1.3963] and round(c["friction"], 3) == 0.01 and c["motor"] == 0
    assert round(c["b"]["pivot"][1] * still.HAVOK, 1) == 59.8                 # the board's node, on the bracket's end


def test_the_swaying_disc_is_hinged_to_a_hidden_fixing():
    held = _held(DISC)
    rig = still.rigs()[DISC]
    copy = still.swaying(held, rig)
    assert still.falls(copy) == []
    sign, fixing = sorted(still.bodies(copy), key=lambda b: b.motion)
    assert (sign.layer, sign.motion, sign.quality, sign.mass) == (4, 3, 4, 5.0)
    assert (fixing.layer, fixing.motion, fixing.mass) == (1, still.FIXED, 0.0)
    (c,) = still.constraints(copy)
    assert c["type"] == "bhkLimitedHingeConstraint" and c["bodies"] == [sign.block, fixing.block]
    assert c["a"] == c["b"] and [round(x * still.HAVOK, 1) for x in c["a"]["pivot"]] == rig["pivot"]
    assert c["a"]["axis"] == tuple(rig["axis"]) and c["a"]["perp1"] == tuple(rig["hang"])
    assert [round(x, 4) for x in c["limits"]] == [-1.3963, 0.0]               # never turns into the wall
    # what is seen is unchanged; the sign's collision is the hull of what is seen, so it does not reach into the wall
    from tools.navmesh.nif import Nif, collision
    from tools.places.assets import nifglb
    assert [s["name"] for s in nifglb.dump(copy)["shapes"]] == [s["name"] for s in nifglb.dump(held)["shapes"]]
    n = Nif(copy)
    assert n.types[0] == "BSFadeNode" and "NiNode" in n.types
    v = collision(copy).tris.reshape(-1, 3)
    behind = v[v[:, 2] < rig["pivot"][2] - 1]
    assert len(behind) and behind[:, 2].max() < rig["pivot"][2] - 7            # only the fixing sits behind the disc
    assert v[:, 2].min() > rig["pivot"][2] - 14


def test_a_swaying_base_places_the_swaying_copy(monkeypatch):
    key = next(k for k, s in own_bases.SIGNS.items() if "wallhanging01" in s["model"].lower())
    monkeypatch.setattr(own_bases, "SWAY_BASES", {key})
    assert own_bases.still_model(DISC, key) == "argonia/sway/" + DISC.lower()
    assert own_bases.still_model(DISC, "ArgoniaOwn.esp:FFFFFF") == "argonia/still/" + DISC.lower()
    assert still.sway_bases() == {"ArgoniaOwn.esp:00D214"}                   # the spell-seller's disc, for the comparison


def test_the_held_torch_copy_hides_only_its_heat_card():
    held = _held("weapons/torch/torch.nif")
    from tools.places.assets import nifglb
    copy = still.hidden(held, ["HeatRefraction:0"])
    assert len(copy) == len(held)
    shapes = {s["name"]: s["hidden"] for s in nifglb.dump(copy)["shapes"]}
    assert shapes == {"HeatRefraction:0": True, "GlowAddMesh": False, "Torch:0": False}
    assert still.hidden(copy, ["HeatRefraction:0"]) == copy
    with pytest.raises(ValueError):
        still.hidden(held, ["NoSuchShape"])
    assert still.hides()["weapons/torch/torch.nif"] == ["HeatRefraction:0"]


def test_a_basins_water_is_a_flat_round_sheet_and_its_water_box_stays_inside_the_basin():
    import numpy as np
    from tools.places.assets import nifglb
    held = _held("water/water1024.nif")
    a, b = (nifglb.dump(d)["shapes"][0] for d in (held, still.disc(held)))
    P, Q = np.asarray(a["P"], float), np.asarray(b["P"], float)
    rim = np.abs(P[:, :2]).max(1) > 511
    assert len(held) == len(still.disc(held)) and np.array_equal(a["I"], b["I"]) and np.allclose(P[:, 2], Q[:, 2])
    assert np.allclose(np.hypot(*Q[rim, :2].T), 512, atol=.1) and np.hypot(*Q[:, :2].T).max() < 512.1
    t = Q[np.asarray(b["I"]).reshape(-1, 3)][:, :, :2]
    u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    area = (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
    assert (area > 0).all() and area.sum() > .98 * np.pi * 512 ** 2        # no square turned over, none lost
    row = own_bases.ACTIVATORS[own_bases.BASIN]
    assert row["model"] == still.PREFIX + still.discs()["water/water1024.nif"]


def test_a_shaped_water_fills_its_outline_and_hardly_folds():
    import numpy as np
    from tools.places.assets import nifglb
    held = _held(still.SQUARE)
    for name, line in still.sheets().items():
        a, b = (nifglb.dump(d)["shapes"][0] for d in (held, still.sheet(held, line)))
        L, Q = np.asarray(line, float), np.asarray(b["P"], float)[:, :2]
        N = np.roll(L, -1, 0)
        t = Q[np.asarray(b["I"]).reshape(-1, 3)]
        u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        area, whole = (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2, (L[:, 0] * N[:, 1] - L[:, 1] * N[:, 0]).sum() / 2
        assert np.array_equal(a["I"], b["I"]) and -area[area < 0].sum() < .02 * whole and .93 * whole < area.sum() < 1.02 * whole, name
        assert (Q.min(0) >= L.min(0) - 1).all() and (Q.max(0) <= L.max(0) + 1).all(), name


def test_an_outline_that_is_not_seen_whole_from_its_middle_is_refused():
    with pytest.raises(ValueError):
        still.sheet(b"", [[100, 0], [200, 0], [200, 100], [100, 100]])
