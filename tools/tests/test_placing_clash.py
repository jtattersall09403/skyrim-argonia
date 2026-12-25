"""Two shapes in one place, each way it can happen (tools/places/placing/clash.py), and a thing's own shape
(body.py)."""
from tools.tests.placing_kit import kit_eval, needs_kit

CODE = """
from tools.places.placing.body import Body, Posed
from tools.places.placing import clash
def pair(a, b, resting=False):
    r = clash.meets(a, b, resting)
    return None if r is None else r[0]
chest = Body.box('chest', 1.0, 0.6, 0.5)
cup = Body.box('cup', 0.1, 0.1, 0.12)
table = Body.measure('table', np.concatenate([box(-0.8, -0.4, 0.7, 0.8, 0.4, 0.76)] + [
    box(x, y, 0.0, x + 0.06, y + 0.06, 0.7) for x in (-0.8, 0.74) for y in (-0.4, 0.34)]))
openbox = Body.measure('openbox', np.concatenate([box(-0.8, -0.3, 0.03, 0.8, 0.3, 0.06), box(-0.8, -0.3, 0.0, 0.8, -0.27, 0.5), box(-0.8, 0.27, 0.0, 0.8, 0.3, 0.5)]))
sack = Body.box('sack', 0.5, 0.4, 0.6)
out = dict(
    sack_in_open_box=clash.shadow(Posed(sack, (0, 0, 0)), Posed(openbox, (0, 0, 0))) > clash.SUNK,
    sack_by_open_box=clash.shadow(Posed(sack, (0, 0.55, 0)), Posed(openbox, (0, 0, 0))) > clash.SUNK,
    apart=pair(Posed(chest, (0, 0, 0)), Posed(chest, (2, 0, 0))),
    side_by_side=pair(Posed(chest, (0, 0, 0)), Posed(chest, (1.0, 0, 0))),
    overlapping=pair(Posed(chest, (0, 0, 0)), Posed(chest, (0.5, 0.2, 0))),
    same_place=pair(Posed(chest, (0, 0, 0)), Posed(chest, (0, 0, 0))),
    cup_inside=pair(Posed(cup, (0, 0, 0.2)), Posed(chest, (0, 0, 0))),
    cup_on_chest=pair(Posed(cup, (0, 0, 0.5)), Posed(chest, (0, 0, 0)), True),
    cup_on_chest_not_said=pair(Posed(cup, (0, 0, 0.5)), Posed(chest, (0, 0, 0))),
    chair_under_table=pair(Posed(Body.box('stool', 0.4, 0.4, 0.45), (0, 0, 0)), Posed(table, (0, 0, 0))),
    chest_through_table_leg=pair(Posed(chest, (0.6, 0.3, 0)), Posed(table, (0, 0, 0))),
    table=dict(slab=table.slab, feet=int(table.foot.max()) + 1, top=round(table.top().z, 2),
               top_area=round(table.top().area, 2)),
    chest=dict(slab=chest.slab, top=round(chest.top().z, 2)),
    turned=[round(v, 3) for v in Posed(chest, (1, 1, 0), 90).box()[1].tolist()],
)
"""


@needs_kit
def test_each_way_two_shapes_share_space_is_told_and_contact_is_not(tmp_path):
    r = kit_eval(tmp_path, CODE)
    assert r["apart"] is None and r["side_by_side"] is None and r["cup_on_chest"] is None, r
    assert (r["cup_on_chest_not_said"], r["chair_under_table"]) == (None, None), r
    assert r["overlapping"] == "crosses" and r["chest_through_table_leg"] == "crosses", r
    assert r["same_place"] == "coincident" and r["cup_inside"] == "inside", r


@needs_kit
def test_a_body_knows_its_feet_and_its_top(tmp_path):
    r = kit_eval(tmp_path, CODE)
    assert abs(r["table"].pop("top_area") - 1.28) < 0.06 and r["table"] == {"slab": False, "feet": 4, "top": 0.76}, r
    assert r["chest"] == {"slab": True, "top": 0.5} and r["turned"] == [1.3, 1.5, 0.5], r


@needs_kit
def test_a_sack_leans_on_an_open_box_and_never_stands_in_it(tmp_path):
    r = kit_eval(tmp_path, CODE)
    assert r["sack_in_open_box"] is True and r["sack_by_open_box"] is False, r
