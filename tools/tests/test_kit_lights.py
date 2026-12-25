"""The kit's room lights go in as Skyrim's own, never more than six reaching a spot."""
import numpy as np
import pytest

from tools.places import kit_lights as K


def _day(x, y, watts=60, cool=True):
    return {"position": [x, y, 1.7], "color": [.8, .9, 1] if cool else [1, .9, .7], "watts": watts, "direction": [0, 1, -.3]}


def test_both_kits_forms_are_read():
    rec = {"lights": [_day(0, 0), _day(9, 0, cool=False), {"position": [0, 5, 2], "color": [1, .6, .3], "watts": 40},
                      {"kind": "flame", "at": [5, 5, 1.3], "strength": 1., "colour": [1, .56, .25]},
                      {"kind": "daylight", "at": [5, 9, 1.8], "strength": 1.3, "colour": [1, .87, .68]}]}
    assert [k for k, *_ in K.read(rec)] == ["cool", "warm", "lamp", "lamp", "warm"]


def test_no_spot_is_reached_by_more_than_six_and_a_pair_at_one_window_is_one():
    rng = np.random.default_rng(3)
    lights = [("lamp" if i % 2 else "cool", np.r_[rng.uniform(0, 9, 2), 1.7], 1.) for i in range(90)]
    out = K.chosen(lights)
    spots = np.stack(np.meshgrid(*[np.arange(0, 9.1, .5)] * 2, [1.7], indexing="ij"), -1).reshape(-1, 3)
    n = sum((np.linalg.norm(spots - p, axis=1) <= K.BASES[k][1] / K.UNITS).astype(int) for k, p in out)
    assert 4 <= n.max() <= 6
    assert len(K.chosen([("cool", np.array([0, 0, 1.7]), 1.), ("cool", np.array([0, .3, 1.8]), 9.)])) == 1


def test_a_light_the_room_has_already_stands_for_the_kits():
    there = [{"id": "x", "kind": "light", "base": "a", "pos": [0, 0, 1.7 * 70]}]
    rec = {"shell": "S", "lights": [_day(0, .2), _day(9, 0)]}
    got = K.rows(rec, "gideon", "S", there)
    assert [r["pos"][0] for r in got] == [630.0] and got[0]["base"] == "Skyrim.esm:0B9522"


@pytest.mark.parametrize("none", [{}, {"lights": []}])
def test_a_room_drawn_with_no_light_gets_none(none):
    assert K.rows({"shell": "S", **none}, "gideon", "S", []) == []


def test_a_windows_light_goes_with_the_sun_and_a_lamps_does_not():
    """The windows of a hall shone at eleven at night, the brightest thing in it (Gideon, walk fault F021)."""
    lamp = {"kind": "lamp", "at": [20, 0, 1.7], "colour": [1, .6, .3]}
    got = K.rows({"shell": "S", "lights": [_day(0, 0), _day(9, 0, cool=False), lamp]}, "gideon", "S", [])
    assert {r["kit"]["light"]: r.get("emittance") for r in got} == {**K.SUN, "lamp": None}


def test_two_lanterns_side_by_side_share_one_light():
    """Two street lights 157 units apart burnt a plaster wall white (F020)."""
    P = np.array([[0, 0, 0], [157, 0, 0], [900, 0, 0], [1300, 0, 0], [1700, 0, 0]], float)
    got = [r["pos"][0] for r in K.spread([{"pos": p.tolist()} for p in P])]
    assert len(got) == 3 and 1300 not in got and min(np.diff(sorted(got))) >= K.NEAREST


def test_a_lantern_beside_a_lit_one_owes_no_light_of_its_own(monkeypatch, tmp_path):
    """The spread of street lights and the station rule are one rule: 22 of Gideon's lanterns were called unlit."""
    from types import SimpleNamespace

    from tools.places.draft import check, lights
    monkeypatch.setattr(lights, "off_fixture", lambda *a: [])
    monkeypatch.setattr(lights, "fixtures", lambda *a: {})
    monkeypatch.setattr(lights, "turn_of", lambda p: 0)
    monkeypatch.setattr(lights, "station_lights", lambda *a: [
        {"id": "near", "pos": [100, 0, 0], "seat": {"on": "a"}, "why": ""}, {"id": "far", "pos": [900, 0, 0], "seat": {"on": "b"}, "why": ""}])
    bad = check.light_checks(tmp_path, {"place_id": "x"}, SimpleNamespace(exterior=SimpleNamespace(refs=[])), {},
                             [{"id": "l", "kind": "light", "pos": [0, 0, 0]}])
    assert len(bad) == 1 and "station b" in bad[0]


