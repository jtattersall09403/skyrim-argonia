"""What each building gives the player: the shares, the rows' faults, and what is owed but never a fault."""
import json

import pytest

from tools.places import programme, serves

KINDS = {k: {} for k in ("trader-general", "treasure", "trainer", "forge", "quest", "knowledge", "skill-book", "cooking-pot")}


def person(name, home, work=None, hours=0, services=()):
    r = [{"start": 22, "hours": 8, "kind": "sleep", "at": {"space": home}}]
    if work:
        r.append({"start": 8, "hours": hours, "kind": "work", "at": {"space": work}})
    return {"id": name, "name": name, "home": home, "work": {"space": work}, "routine": r, "services": list(services)}


def city(rows, folk, locks=None, stock=None, refs=None):
    rooms = {r["room"] for r in rows}
    return {"place": "p", "rows": rows, "spaces": {s: {"name": s} for s in rooms}, "folk": folk, "outer": set(rooms),
            "refs": {"exterior": [], **(refs or {})}, "kinds": KINDS, "stock": stock or {}, "gives": {3: {"give_kind_id": "forge"}},
            "locks": locks or {}}


def give(kind, **over):
    return {"kind": kind, "what": "a thing they get", **over}


def home(s, *g):
    return {"room": s, "use": "home", "gives": list(g)}


def shut(*names):
    return {n: {"kind": "home", "holders": [n]} for n in names}


def test_a_city_of_plain_homes_fails_on_every_share():
    names = [f"H{i}" for i in range(8)]
    P = city([home(n) for n in names], [person(n, n) for n in names], shut(*names))
    out = "\n".join(serves.judge(P, "city"))
    assert "homes are 100%" in out and "open by day are 0%" in out and "hold nothing for the player are 100%" in out
    assert serves.judge(P, "village") == []   # the shares are a city's and a town's


def test_a_mixed_city_passes_and_a_town_may_have_more_homes():
    rows = [home("H", give("treasure")), {"room": "S", "use": "store", "gives": [give("treasure")]},
            {"room": "F", "use": "workshop", "gives": [give("forge", seq=3)]}, {"room": "Q", "use": "hall", "gives": [give("knowledge")]}]
    P = city(rows, [person("H", "H")], shut("H"))
    assert serves.judge(P, "city") == []
    P = city(rows[:1] + [dict(rows[0], room="H2")] + rows[1:], [person("H", "H"), person("H2", "H2")], shut("H", "H2"))
    assert any("homes are 40%" in x for x in serves.judge(P, "city")) and serves.judge(P, "town") == []


def test_a_house_is_open_while_its_keeper_is_in_and_awake():
    P = city([home("H", give("treasure"))], [person("H", "H", "H", 9)], shut("H"))
    assert serves.open_hours(P, "H") == 9
    P["folk"] = [person("H", "H")]
    assert serves.open_hours(P, "H") == 0
    P["locks"]["H"]["kind"] = "public"
    assert serves.open_hours(P, "H") == 12


def test_a_room_nobody_keeps_is_open_unless_a_lock_shuts_it():
    P = city([{"room": "S", "use": "store", "gives": [give("treasure")]}], [])
    assert serves.open_hours(P, "S") == 12
    P["refs"]["S"] = [{"door": {"to_space": "exterior"}, "lock": {"level": 25}}]
    assert serves.open_hours(P, "S") == 0


@pytest.mark.parametrize("row, says", [
    ({"room": "A", "use": "store", "gives": []}, "gives the player nothing"),
    ({"room": "A", "use": "home", "gives": []}, "nobody lives in"),
    ({"room": "A", "use": "palace", "gives": [give("treasure")]}, "is none of"),
    ({"room": "A", "use": "shop", "gives": [give("treasure")]}, "nobody sells"),
    ({"room": "A", "use": "hall", "gives": [give("view")]}, "never scenery"),
    ({"room": "A", "use": "hall", "gives": [give("forge", seq=4)]}, "is no forge"),
    ({"room": "A", "use": "hall", "gives": [give("trainer")]}, "nobody to give it"),
    ({"room": "A", "use": "hall", "gives": [give("trainer", person="Nobody")]}, "is nobody of the place"),
    ({"room": "A", "use": "hall", "gives": [give("quest", quest="zz99")]}, "is no quest"),
    ({"room": "A", "use": "hall", "gives": [give("treasure", what="chest")]}, "does not say what"),
    ({"room": "A", "use": "store", "gives": [give("follower")]}, "companions"),
])
def test_each_row_fault_is_said(row, says):
    assert any(says in x for x in serves.judge(city([row], []), None))


