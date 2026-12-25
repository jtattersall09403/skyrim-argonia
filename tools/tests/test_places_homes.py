"""A house for sale (tools/places/homes.py): its doors need its key, its seller gives the key for gold, and the talk stops
once the player has it."""
import json
import tempfile
import unittest
from pathlib import Path

from tools.places import homes

ROW = {"space": "GalleryHouse", "seller": "t.steward", "price": 5000, "key": "Gallery House Key", "prompt": "I'd like to buy it. ({price} gold)",
       "reply": "Here is the key.", "short": "Come back with the gold."}


class Sale(unittest.TestCase):
    def plan(self, row=None, lived=False):
        said, ids = [], {}
        refs = [{"id": "d", "fk": "P:1", "space": "exterior", "door": {"to_space": "GalleryHouse"}}, {"id": "x", "fk": "P:2", "space": "exterior"}]
        folk = [{"id": "t.steward", "home": "GalleryHouse" if lived else "Palace"}]
        people = {"npcs": [{"id": "t.steward", "fk": "P:9"}]}
        stock = {"keys": []}
        with tempfile.TemporaryDirectory() as t:
            if row:
                (Path(t) / homes.FILE).write_text(json.dumps(row) + "\n")
            got = homes.plan("t", Path(t), folk, people, refs, stock, lambda k: ids.setdefault(k, f"P:{len(ids) + 100}"), said.append)
        return got, refs, stock, said

    def test_a_place_with_no_house_for_sale_plans_nothing(self):
        got, refs, stock, said = self.plan()
        self.assertEqual((got, stock["keys"], said), (None, [], []))
        self.assertNotIn("lock", refs[0])

    def test_the_door_needs_the_key_the_seller_gives(self):
        got, refs, stock, said = self.plan(ROW)
        s = got["sales"][0]
        self.assertEqual(said, [])
        self.assertEqual(refs[0]["lock"], {"level": homes.NEEDS_KEY, "key": s["key"]})
        self.assertNotIn("lock", refs[1])
        self.assertEqual([k["fk"] for k in stock["keys"]], [s["key"]])
        self.assertIn("5000", s["prompt"])

    def test_a_house_somebody_lives_in_or_nobody_sells_is_refused(self):
        self.assertTrue(any("lives there" in x for x in self.plan(ROW, lived=True)[3]))
        self.assertTrue(any("nobody" in x for x in self.plan({**ROW, "seller": "t.ghost"})[3]))

    def test_the_read_back(self):
        got = self.plan(ROW)[0]
        s = got["sales"][0]
        has = {"fn": "GetItemCount", "item": s["key"], "op": "EqualTo", "value": 0}
        sale = {"fk": s["info"], "conditions": [has, {"fn": "GetGold", "op": "GreaterThanOrEqualTo", "value": 5000}],
                "scripts": [{"name": homes.SCRIPT}], "fragment": {"on_end": "Fragment_End"}}
        short = {"fk": s["short_info"], "conditions": [has]}
        self.assertEqual(homes.dump_problems("GalleryHouse", got, {"topics": [{"infos": [sale, short]}]}), [])
        short["conditions"] = []
        self.assertTrue(homes.dump_problems("GalleryHouse", got, {"topics": [{"infos": [sale, short]}]}))


if __name__ == "__main__":
    unittest.main()
