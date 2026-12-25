"""A copied room's beds are read as the room is built: a source piece swapped for a bed sleeps, one taken out does not."""
from tools.places.draft import check


def test_a_source_cot_swapped_for_a_bed_is_a_bed_and_a_removed_one_is_gone():
    src = [{"id": "s:cot", "base": "k:cot", "kind": "furniture", "pos": [0, 0, 0]},
           {"id": "s:bed", "base": "k:bed", "kind": "furniture", "pos": [5, 0, 0]},
           {"id": "s:x", "base": "k:x", "kind": "clutter", "pos": [9, 0, 0]}]
    rows = [{"id": "s:cot", "src": "s:cot", "base": "k:newbed", "pos": [1, 1, 0]},
            {"id": "s:bed", "src": "s:bed", "removed": True}]
    got = {r["id"]: r for r in check.swapped_in(src, rows)}
    assert got["s:cot"]["base"] == "k:newbed" and got["s:cot"]["pos"] == [1, 1, 0]
    assert "s:bed" not in got and got["s:x"]["base"] == "k:x"


def test_an_inns_let_bed_is_looked_for_in_the_room_it_stands_in():
    from tools.places.draft.check import inn_beds
    keeper = {"id": "p.K", "role": "service-giver", "work": {"space": "CommonRoom"}, "services": [{"kind": "inn-room", "room_bed": "B1"}]}
    guard = {"id": "p.G", "role": "guard", "bed": {"space": "CommonRoom", "ref": "B9"}}
    beds = {("CommonRoom", "B9"): 1, ("Lodging", "B1"): 1, ("Lodging", "B2"): 1}
    assert inn_beds([keeper, guard], beds, {("CommonRoom", "B9"): [guard]}) == []
    assert "every bed of Lodging is owned" in inn_beds([keeper], beds, {("Lodging", "B1"): [guard]})[0]
    no_house = {**keeper, "services": [{"kind": "inn-room"}]}
    assert len(inn_beds([no_house, guard], beds, {("CommonRoom", "B9"): [guard]})) == 2
