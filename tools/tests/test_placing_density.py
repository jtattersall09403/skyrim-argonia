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


def test_a_room_nothing_stands_in_has_its_floor_and_walls():
    """A ship's hold not furnished yet was told it had no floor, and its list could not be written."""
    def quad(a, b, c, d):
        return [[a, b, c], [a, c, d]]
    w, d, h = 6.0, 4.0, 2.6
    P = {(x, y, z): [x * w, y * d, z * h] for x in (0, 1) for y in (0, 1) for z in (0, 1)}
    faces = [((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)), ((0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0, 1)), *(((*a, 0), (*b, 0), (*b, 1), (*a, 1)) for a, b in (((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0))))]
    tris = np.array([t for f in faces for t in quad(*(P[q] for q in f))], float)
    got = density.measure(tris, [], marks=[np.array([3.0, 2.0, 1.8])])
    assert 18 < got["floor_m2"] < 26 and got["wall_m"] > 14 and got["floor_bare"] == 1.0 and got["wall_used"] == 0.0 and got["things"] == 0
    assert density.measure(tris, []) is None


def test_an_upper_floor_nothing_stands_on_is_counted_while_the_room_is_unfurnished(monkeypatch):
    """A home of 111 m2 was asked to be furnished as one of 65: only its door's floor had been counted."""
    seen = {}
    monkeypatch.setattr(density, "split", lambda rows, cat: (None, []))
    monkeypatch.setattr(density, "measure", lambda t, s, ways=(), marks=(): seen.update(n=len(marks)))
    lamp, door, bed = dict(pos=[0, 0, 0], kind="light"), dict(pos=[0, 0, 0], kind="door"), dict(pos=[0, 0, 0], kind="furniture", layout="Home")
    density.of_rows([lamp, door], {})
    assert seen["n"] == 2
    density.of_rows([lamp, door, bed], {})
    assert seen["n"] == 0


def test_a_room_bears_what_was_read_of_it_and_when_and_a_kind_once_settled_stands(tmp_path, monkeypatch):
    import json
    import os
    monkeypatch.setattr(density.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(density, "ROOT", tmp_path)
    rows = tmp_path / "newworld/places/p/spaces/Cellar/refs.jsonl"
    rows.parent.mkdir(parents=True)
    rows.write_text("{}\n")
    f = tmp_path / ".argonia/state/furnish-density-p.json"
    f.parent.mkdir(parents=True)
    read = {"floor_bare": 0.8, "wall_used": 0.9, "furniture_10m2": 1, "small_10m2": 1}
    f.write_text(json.dumps({"Old": {**read, "like": "home"}}))
    os.utime(f, (1000, 1000))
    taken = tmp_path / ".argonia/scratch/furnish/p/Cellar/taken.json"
    taken.parent.mkdir(parents=True)
    taken.write_text('{"like": "store or works"}')
    os.utime(taken, (2000, 2000))
    density.keep("p", {"Cellar": dict(read)}, {"Cellar": "cellar"})
    got = json.loads(f.read_text())
    assert got["Old"]["read"] == 1000 and "key" not in got["Old"]          # a room not read now keeps its own hour
    assert got["Cellar"]["key"] == density.refs_key("p", "Cellar") and got["Cellar"]["read"] > 2000
    density.keep("p", {"Cellar": dict(read)}, {})
    assert json.loads(f.read_text())["Cellar"]["like"] == "cellar"         # and not what an older run of it took
