"""The countryside's density: a cell's class is its painted habitat, its target Skyrim's calm animals per cell of the
nearest like class times the habitat's ratio."""
from tools.newworld.ecology import thicken as T

SK = {"forest": 0.4147, "mountain": 0.3224, "open": 0.1984, "shore": 0.516, "water": 0.0786}


def test_a_marsh_cell_is_marsh_whatever_water_it_holds():
    assert T.cell_class(["reed_marsh"] * 60 + ["open_still_water"] * 40) == "reed_marsh"
    assert T.cell_class(["none"] * 90 + ["rocky_outcrop"] * 10) == "rocky_outcrop"
    assert T.cell_class(["none"] * 10) is None


def test_jungle_holds_more_than_open_grass_and_rock_as_skyrim():
    jungle, grass, rock = (T.target(h, SK) for h in ("rainforest_floor", "coastal_grassland", "rocky_outcrop"))
    assert jungle == SK["forest"] * 2.0 and grass == SK["open"] * 1.25 and rock == SK["mountain"]
    assert jungle > grass and T.target(None, SK) == 0.0


def test_every_painted_habitat_but_none_has_a_class():
    import json
    from tools.newworld.ecology import place as P
    legend = P.LC / "legend.json"
    if legend.exists():
        assert set(json.loads(legend.read_text())["habitats"]) - {"none"} <= set(T.CLASS)


def test_the_grace_of_one_animal_holds_only_under_ten():
    assert not T.short(2, 3) and T.short(1, 3)             # blackwood's 2 of 3: one animal short of 2.7 is noise
    assert T.short(8, 10) and not T.short(9, 10)            # from ten up, nine tenths and no grace
    assert not T.short(0, 0)


def test_a_cells_share_is_its_own_whatever_stands_elsewhere(tmp_path):
    """2026-12-23: a frog taken off Gideon's ground moved 280 creatures up to 30 cells away, as a region's shortfall ran
    on from cell to cell. A recorded cell keeps its share; an unrecorded one is given only its own shortfall."""
    got = {"row": {(-3, 5): 4, (-2, 5): 0, (7, 5): 2, (0, -1): 1}, "abc": {(1, 1): 0}}
    f = tmp_path / "shares.json"
    T.write_shares(got, f)
    assert T.shares(f) == got and T.shares(tmp_path / "none.json") == {}
    known = T.shares(f)["row"]
    assert [T.share_of((-3, 5), s, known, None) for s in (0.0, 0.4, 9.0)] == [4, 4, 4]
    assert T.share_of((50, 50), 0.4, known, {(1, 1)}) == 0          # a pass over other cells never opens a new one
    new = [T.share_of((x, 9), 0.4, known, None) for x in range(1000)]
    assert set(new) == {0, 1} and 340 < sum(new) < 460              # and over many cells the density stands
