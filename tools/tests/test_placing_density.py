"""The reading of how full a room is: what of a carried room is its fabric, and which of its floors belong to it."""
import numpy as np

from tools.places.placing import density


def _model(monkeypatch, w, d, h):
    box = np.array([[[0, 0, 0], [w, 0, 0], [w, d, h]], [[0, 0, 0], [0, d, 0], [w, d, h]]], float) * density.UNITS
    monkeypatch.setattr(density, "shape", lambda _m: box)


def test_a_great_still_piece_is_what_a_room_is_inside_of(monkeypatch):
    _model(monkeypatch, 12, 14, 7)
    assert density.carried_shell({"type": "STAT", "model": "creationclub/_shared/dungeons/root/roothall3way.nif"})
    assert density.carried_shell({"type": "STAT", "model": "makers own/01mudmound.nif"})
    assert not density.carried_shell({"type": "MSTT", "model": "makers own/bonfire.nif"})


def test_a_small_thing_is_told_by_its_own_folder(monkeypatch):
    _model(monkeypatch, 0.6, 0.2, 0.6)
    assert not density.carried_shell({"type": "STAT", "kind": "building", "model": "argonia/clutter/wallbasket05.nif"})
    assert not density.carried_shell({"type": "STAT", "model": "architecture/furniture/kitchenstoveandovencombo.nif"})
    assert density.carried_shell({"type": "STAT", "model": "architecture/farmhouse/interior/wall01.nif"})


def _floor(x0, x1, z):
    x, y = np.meshgrid(np.arange(x0, x1), np.arange(0, 40), indexing="ij")
    return np.column_stack((x.ravel(), y.ravel(), np.full(x.size, float(z))))


def test_a_floor_no_way_leads_to_is_no_part_of_the_room():
    lo = np.zeros(3)
    here, step, over, copy = _floor(0, 40, 0), _floor(40, 60, 0.3), _floor(0, 40, 3.5), _floor(0, 40, 20)
    p = np.concatenate((here, step, over, copy))
    got = density.joined(p, [np.array([1.0, 1.0, 0.1])], lo, 40)
    n = len(here) + len(step) + len(over)
    assert got[:n].all() and not got[n:].any()         # a step, and the storey over it; not the other copy of the hull far above


def test_with_no_way_known_every_floor_counts():
    p = np.concatenate((_floor(0, 20, 0), _floor(0, 20, 20)))
    assert density.joined(p, [], np.zeros(3), 40).all()


def test_the_bench_a_kit_built_for_its_room_is_furniture_and_its_walls_are_not():
    """Coldbrine's pan-house read barer for the racks, bins and tubs its builder made it."""
    from tools.places.placing.density import kits_own_furniture as f
    assert f("Argonia/Coldbrine/ARGCbDrainRack.nif") and f("Argonia/Coldbrine/ARGCbTubRow.nif") and f("Argonia/Gideon/furn/Desk.nif")
    assert not f("Argonia/Coldbrine/ARGCbPanHouseInside2.nif") and not f("Argonia/Coldbrine/ARGCbMineBroken3.nif")


def test_what_we_stood_in_a_ruin_is_furniture_wherever_its_model_is_filed(monkeypatch):
    _model(monkeypatch, 0.7, 0.7, 0.9)
    jar = {"type": "STAT", "kind": "building", "model": "dungeons/ayleidruins/interior/ayleidjar01.nif"}
    assert density.carried_shell(jar, {}) and not density.carried_shell(jar, {"layout": "full"})
    assert density.carried_shell({**jar, "model": "dungeons/ayleidruins/interior/arrubble02.nif"}, {"layout": "full"})