def test_a_house_window_is_dark_by_day_and_glows_by_night(monkeypatch, tmp_path):
    """No window of Gideon was lit at night (F007): its glass has a glow picture, and its piece names Solitude's region."""
    import json

    from PIL import Image, ImageDraw

    from tools.kits.economy import blocks, nifs
    from tools.places import kit_intake
    tex, mesh = tmp_path / "ns/textures", tmp_path / "ns/meshes"
    ext = tmp_path / "newworld/places/p/spaces/exterior"
    for d in (tex, mesh, ext):
        d.mkdir(parents=True)
    im = Image.new("RGB", (512, 512), (110, 130, 125))
    ImageDraw.Draw(im).rectangle((250, 0, 261, 511), fill=(40, 40, 40))
    im.save(tex / "quarry.dds")
    (mesh / "w.nif").write_bytes(b"textures\\ns\\quarry.dds")
    (mesh / "s.nif").write_bytes(b"textures\\ns\\brick.dds")
    rows = [{"id": "a", "base": "w"}, {"id": "b", "base": "s"}]
    (ext / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(kit_intake, "load", dict)
    monkeypatch.setattr(blocks, "rows_of", lambda p: rows)
    monkeypatch.setattr(blocks, "model_file", lambda r, t: mesh / f"{r['base']}.nif")
    monkeypatch.setattr(nifs, "nights", lambda ms, g: [2 if b"_g.dds" in m.read_bytes() else 1 for m in ms])
    monkeypatch.setattr(nifs, "write_glow", lambda m, g, window: [f.write_bytes(f.read_bytes() + b"\\quarry_g.dds") for f in m])
    assert K.windows("p") == 2
    assert K.windows("p", write=True) == 0 and K.windows("p") == 0
    got = [json.loads(r) for r in (ext / "refs.jsonl").read_text().splitlines()]
    assert [r.get("emittance") for r in got] == [K.INSIDE, None]
    assert K.windows("p", hour=K.SUN["warm"]) == 1 and K.windows("p", write=True, hour=K.SUN["warm"]) == 0       # a leaf the day shines through
    assert [json.loads(r).get("emittance") for r in (ext / "refs.jsonl").read_text().splitlines()] == [K.SUN["warm"], None]
    glow = Image.open(tex / "quarry_g.dds").convert("RGB")
    assert max(glow.getpixel((256, 256))) < 20 < 90 < glow.getpixel((60, 256))[0]


def test_a_model_that_a_kit_writes_dark_is_named_until_it_glows(tmp_path, monkeypatch):
    from tools.kits.economy import nifs
    a, b, c = (tmp_path / f"{n}.nif" for n in ("ARGGidLamp", "ARGGidHouse", "ARGYsaLamp"))
    a.write_bytes(b"textures\\argonia\\gideon\\Amber.dds")
    b.write_bytes(b"textures\\argonia\\gideon\\quarry.dds")
    c.write_bytes(b"textures\\argonia\\gideon\\amber.dds")
    monkeypatch.setattr(nifs, "nights", lambda models, glass, *_: [1] * len(models))
    monkeypatch.setattr(K, "glows", lambda model, glass=None: False)
    assert K.unlit([a, b, c], "gideon") == ([a], [b])
    monkeypatch.setattr(nifs, "nights", lambda models, glass, *_: [2] * len(models))
    monkeypatch.setattr(K, "glows", lambda model, glass=None: True)
    assert K.unlit([a, b], "gideon") == ([], [])
    assert K.unlit([a, b], "a kit with no glass of its own") == ([], [])


def test_a_halls_hanging_lamp_that_stays_dark_is_named_and_a_rooms_window_is_not(tmp_path, monkeypatch):
    """The bronze bowls of the Governor's hall hung dark over a lit floor: only outdoor models were given their glow (F026)."""
    from tools.kits.economy import blocks, nifs
    from tools.places import kit_intake
    table = {b: {"namespace": "gideon", "model": f"{b}.nif"} for b in ("lamp", "hall", "house")}
    for b, glass in (("lamp", "amber"), ("hall", "quarry"), ("house", "quarry")):
        (tmp_path / f"{b}.nif").write_bytes(f"textures\\argonia\\gideon\\{glass}.dds".encode())
    monkeypatch.setattr(kit_intake, "load", lambda: table)
    monkeypatch.setattr(blocks, "model_file", lambda r, t: tmp_path / f"{r['base']}.nif")
    monkeypatch.setattr(nifs, "nights", lambda models, glass, *_: [1] * len(models))
    got = K.dark([{"base": "house"}], [{"base": "lamp"}, {"base": "hall"}])
    assert len(got) == 1 and "1 lantern models and 1 window models" in got[0]
