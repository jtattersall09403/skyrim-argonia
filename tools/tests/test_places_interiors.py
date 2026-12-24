

def test_a_kits_room_has_nothing_its_maker_set(tmp_path):
    from types import SimpleNamespace

    from tools.places.interiors import _as_its_maker_set_it
    sc = SimpleNamespace(maker_src=tmp_path, info={"copy_of": "skyrim.whiterun/House"}, space="Home", files={"spaces": {"Home": {"refs": [{"id": "a", "pos": [0, 0, 0]}]}}})
    assert _as_its_maker_set_it(sc) == set()
