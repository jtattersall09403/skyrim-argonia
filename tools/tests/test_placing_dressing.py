"""The city kit's dressing pieces as words: every list names a word there is, and a word stands in the make of whose house it is."""
import numpy as np
import pytest

from tools.places import kit_table
from tools.places.placing import dressing, fuller, table


def test_every_word_the_lists_ask_for_is_there():
    f, known = fuller.said(), table.words()
    asked = [w for t in f["trades"] for k in ("stand", "hang", "over") for w in t.get(k, ())] + f["one"]
    asked += [w for kind in ("stand",) for by in f[kind].values() for of in by.values() for w in of] + [w for of in f["hang"].values() for w in of]
    assert not set(asked) - set(known)


def test_a_shape_stands_in_its_own_peoples_make():
    rows = kit_table.read()

    def made(**who):
        return rows[table.fine("town", "shop", **who)["wide shop shelves"]]["kit"]
    assert made(people="saxhleel") == "ARGDreArgShopWide" and made(people="dunmer") == "ARGDreDunShopWide" and made(wealth=3) == "ARGDreImpShopWide"
    assert made(wealth=1) == rows[table.words()["wide shop shelves"]["makes"]["poor"]]["kit"] and made(wealth=1) != made(wealth=2)


def test_what_hangs_from_the_roof_is_never_hung_on_a_wall():
    piece = dict(shape="rail", kind="hung", front="-y", rooms="a shop", hang=2.4)
    names = {m: f"P{i}" for i, m in enumerate(dressing.MAKES)}
    got = dressing.said({n: dict(piece, make=m) for m, n in names.items()}, {f"k{n}": dict(kit=n, namespace="dressing") for n in names.values()})
    assert got["rail"]["kind"] == "over" and "foot" not in got["rail"] and got["rail"]["base"] == got["rail"]["makes"][""]
    low = dressing.said({n: dict(piece, make=m, hang=1.2) for m, n in names.items()}, {f"k{n}": dict(kit=n, namespace="dressing") for n in names.values()})
    assert low["rail"]["kind"] == "hung" and low["rail"]["foot"] == 1.2


def test_a_basket_in_a_shop_holds_what_the_shop_sells(monkeypatch):
    from types import SimpleNamespace as N

    from tools.places.placing import furnish
    monkeypatch.setattr(furnish, "size", lambda b: (0.1, 0.1, 0.1) if b == "Skyrim.esm:02E4F4" else (0.5, 0.5, 1.2))
    monkeypatch.setattr(furnish, "bases_of", lambda roles, of: [])
    room = N(record={}, things={"b": N(piece={"open": True, "kind": "store"}, row={})})
    lay = lambda **of: furnish.goods(dict(things=[], **of), room, roles := {})[0]["b"][0]["of"] + [roles.get("shop basket")]  # noqa: E731
    assert lay(kind="shop", sold=["Skyrim.esm:02E4F4", "Skyrim.esm:0STAFF"]) == ["shop basket", ["Skyrim.esm:02E4F4"]]
    assert "raw fish" in lay(kind="home", sold=[])


def test_a_spot_has_no_more_lamps_on_it_than_skyrims_and_the_builders_stay(monkeypatch):
    from tools.places import interiors, light_pairs
    from tools.places.placing import lamps
    monkeypatch.setattr(interiors, "light_table", lambda: {"L": {"radius": 300, "flags": ""}})
    monkeypatch.setattr(light_pairs, "light_row", lambda f, i, exterior: dict(id=i, base="L", kind="light", pos=f["pos"]) if f["base"] == "candle" else None)
    refs = {"table": dict(base="table", kind="furniture", pos=[0, 0, 0])} | {k: dict(base="candle", kind="clutter", pos=[n, 0, 80]) for n, k in enumerate(["his", *(f"goods.{i}" for i in range(8))])}
    raw = {k: dict(role="light" if k == "his" else "goods", optional=k != "his") for k in refs}
    gone = lamps.too_lit(refs, raw, [])
    assert len(gone) == 9 - interiors.LIGHTS_MAX and "his" not in gone
    assert not lamps.too_lit({k: refs[k] for k in list(refs)[:interiors.LIGHTS_MAX]}, raw, [])
    rows = [dict(v, id="p.LAY" + k.replace(".", ""), layout="R") for k, v in refs.items()]
    rows += [dict(id=r["id"] + "L", base="L", kind="light", pos=r["pos"]) for r in rows if r["base"] == "candle"]
    assert len(lamps.standing(rows)) == 9 - interiors.LIGHTS_MAX and not lamps.standing([dict(r, id=r["id"].replace("LAY", "HAND")) for r in rows])
    # a pot over its fire brings the fire's light and is no lamp: Gideon lost six of its pots to this, 2026-12-25
    pots = [dict(r, base="Skyrim.esm:1010B3") if r["base"] == "candle" else r for r in rows]
    assert not lamps.standing(pots)


