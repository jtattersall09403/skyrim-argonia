"""The build joins a kit place's fixed dressing by squares of ground, and nothing that lives, moves or stands alone."""
import json

import numpy as np

from tools.kits import view_cost as V
from tools.kits.economy import nifs
from tools.places import joined as J, unseen as U


def row(i, x, **k):
    return {"id": f"p.{i}", "base": k.pop("base", "Jar"), "kind": "clutter", "pos": [x, 0, 0], "rot": [0, 0, 0], "scale": 1, "space": "exterior", "cell": [0, 0], **k}


class Models:
    table: dict = {}
    rows = {b: {"bounds": [[-9, -9, 0], [9, 9, 20]]} for b in ("Jar", "Box")}

    def __init__(self, kept):
        self.kept = kept

    def __call__(self, base):
        return (self.kept / f"{base.lower()}.nif", base.lower()) if base in self.rows else None


def run(tmp_path, monkeypatch, refs):
    made = []
    monkeypatch.setattr(J, "DERIVED", tmp_path)
    monkeypatch.setattr(nifs, "write_blocks", lambda q, **k: made.extend(q))
    monkeypatch.setattr(nifs, "write_solids", lambda q, **k: None)
    tri = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], float)
    from tools.kits.economy import blocks as E
    monkeypatch.setattr(E, "as_made", lambda f: [(("clay" if "jar" in f.name else "wood", ""), f"{f.name}|0", tri, tri[:, :2].astype("f4"), tri * 0 + [0, 0, 1.], np.array([[0, 1, 2]]), np.ones((3, 4), "f4"))])
    monkeypatch.setattr(J, "cut", E.as_made)
    monkeypatch.setattr(U, "drawn", lambda pid, ground, m: {r["id"]: E.as_made(m(r["base"])[0]) for v in ground.values() for r in v})
    ids = lambda n: "fk:" + n
    return made, *J.apply(refs, "p", ids, {(0, 0): 1}, lambda x, y: (0, 0), Models(tmp_path))


def test_fixed_things_of_a_square_become_one_model_and_stay_solid_where_they_stand(tmp_path, monkeypatch):
    refs = [row(0, 10, kit={"id": "a"}), row(1, 80), row(2, 160, base="Box"), row(3, 200, seat={"on": "p.2"}), row(4, 9000)]
    before = json.loads(json.dumps(refs))
    made, own, notes = run(tmp_path, monkeypatch, refs)
    assert "4 draws made 2 in 1 squares" in notes[0]                       # clay and wood; the one alone in its square is left
    assert len(refs) == 6 and refs[4] == before[4] and refs[5]["id"] == "p.block.joined.0_0_wide"
    assert all({**a, "base": 0} == {**b, "base": 0} and a["base"].startswith("fk:stat:bare:") for a, b in zip(refs[:4], before))
    q = {g[0].name: g[2] for g in made[0]["groups"]}                       # each thing drawn where its row says, about the square's middle
    assert sorted(np.round(q["jar.nif"][::3, 0] * 70 + refs[5]["pos"][0]).tolist()) == [10, 80, 200]


def test_what_lives_moves_or_is_told_apart_stays_its_own(tmp_path, monkeypatch):
    odd = [dict(kind="container"), dict(kind="tree"), dict(persistent=True), dict(disabled=True), dict(emittance="night"), dict(by="a person"), dict(base="Fern")]
    refs = [row(i, 10 * i, kit={"id": "a"}, **k) for i, k in enumerate(odd)]
    assert not run(tmp_path, monkeypatch, refs)[1] and len(refs) == len(odd)


def test_a_carried_place_is_left_as_its_maker_joined_it(tmp_path, monkeypatch):
    refs = [row(0, 10), row(1, 80)]
    assert run(tmp_path, monkeypatch, refs)[1:] == ([], []) and len(refs) == 2


def test_a_view_counts_what_meets_the_picture_and_says_what_is_over():
    C, R = np.array([[0, 500, 0], [0, -500, 0], [600, 0, 0]], float), np.array([10., 10., 10.])
    assert V.in_view(np.zeros(3), 0, C, R).tolist() == [True, False, False]
    m = (("a.dds",), "look")
    got = [("kit pieces", "wall", C[i], 10., 7, [m]) for i in range(3)]
    c = V.count(got, np.array([True, False, True]), 40, 1)
    assert (c["draws"], c["triangles"], c["materials"]) == (2, 14, 1)
    assert V.over(c | {"layers": 91.}) == ["1 shadow lamps, budget 0", "91.0 layers, budget 90"]


