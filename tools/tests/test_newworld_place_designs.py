"""tools/newworld/place_designs.py: every place's outline is its own, and each way of breaking that is caught."""
import json

import pytest

from tools.newworld import outlines, place_designs as pd


def design(pid, outline, **kw):
    return {"place_id": pid, "method": "drafted", "family": "f", "shape": "dome", "crown": pid, "look": "s", "outline": outline, **kw}


def at(*ids):
    return {i: {"id": i, "name": i, "world_x": n * 1000.0, "world_y": 0.0} for n, i in enumerate(ids)}


def test_every_place_has_a_design_and_no_two_are_alike():
    assert pd.check() == []


def test_each_kit_lists_the_places_whose_designs_use_it():
    kits = [json.loads(x) for x in pd.KITS.read_text().splitlines() if x.strip()]
    assert {k["id"]: k["places"] for k in kits} == pd.kit_places(pd.rows(), kits)


def test_a_copy_with_other_ornament_is_caught():
    a, b = design("a", "d0,20,9"), design("b", "d0,30,13.5;p0,20;p5,16")
    assert any("alike" in e for e in pd.check([a, b], at("a", "b"), set()))
    assert not any("alike" in e for e in pd.check([a, design("b", "b0,6,30")], at("a", "b"), set()))


def test_a_mass_in_the_air_and_a_bad_outline_are_caught():
    assert any("hang in the air" in e for e in pd.check([design("a", "b0,9,4;b0,9,4,20")], at("a"), set()))
    assert any("outline part" in e for e in pd.check([design("a", "?0,9,4")], at("a"), set()))


def test_a_place_without_a_design_is_caught():
    assert "b: no design" in pd.check([design("a", "d0,20,9")], at("a", "b"), set())


def test_our_copy_of_the_register_takes_its_rows_and_our_places(tmp_path):
    kits = [{"id": "x", "name": "Ex", "kind": "family", "places": ["gone", "drawn"], "owed": [1], "state": "planned", "models": 1240},
            {"id": "town", "name": "Town", "kind": "city", "places": ["new"], "models": ["town:"]}]
    d = [design("new", "d0,20,9", method="kit", kits=[{"kit": "x", "part": "the z set"}]), design("gone", "d0,20,9", method="kit", kits=[{"kit": "y"}])]
    out = tmp_path / "kits.jsonl"
    assert pd.sync_kits(d, kits, out) == 2 and pd.sync_kits(d, kits, out) == 0
    x, town = pd.lines(out)
    assert x == {"id": "x", "name": "Ex", "kind": "family", "places": ["drawn", "new"], "state": "planned"}
    assert pd.owner({"namespace": "town", "kit": "Wall"}, [x, town]) == "town"      # a count of models is no name to own by
    assert town["places"] == ["new"]                             # a city's row says its own places


def test_what_a_place_is_built_from_is_its_note_or_else_its_kits():
    kits = [{"kit": "x"}, {"kit": "y", "part": "z set"}]
    assert pd.source_note({"kits": kits}, {"x": "Ex", "y": "Why"}) == "Built custom from the kits Ex and Why with its z set."
    assert pd.source_note({"kits": kits, "source_note": "The bowl is dug out."}, {"x": "Ex", "y": "Why"}).endswith("with its z set. The bowl is dug out.")
    assert pd.source_note({"source_note": "From a wreck."}, {}) == "From a wreck."
    assert pd.source_note({}, {}) is None


@pytest.mark.parametrize("up", ["z", "y"])
def test_a_built_place_is_compared_with_its_design(tmp_path, up):
    """A box 6 wide and 30 high is the tower it was designed as; the same box lying down is not."""
    def box(w, h):
        c = [(x, y, z) for x in (0, w) for y in (0, w) for z in (0, h)]
        v = c if up == "z" else [(x, z, -y) for x, y, z in c]
        f = [(1, 2, 4, 3), (5, 6, 8, 7), (1, 2, 6, 5), (3, 4, 8, 7), (1, 3, 7, 5), (2, 4, 8, 6)]
        p = tmp_path / f"{w}.obj"
        p.write_text("".join(f"v {x} {y} {z}\n" for x, y, z in v) + "".join("f " + " ".join(map(str, q)) + "\n" for q in f))
        return p
    ds, where = [design("a", "b0,6,30"), design("b", "b0,40,6")], at("a", "b")
    assert pd.built(ds, where, "a", box(6, 30), up, 1.0)[1] == []
    assert pd.built(ds, where, "a", box(40, 6), up, 1.0)[1]
    assert outlines.floating("b0,6,30") == 0


def test_a_kit_place_says_what_its_interiors_are():
    d = design("a", "d0,20,9", method="kit", kits=[{"kit": "k"}])
    assert any("interiors is empty" in e for e in pd.check([d], at("a"), {"k"}))
    assert not any("interiors" in e for e in pd.check([d | {"interiors": "Three interiors, a hall and two homes. A boat hangs in each."}], at("a"), {"k"}))


def test_a_place_on_a_kit_the_register_lacks_is_caught(tmp_path, monkeypatch):
    """Rocks among them: the longest `models` owns a piece, and a piece no row owns fails its place."""
    statics = tmp_path / "statics.json"
    statics.write_text(json.dumps({f"ArgoniaOwn.esp:{i}": {"namespace": ns, "kit": k, "bounds": [[0, 0, 0], [70, 70, 70]]} for i, ns, k in
                                   (("A", "town", "ARGHouse"), ("B", "town", "ARGRockCrag"), ("C", "new", "ARGNew"))}))
    monkeypatch.setattr(pd, "STATICS", statics)
    refs = tmp_path / "places" / "here" / "spaces" / "exterior" / "refs.jsonl"
    refs.parent.mkdir(parents=True)
    refs.write_text("".join(json.dumps({"id": i, "base": f"ArgoniaOwn.esp:{i}"}) + "\n" for i in "AB"))
    kits = [{"id": "town", "models": ["town:"]}, {"id": "rocks", "models": ["town:ARGRock"]}]
    assert {k: sum(v.values()) for k, v in pd.used(kits, "here", tmp_path / "places").items()} == {"town": 1, "rocks": 1}
    assert pd.unregistered("here", kits, tmp_path / "places") == []
    refs.write_text(refs.read_text() + json.dumps({"id": "c", "base": "ArgoniaOwn.esp:C"}) + "\n")
    assert "ARGNew" in pd.unregistered("here", kits, tmp_path / "places")[0]