def test_the_rows_that_stand_in_a_room_are_read_from_the_places_look(monkeypatch):
    from types import SimpleNamespace

    from tools.places.placing import run, scene
    refs = {"p.A": dict(id="p.A", space="Room", layout="Room"), "p.B": dict(id="p.B", space="Room"), "p.C": dict(id="p.C", space="Other", layout="Room")}
    for held in (refs, list(refs.values())):
        monkeypatch.setattr(scene, "look_of", lambda *a, held=held: SimpleNamespace(refs=held))
        assert [r["id"] for r in run._rows("p", "Room", None)] == ["p.A", "p.B"]
        assert [r["id"] for r in run._old("p", "Room", None, set(), "Room")] == ["p.A"]
    assert "sc.refs" not in __import__("inspect").getsource(run.place_layout)       # the placing scene holds no rows


def test_a_letter_rack_holds_papers_and_never_supper(monkeypatch):
    from types import SimpleNamespace as N

    from tools.places.placing import furnish
    monkeypatch.setattr(furnish, "size", lambda b: (0.1, 0.1, 0.1))
    monkeypatch.setattr(furnish, "bases_of", lambda roles, of: list(of))
    monkeypatch.setattr(furnish, "enough", lambda *a: False)       # as where too few shapes of paper fit
    import numpy as np
    top = dict(outline=np.array([[0, 0], [1, 0], [1, 0.3], [0, 0.3]]))
    rack = N(record={}, parts={}, things={"rack": N(piece=dict(kind="shelf", tops=[top], size=[1, 0.3, 0.6]))})
    row = dict(id="r", role="goods", put={"on": "rack"}, why="")
    roles = {q: [q] for q in ("scrolls", "papers", "book", "shelf jar", "cup", "small food", "keepsake")}
    of = {g: furnish.goods(dict(things=[dict(row, goods=g)]), rack, dict(roles))[0]["rack"][0]["of"] for g in ("papers", "household")}
    assert "book" in of["papers"] and not {"cup", "small food"} & set(of["papers"]) and "cup" in of["household"]


def test_a_builders_words_are_read_before_a_room_is_placed():
    import json

    from tools.places.placing import check_words as c
    goods, story = (json.loads((c.HERE / f).read_text()) for f in ("goods.json", "story.json"))
    pieces = {"table": dict(kind="table", tops=[1]), "household chest": dict(kind="container", tops=[1], lid=True)}
    rows = [dict(id="t", piece="table", put={"against": "n", "in": "zone:A"}), dict(id="c", piece="houshold chest", put={"against": "wall"}), dict(id="k", piece="household chest", put={"middle": "zone:B"}),
            dict(id="g", role="goods", goods="papers", put={"on": "t"}, why="a chart, twine, scissors"), dict(id="h", role="goods", goods="food", put={"on": "t"}, why="."), dict(id="i", role="goods", goods="household", put={"on": "k"}, why=".")]
    said = "\n".join(c.room_words(dict(things=rows), {}, ["zone:A"], pieces, goods["roles"], goods, story))
    for w in ("nearest: household chest", "`against: wall` is no side", "called 'zone:B'", "loose scissors", "'food' is no kind", "whose lid opens"):
        assert w in said, w
    assert "chart" not in said and "twine" not in said and "t:" not in said.split()
    out = c.room_words(dict(things=[]), dict(outdoors=True, people=[dict(who="the guard", position=[0, 0, 0, 0]), dict(who="the cook", at="t")]), [], pieces, goods["roles"], goods, story)
    assert len(out) == 1 and "the guard" in out[0]


def test_every_word_that_goods_stand_for_has_a_common_role_or_a_held_thing():
    import json

    from tools.places.placing import check_words as c
    goods, story = (json.loads((c.HERE / f).read_text()) for f in ("goods.json", "story.json"))
    assert not set(story["things"]) & set(story["none"])
    for w in ("rope", "twine", "cord", "chart", "map", "scroll", "cloth", "dye", "dough", "oil", "resin", "board"):
        assert any(":" in b or b in goods["roles"] for b in story["things"][w]), w
    for kind in ("stores", "clothes", "fuel"):
        for where, sets in goods["kinds"][kind].items():
            assert any(q in goods["roles"] for s in sets for q in s), (kind, where)