def test_a_joined_model_nothing_names_is_tidied(tmp_path):
    import os
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
    import tidy
    home, root = tmp_path / "j", tmp_path / "r"
    (home / "solids").mkdir(parents=True)
    (root / "out/places/shards/p").mkdir(parents=True)
    a, b, c, new = home / "0123456789abcdef.nif", home / "solids/0123456789ab.nif", home / "aaaaaaaaaaaaaaaa.nif", home / "bbbbbbbbbbbbbbbb.nif"
    for f in (a, b, c, new):
        f.write_bytes(b"x")
        os.utime(f, (0, 0) if f != new else None)
    (root / "out/places/shards/p/plan.json").write_text(json.dumps({"m": [f"Argonia/Joined/{a.name}", f"Argonia/Joined/solids/{b.name}"]}))
    assert [f for f, _ in tidy.unused_joined([root], new.stat().st_mtime + 60, tmp_path, home)] == [c]


def test_weeds_set_to_stand_still_are_joined_and_the_same_plant_that_sways_is_not(tmp_path, monkeypatch):
    refs = [row(i, 10 * i, base="Jar", kind="tree", still=True) for i in range(3)] + [row(3, 40, base="Jar", kind="tree"), row(4, 50, base="Jar"), row(5, 60, kit={"id": "a"}, base="Box")]
    monkeypatch.setattr(Models, "sways", {"Jar"}, raising=False)
    made, own, notes = run(tmp_path, monkeypatch, refs)
    assert [r["base"].startswith("fk:stat:bare:") for r in refs[:6]] == [True, True, True, False, False, True]


def test_the_ground_of_four_squares_is_one_where_few_lamps_reach_and_four_where_many_do(tmp_path):
    refs = [row(0, 10), row(1, 80), row(2, 1500), row(3, 1580)]                # two in one square, two in the next
    assert {k: len(v) for k, v in J.squares(refs, Models(tmp_path)).items()} == {(0, 0, 40.0): 4}
    lamps = [row(9 + i, 300 * i, base="Lamp", kind="light") for i in range(9)]
    assert {k: len(v) for k, v in J.squares(refs + lamps, Models(tmp_path)).items()} == {(0, 0, 20.0): 2, (1, 0, 20.0): 2}


def test_a_street_tree_is_joined_at_the_size_it_stands_and_a_great_one_is_not(tmp_path):
    m = Models(tmp_path)
    m.sways, m.size = {"Jar"}, {"Jar": 960.0}
    small = [row(i, 10 * i, kind="tree", still=True, scale=.6) for i in range(2)]
    assert len(J.squares(small + [row(5, 50, kind="tree", still=True)], m)[(0, 0, 40.0)]) == 2


def test_what_our_own_code_planted_rests_and_a_kits_tree_says_so_or_sways():
    assert J.rests({"kind": "plant", "kit": {"plant": "foot1"}}) and J.rests({"kind": "tree", "kit": {"plant": "tree1"}, "layout": "lane"})
    assert not J.rests({"kind": "tree", "kit": {"plant": "p9"}}) and not J.rests({"kind": "tree", "layout": "lane"}) and not J.rests({"kind": "static", "kit": {"id": "a"}})


def test_one_still_fern_leaves_the_others_of_its_kind_joined(monkeypatch):
    """The growth of a street sets a fern `still`; the city's own ferns of that model, plain and joined till then, were each
    drawn alone again: 300 draws in Tsonac's heaviest view."""
    monkeypatch.setattr(J, "load", dict)
    monkeypatch.setattr("tools.places.draft.io.catalogue_bases", lambda keys: {k: {"type": t, "model": k} for k, t in (("Fern", "STAT"), ("Palm", "TREE"), ("Reed", "STAT")) if k in keys})
    monkeypatch.setattr(J, "read", lambda m, own: m.encode())
    monkeypatch.setattr(J, "plain", lambda data, still=False: [1] if still or data != b"Reed" else None)
    refs = [row(10 * i + j, 10 * j, base=b, kind="plant", **({"still": True} if j == 0 else {})) for i, b in enumerate(("Fern", "Palm", "Reed")) for j in range(3)]
    got = {r["id"] for rows in J.squares(refs, J.models_for(refs)).values() for r in rows}
    assert got == {refs[k]["id"] for k in (0, 1, 2, 3, 6)}          # a tree by its record, and a reed that sways, join only where they are told to stand still


