"""What a shop shows is what its own seller sells (tools/places/placing/furnish.py)."""
from tools.places.placing import furnish as F

NAMES = {"dremora": "Boots", "leather": "Leather Boots", "strips": "Leather Strips", "bow": "Bow", "loaf": "Bread"}


def test_a_word_of_the_builders_is_the_sellers_own_ware_of_that_sort(monkeypatch):
    monkeypatch.setattr(F, "_called", lambda k: NAMES[k])
    assert F.one_sort("dremora", "leather") and not F.one_sort("strips", "leather") and not F.one_sort("loaf", "bow")


def test_a_shop_whose_list_gives_its_wares_no_place_sells_from_its_best_free_top():
    row = dict(goods="for sale", put={"on": "peg shelf"})
    assert F.shop_top([row], ["a", "b", "c"], {"peg shelf": 0, "table": 3, "shelf": 1}, ["shelf", "table"]) == "table"
    hung = dict(goods="for sale", put={"in": "zone:A", "hung": "n"})      # a stretch of wall takes baskets, not his goods
    assert F.shop_top([hung], ["a", "b", "c"], {"zone:A": 3, "table": 3}, ["table"]) == "table"
    assert F.shop_top([], ["a"], {"table": 1}, ["table"]) == "table"
    assert F.shop_top([row], ["a", "b", "c"], {"peg shelf": 3, "table": 3}, ["table"]) is None
    assert F.shop_top([row], [], {}, ["table"]) is None and F.shop_top([], ["a"], {"table": 0}, ["table"]) is None


def test_the_top_whose_words_speak_of_his_goods_is_his(monkeypatch):
    monkeypatch.setattr(F, "_called", lambda k: "Spell Tome: Calm")
    assert F.speaks_of("spell books, chained", ["a"]) == 1 and F.speaks_of("wine, two silver cups", ["a"]) == 0