def test_a_door_with_no_row_and_a_place_with_no_programme():
    P = city([home("H", give("treasure"))], [person("H", "H")])
    P["outer"].add("X")
    P["spaces"]["X"] = {"name": "X"}
    assert any("X (X) has no row" in x for x in serves.judge(P, None))
    assert serves.judge({**P, "rows": None}, "city") == []


def test_a_chest_and_a_teacher_not_yet_there_are_owed_never_faults():
    P = city([home("H", give("treasure"), give("trainer", person="H"))], [person("H", "H")])
    assert serves.judge(P, None) == []
    assert [x.split(": ")[1] for x in serves.owed(P)] == ["stock", "people"]
    P["stock"] = {"containers": [{"space": "H", "lock": "Novice", "items": []}]}
    P["folk"][0]["services"] = [{"kind": "trainer"}]
    assert serves.owed(P) == []


def test_open_treasure_is_a_loose_thing_or_a_container_anybody_can_open():
    P = city([home("H", give("treasure", open=True))], [person("H", "H")])
    for row, owed in (({"lock": None, "items": []}, 1), ({"lock": "Novice", "items": [{"item": "a"}]}, 1), ({"lock": None, "items": [{"item": "a"}]}, 0)):
        P["stock"] = {"containers": [{"space": "H", **row}]}
        assert len(serves.owed(P)) == owed, row


def test_the_laws_chest_of_stolen_goods_is_a_locked_chest_with_no_stock_row():
    chest = {"id": "E", "kind": "container", "lock": {"level": "Adept"}, "owner": "p.crime"}
    P = city([home("H", give("treasure"))], [person("H", "H")], refs={"H": [chest]})
    assert serves.owed(P) == []


def test_a_fort_reads_its_rows_from_the_city_it_was_built_with(tmp_path):
    f = tmp_path / "newworld/sources/programmes"
    f.mkdir(parents=True)
    (f / "c.json").write_text(json.dumps({"rooms": [home("A"), dict(home("B"), site="fort")]}))
    assert [r["room"] for r in serves.rows("c", tmp_path)] == ["A"]
    assert [r["room"] for r in serves.rows("fort", tmp_path)] == ["B"]
    assert serves.rows("other", tmp_path) is None


def test_the_builders_page_says_what_each_room_gives():
    doc = {"title": "T", "read_at": {}, "needs": [], "people": [], "who": [], "rule": [], "day": [], "forbidden": [], "soft": [],
           "rooms": [home("H", give("treasure", what="a locked chest")), {**home("C"), "whose": "house-cardruhn", "side": "front"}]}
    page = programme.page(doc)
    assert "| `H` | home |  | a locked chest |" in page
    assert "| `C` | home | House Cardruhn (front) | nothing |" in page and "### House Cardruhn" in page


def test_a_tent_furnished_out_of_doors_is_a_room_of_the_place():
    row = {"room": "Tent", "use": "home", "gives": [give("treasure", what="a locked chest")]}
    P = {**city([row], [], stock={"containers": [{"space": "exterior", "ref": "C", "lock": "Novice"}]}), "spaces": {}, "outer": set()}
    assert any("Tent is no room" in f for f in serves.judge(P, None)) and serves.owed(P)
    P["refs"] = {"exterior": [{"id": "C", "layout": "Tent"}]}
    assert not any("Tent is no room" in f for f in serves.judge(P, None)) and not serves.owed(P)
