"""The list of measures a kit's builder in the cloud works from."""
from tools.places.placing.measures import rows


def test_a_held_piece_is_a_name_a_kind_and_a_box_and_what_he_barred_is_left_out():
    cup = dict(key="A|1", type="MISC", model="Clutter\\Cup.nif", name="Cup", bounds=[[-70, -70, 0], [70, 70, 140]])
    bases = [cup, dict(cup, key="A|2"), dict(cup, key="A|3", model="b.nif"), dict(cup, key="A|4", model="n.nif", nordic=True),
             dict(cup, key="A|5", model="e.nif", ench="x"), dict(cup, key="A|6", model="none.nif", bounds=None)]
    got = rows({"clutter/cup.nif": [[-35, -35, 0], [35, 35, 70]]}, bases, {"A|3"})
    assert got == [dict(id="A|1", name="cup", kind="loose", lo=[-0.5, -0.5, 0.0], hi=[0.5, 0.5, 1.0])]
    assert "model" not in got[0]
