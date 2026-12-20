from tools.places import fittings


def test_fitting_paired_and_unlit_form():
    B = {"L": {"edid": "WallLantern01", "model": "lantern.nif"}, "O": {"edid": "CandleOff01", "model": "candle.nif"},
         "X": {"edid": "LightCandle", "type": "LIGH"}}
    refs = [{"id": "a", "base": "L", "pos": [0, 0, 0], "space": "s"}, {"id": "b", "base": "O", "pos": [900, 0, 0], "space": "s"},
            {"id": "c", "base": "X", "pos": [10, 0, 0], "space": "s", "kind": "light"}]
    got = {f["id"]: f for f in fittings.rows({"refs": refs, "bases": B})}
    assert got["a"]["lit_form"] and got["a"]["light"] == "c"
    assert not got["b"]["lit_form"] and got["b"]["light"] is None