def test_no_lamp_set_out_of_doors_casts_shadows():
    from tools.places import light_pairs as P
    from tools.places.interiors import light_table
    if not light_table():
        return
    P.shadowless.cache_clear()
    assert P.shadowless("Skyrim.esm:02F363") == "Skyrim.esm:02F364"        # BleakFallsDraugrTorch02 and its twin with no shadow
    assert P.shadowless("Skyrim.esm:088238") == "Skyrim.esm:088238"


def test_a_joined_thing_is_checked_by_the_model_its_own_row_names(tmp_path, monkeypatch):
    """Its built base is a collision-only copy with no drawn model beside it: read so, a tent has no outline, and the built
    overlap check calls stale what the draft check finds."""
    import json

    from tools.places import joined
    from tools.places.draft import io
    d = tmp_path / "spaces/exterior"
    d.mkdir(parents=True)
    (d / "refs.jsonl").write_text(json.dumps({"id": "p.TENT", "base": "Tents.esp:000001"}) + "\n")
    monkeypatch.setattr(J, "load", dict)
    monkeypatch.setattr(io, "catalogue_bases", lambda b: {x: {"model": "tents/tent.nif"} for x in b})
    things = [{"id": "p.TENT", "base": "ArgoniaPlaces.esp:000123", "model": "meshes/argonia/joined/c587ea7f8067.nif"}, {"id": "p.WALL", "model": "meshes/argonia/fort/wall.nif"}]
    joined.own_models(things, tmp_path)
    assert [t["model"] for t in things] == ["tents/tent.nif", "meshes/argonia/fort/wall.nif"]
    assert things[0]["base"] == "Tents.esp:000001"        # a rule on a pair of bases (a cooking stone under its pot) knows it too


def test_a_view_is_held_to_skyrims_heaviest_city_and_a_place_already_over_it_only_to_itself(tmp_path, monkeypatch, capsys):
    now = {"here": 3000, "base": 0}
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    (tmp_path / "newworld/places/p/place.json").write_text('{"kit": {"namespace": "x"}}')
    is_kits, built = V.kit_built, [True]
    monkeypatch.setattr(V, "kit_built", lambda p, root=None: built[0])
    monkeypatch.setattr(V, "things", lambda places, root=None, join=True: (["base" if root == tmp_path else "here"], [], [], {}))
    monkeypatch.setattr(V, "world", lambda got: [])
    monkeypatch.setattr(V, "measure", lambda got, *a: {"view": {"draws": now[got[0]], "triangles": 9, "textures": 9}, "stand": [0], "squares": {}, "kinds": V.Counter(), "tris": V.Counter(), "heavy": [], "most": [], "shadow": []})
    assert V.main(["p", "--against", str(tmp_path)]) == 1 and "HEAVY p: 3,000 draws" in capsys.readouterr().out
    now["base"] = 3100
    assert V.main(["p", "--against", str(tmp_path)]) == 0
    now.update(here=2800, base=0)
    assert V.main(["p", "--against", str(tmp_path)]) == 0
    now.update(here=3000)
    assert V.main(["p", "--check"]) == 1
    built[0] = False                                                         # carried: it stays as its maker joined it
    assert V.main(["p", "--against", str(tmp_path)]) == 0 and V.main(["p", "--check"]) == 0
    assert is_kits("p", tmp_path)
    (tmp_path / "newworld/places/p/place.json").write_text("{}")
    assert not is_kits("p", tmp_path)