def test_a_hung_thing_whose_tie_is_off_the_beam_is_let_down_on_a_cord():
    from types import SimpleNamespace as N

    from tools.places.placing.furnish import let_down
    t = N(world=lambda p: np.array([[p[0], p[1]]]), pose=[0.0, 0.0, 1.8, 0.0])

    def under(gap):       # the roof is this far over the thing's highest point
        return N(world=N(cast=lambda o, d: np.array([gap + 0.02])))
    assert let_down(under(0.05), t, 1.8, (0, 0, 0.7), foot=False) == {}
    got = let_down(under(0.6), t, 1.8, (0, 0, 0.7), foot=False)
    assert got["cord"][0] == 75 and got["pose"][2] == pytest.approx(1.8 - 0.15, abs=0.01)         # lower by what the cord is over, never up into the beam
    assert let_down(under(0.6), t, 1.8, (0, 0, 0.7))["cord"][0] == 50                             # a lantern at a wanted height hangs no lower


def test_a_works_hangs_tools_and_shelves_and_never_a_mirror():
    """A rich smith's forge was given three mirrors and two tapestries."""
    for kind, trade in (("works", "smith"), ("store", "quay clerk")):
        assert not {"mirror", "tapestry", "painting"} & set(fuller.words(kind, "pale-green", 3, trade)[1])


def test_a_guards_widow_who_cooks_is_no_guard():
    cook = "cook of the market, a dead guard's widow"
    assert "weapon rack" not in fuller.words("inn", "", 2, cook)[0] and "weapon rack" in fuller.words("inn", "", 2, "guard of the market")[0]
    salter = fuller.words("works", "", 2, "hired hand at the salt works, who guards the shed")[0]      # guarding a shed at night makes no guard room of a works
    assert "straw post" not in salter and "weapon rack" not in salter and salter[0] == "open sack stand"


def test_a_loaf_on_a_shelf_that_is_only_drawn_falls(monkeypatch):
    from tools.places import draft_bundle
    from tools.places.placing import borne, hung
    from tools.places.placing.geom import box

    def slab(x0, y0, z0, x1, y1, z1):
        return np.asarray(box(x0, y0, z0, x1, y1, z1), float).reshape(-1, 3, 3) * 70
    shapes = {"loaf": slab(-.1, -.1, 0, .1, .1, .1), "shelf": np.concatenate([slab(-1, -.3, .97, 1, 0, 1)]), "floor": slab(-3, -3, -.1, 3, 3, 0)}
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {k: dict(type="ALCH" if k == "loaf" else "STAT", edid=k) for k in shapes})
    monkeypatch.setattr(borne, "solid", shapes.get)
    monkeypatch.setattr(hung, "_reach", lambda b: 300.0)
    stand = [dict(id="s", base="shelf", pos=[0, 0, 0]), dict(id="f", base="floor", pos=[0, 0, 0])]
    refs = {"held": dict(base="loaf", pos=[0, -10, 70.2]), "off": dict(base="loaf", pos=[40, 12, 70.2]), "on it": dict(base="loaf", pos=[40, 12, 77.4])}
    got = borne.falling(refs, stand)
    assert set(got) == {"off", "on it"} and "100 cm" in got["off"]


def test_goods_are_laid_only_where_a_top_is_solid():
    import numpy as np

    from tools.places.placing import lay
    t, f = np.array([1.0, 0.0]), np.array([0.0, 1.0])

    def drawn(o, d, most=30.0):
        return np.full(len(o), 0.08 if d[2] < 0 else most)

    def solid(o, d, most):          # a sill drawn to its front edge, and solid only behind it
        return np.where(np.asarray(o)[:, 1] < 0.0, np.asarray(o)[:, 2] - 0.9, np.inf)
    g = lay.Ground.built(drawn, [0, 0, 0.9], t, f, (0.5, 0.5, 0.2, 0.2), solid=solid)
    y = (np.nonzero(np.isfinite(g.h))[1] + g.lo[1] + 0.5) * lay.CELL
    assert len(y) and y.max() < 0.0 and y.min() < -0.15

    class Rack:
        def __init__(self, tris):
            from tools.places.placing.geom import Rays
            self.bears = Rays(np.asarray(tris, float))
    half = [[[-1, -1, 0.9], [0, -1, 0.9], [0, 1, 0.9]], [[-1, -1, 0.9], [0, 1, 0.9], [-1, 1, 0.9]]]
    for tris, left in ((half, True), (np.zeros((0, 3, 3)), False)):
        g = lay.Ground.built(drawn, [0, 0, 0.9], t, f, (0.5, 0.5, 0.2, 0.2))
        g.on_solid(Rack(tris))
        x = (np.nonzero(np.isfinite(g.h))[0] + g.lo[0] + 0.5) * lay.CELL
        assert bool(len(x)) is left and (not left or x.max() < 0.01)


