"""No two people of a place in one set of clothes (Thorn, 2026-12-25: nine poor Dunmer in one shirt and one pair of boots)."""
from types import SimpleNamespace as N

from tools.places.stock import apart


def _it(k, slots, value=2):
    return {"key": k, "edid": k, "name": k, "slots": slots, "value": value, "ench": None, "keywords": ["ArmorClothing"]}


ITEMS = {k["key"]: k for k in (_it("shirt", 0x4), _it("smock", 0x4), _it("silk", 0x4, 90), _it("boots", 0x80), _it("clogs", 0x80),
                               {**_it("knife", 0), "keywords": []})}
GEAR = {k: {"races": ["DarkElfRace"]} for k in ("shirt", "smock", "silk", "boots", "clogs")}
FOLK = {c: N(id=c, race_id="DarkElfRace", culture_id=None, place_id="x", trade="miller", person_role_id="resident") for c in "abcdg"}


def _row(who, *worn):
    return {"person": who, "items": [{"item": k, "count": 1, "worn": True} for k in worn] + [{"item": "gold", "count": 3, "worn": False}]}


def test_everyone_after_the_first_wears_a_set_of_their_own(monkeypatch):
    monkeypatch.setattr(apart.dress, "may_wear", lambda g, p: True)
    rows = [_row(c, "knife", "shirt", "boots") for c in "abcd"]
    changed, short = apart.settle(rows, FOLK, ITEMS, set(), GEAR)
    assert len(changed) == 3 and not short and not apart.sames(rows, ITEMS, set())
    assert all("silk" not in {i["item"] for i in r["items"]} for r in rows)          # never above their station
    assert all({"knife", "gold"} <= {i["item"] for i in r["items"]} for r in rows)   # their other things stay
    assert [i["item"] for i in rows[0]["items"]] == ["knife", "shirt", "boots", "gold"]


def test_guards_share_their_issue_and_a_ring_does_not_tell_two_apart():
    rows = [_row("a", "shirt", "boots"), _row("b", "shirt", "boots", "knife"), _row("g", "shirt", "boots")]
    assert apart.sames(rows, ITEMS, {"g"}) == [["a", "b"]]


def test_one_nothing_can_be_found_for_is_said(monkeypatch):
    monkeypatch.setattr(apart.dress, "may_wear", lambda g, p: True)
    rows = [_row("a", "shirt"), _row("b", "shirt")]
    assert apart.settle(rows, FOLK, ITEMS, set(), {"shirt": GEAR["shirt"]}) == ([], ["b"])


def test_nothing_above_the_wearers_means(monkeypatch):
    monkeypatch.setattr(apart.dress, "may_wear", lambda g, p: True)
    rows = [_row("a", "shirt"), _row("b", "shirt")]
    apart.settle(rows, FOLK, ITEMS, set(), GEAR, lambda who, k: k != "smock")
    assert "smock" not in {i["item"] for i in rows[1]["items"]} and not apart.sames(rows, ITEMS, set())


def test_a_piece_with_one_weight_mesh_for_a_woman_is_not_given_to_her(monkeypatch):
    from tools.places import bodypair, wornmesh
    from tools.places.assets import resolve
    monkeypatch.setattr(wornmesh, "Gear", lambda plugins: None)
    monkeypatch.setattr(wornmesh, "_plugins", lambda keys: keys)
    monkeypatch.setattr(resolve, "Resolver", lambda derived: None)
    monkeypatch.setattr(bodypair, "addon_meshes", lambda gear, key, race, female: [f"{key}_{'f' if female else 'm'}"])
    monkeypatch.setattr(bodypair, "missing", lambda find, path: ["thin"] if path == "boots_f" else [])
    fits = apart.whole_on({"her": {"race": "R", "female": True}, "him": {"race": "R", "female": False}}, ["boots"])
    assert not fits("her", "boots") and fits("him", "boots") and fits("her", "shoes")


def test_what_is_kept_of_the_base_counts_and_a_torn_pair_is_changed(monkeypatch):
    """Thorn's build, 2026-12-26: two in one hat, one tunic and one pair of sandals, the one pair kept of the person she
    copies; and three women in boots with no thin mesh for a woman."""
    monkeypatch.setattr(apart.dress, "may_wear", lambda g, p: True)
    rows = [_row("a", "shirt", "boots"), _row("b", "shirt")]
    kept = lambda r, w: ("boots",) if r["person"] == "b" and "feet" not in w else ()  # noqa: E731
    assert not apart.sames(rows, ITEMS, set()) and apart.sames(rows, ITEMS, set(), kept) == [["a", "b"]]
    apart.settle(rows, FOLK, ITEMS, set(), GEAR, kept=kept)
    assert not apart.sames(rows, ITEMS, set(), kept)
    lone = [_row("a", "shirt", "boots")]
    apart.settle(lone, FOLK, ITEMS, set(), GEAR, fits=lambda who, k: k != "boots")
    assert "boots" not in {i["item"] for i in lone[0]["items"]}