def test_a_thing_modelled_for_the_hand_is_drawn_as_the_street_shows_it_and_a_card_as_it_was_made(tmp_path, monkeypatch):
    """A round post of 1,200 faces beside a leaf of 200: the post is cut, its colour and picture with it; the leaf never."""
    from tools.kits.economy import blocks as E
    from tools.places.assets import nifglb
    n, m = 60, 10
    a, z = np.meshgrid(np.arange(n + 1) * 2 * np.pi / n, np.arange(m + 1) / m)
    P = np.stack([.1 * np.cos(a), .1 * np.sin(a), z], -1).reshape(-1, 3)
    U = np.stack([a / 6.3, z], -1).reshape(-1, 2).astype("f4")
    q = np.array([(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(m) for j in range(n)])
    I = np.concatenate([q, np.stack([q[:, 1], q[:, 2] + 1, q[:, 2]], 1)])
    leaf = (("leaf", ""), "x|1", P, U, P * 0 + [0, 0, 1.], I[:200], np.ones((len(P), 4), "f4"))
    monkeypatch.setattr(E, "as_made", lambda f: [(("wood", ""), "x|0", P, U, P * 0 + [0, 0, 1.], I, np.full((len(P), 4), .5, "f4")), leaf])
    monkeypatch.setattr(nifglb, "dump", lambda b: {"shapes": [dict(hidden=False, tris=9, alpha=None), dict(hidden=False, tris=9, alpha={"flags": 512})]})
    (f := tmp_path / "ab.nif").write_bytes(b"")
    for _ in range(2):                    # made, then read as it was kept
        post, same = J.cut(f)
        assert 12 < len(post[5]) < 200 and post[:2] == (("wood", ""), "x|0") and np.allclose(post[6], .5)
        assert np.ptp(post[2][:, 2]) > .99 and np.abs(np.linalg.norm(post[2][:, :2], axis=1) - .1).max() < .02
        assert same[5] is leaf[5]


def test_a_view_is_too_heavy_only_over_skyrims_heaviest_and_over_its_own_before():
    most, asked = V.MOST, []
    before = lambda: asked.append(1) or {"draws": 100, "triangles": 2_000_000, "textures": 380}
    assert V.heavier(dict(most), before) == [] and not asked
    assert V.heavier({"draws": 2000, "triangles": 1_900_000, "textures": 381}, before) == [("textures", 381, 380)]
    assert V.heavier({"draws": 2000, "triangles": 920_296, "textures": 1}, dict) == [("triangles", 920_296, 0)]


def test_a_plane_hides_only_what_is_whole_behind_it():
    plane = [(np.array([0., 100, 0]), np.array([50., 0, 0]), np.array([0, 0, 50.]))]
    C, R = np.array([[0, 300, 0], [0, 50, 0], [140, 300, 0], [600, 300, 0], [0, 105, 0]], float), np.array([20., 5, 20, 5, 20])
    assert V.hidden(np.zeros(3), C, R, plane).tolist() == [True, False, False, False, False]


def test_what_no_eye_sees_of_a_joined_thing_is_not_drawn_and_a_changed_square_alone_is_looked_at_again(tmp_path, monkeypatch):
    """A crate pushed into a greater one: the floor of each and the side that is inside it go, a fifth of Thorn's dressing in all."""
    from tools.kits.economy import blocks as E
    P = np.array([[x, y, z] for x in (0, 1.) for y in (0, 1.) for z in (0, 1.)])
    I = np.array([q for a, b, c, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)) for q in ((a, b, c), (a, c, d))], "i4")
    crate = [(("wood", ""), "jar.nif|0", P, P[:, :2].astype("f4"), P * 0 + [0, 0, 1.], I, np.ones((8, 4), "f4"))]
    flat = np.array([[[-30, -30, 0], [30, -30, 0], [30, 30, 0]], [[-30, -30, 0], [30, 30, 0], [-30, 30, 0]]], "f4")
    (tmp_path / "cache").mkdir()
    for k, v in dict(CACHE=tmp_path / "cache", rows_of=lambda p: [], cards=lambda f: [False], earth=lambda *a: flat).items():
        monkeypatch.setattr(E, k, v)
    monkeypatch.setattr(U, "load", dict)
    monkeypatch.setattr(J, "cut", lambda f: crate)
    asked, look = [], U.Town.look
    monkeypatch.setattr(U.Town, "look", lambda self, rows, *a: asked.append(len(rows)) or look(self, rows, *a))
    a, b, c = row(0, 0), row(1, 60, scale=2) | {"pos": [60, -35, 0]}, row(2, 700)
    got = U.drawn("p", {0: [a, b], 1: [c]}, Models(tmp_path))
    gone = {k: [set(map(tuple, I)) - {tuple(int(np.abs(P - s[2][i]).sum(1).argmin()) for i in t) for t in s[5]} for s in v] for k, v in got.items()}
    assert gone["p.0"] == [{*map(tuple, I[2:4]), *map(tuple, I[8:10])}] and gone["p.1"] == gone["p.2"] == [set(map(tuple, I[8:10]))]
    assert asked == [2, 1]
    U.drawn("p", {0: [a, b], 1: [c | {"pos": [700, 40, 0]}]}, Models(tmp_path))
    assert asked == [2, 1, 1] and U.said(got["p.0"]) != U.said(got["p.1"])