def test_a_jar_over_its_new_shelf_is_laid_down_and_never_into_what_is_drawn(monkeypatch):
    import numpy as np

    from tools.places import draft_bundle
    from tools.places.placing import borne, hung
    from tools.places.placing.geom import box

    def b(z0, z1, w):
        return np.asarray(box(-w, -w, z0, w, w, z1), float).reshape(-1, 3, 3)
    solids = {"jar": b(0, 10, 4), "shelf": b(0, 60, 30)}
    looks = {"jar": b(0, 10, 4), "shelf": b(0, 60, 30)}
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {"jar": {"type": "MISC"}, "shelf": {"type": "STAT"}})
    monkeypatch.setattr(hung, "_reach", lambda base: 50)

    def rows():
        return [dict(id="s", base="shelf", pos=[0, 0, 0]), dict(id="j", base="jar", pos=[0, 0, 70.0], layout="x")]
    monkeypatch.setattr(borne, "solid", lambda base: solids[base])
    monkeypatch.setattr(borne, "drawn", lambda base: looks[base])
    got = rows()
    down, left = borne.settle(got)
    assert abs(got[1]["pos"][2] - 60) < 0.5 and list(down) == ["j"] and not left
    looks["shelf"] = b(0, 70, 30)                 # a board drawn where nothing is solid: the jar would sink into it
    got = rows()
    down, left = borne.settle(got)
    assert not down and got[1]["pos"][2] == 70 and len(left) == 1


def test_what_falls_far_is_taken_up_and_a_promised_thing_never(monkeypatch, tmp_path):
    import json

    from tools.places.placing import borne, loose
    folder, stock = tmp_path / "gideon", tmp_path / "gideon.json"
    folder.mkdir()
    (folder / "formids.json").write_text('{"LAY1": 1, "LAY2": 2, "LAY3": 3}')
    (folder / "promises.jsonl").write_text('{"refs": ["LAY2"]}\n')
    stock.write_text(json.dumps({"loose": [{"id": "LAY1", "why": loose.WHY + "goods"}, {"id": "LAY3", "why": "the key he dropped"}]}))
    said = borne.spoken_of(folder, stock)
    assert "LAY1" not in said and "LAY2" in said and "LAY3" in said
    stock.write_text(json.dumps({"containers": [{"ref": "LAY4", "cites": ["fill:words"]}, {"ref": "LAY5", "cites": ["place_give:x/1"]}]}))
    said = borne.spoken_of(folder, stock, by="fill:words")       # the smugglers' strongbox stays, a tool's own barrel does not (2026-12-26)
    assert "LAY5" in said and "LAY4" not in said and "LAY4" in borne.spoken_of(folder, stock)
    refs = tmp_path / "refs.jsonl"
    refs.write_text('{"id": "a.LAY1"}\n{"id":"a.LAY2"}\n')
    borne.take_up(refs, {"a.LAY1"})
    assert refs.read_text() == '{"id":"a.LAY2"}\n'


def test_a_jar_filled_by_hand_is_not_swapped_for_one_that_stays_shut():
    """Gideon's scriptorium passage, 2026-12-26: a second run gave the list's own shut jar where the stock had written of the open one."""
    from tools.places.placing import run
    old = [{"id": "J", "base": "opens", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0, "kind": "container"}]
    new = {"jar": {"base": "shut", "pos": [0.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": 1.0, "kind": "static"}}

    def ops(lay):
        return [o["op"] for o in run._ops("p", "exterior", "yard", {"jar": "J"}, new, {"jar": {"id": "jar"}}, old, set(), None, dict, lay)]
    assert ops({"given": {"J"}}) == [] and ops({}) == ["ref.remove", "ref.add"]
