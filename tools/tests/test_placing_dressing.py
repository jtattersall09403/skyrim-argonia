"""The city kit's dressing pieces as words: every list names a word there is, and a word stands in the make of whose house it is."""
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
    room = N(record={}, things={"b": N(piece={"open": True, "kind": "store"})})
    lay = lambda **of: furnish.goods(dict(things=[], **of), room, roles := {})[0]["b"][0]["of"] + [roles.get("shop basket")]  # noqa: E731
    assert lay(kind="shop", sold=["Skyrim.esm:02E4F4", "Skyrim.esm:0STAFF"]) == ["shop basket", ["Skyrim.esm:02E4F4"]]
    assert "raw fish" in lay(kind="home", sold=[])
