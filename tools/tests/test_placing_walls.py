"""The walls of a room composed bay by bay (tools/places/placing/walls.py), on a made-up room."""
import numpy as np

from tools.places.placing import density, fuller, wallread
from tools.tests.placing_kit import box, kit_eval, needs_kit, room

CODE = """
import json
import numpy as np
from tools.places.placing import scene, walls
from tools.places.placing.space import Space

class Thing:
    def __init__(self, row, piece, pose, on=None):
        self.id, self.row, self.piece, self.pose, self.on = row['id'], row, piece, [float(v) for v in pose], on
    def world(self, xy):
        c, s = np.cos(self.pose[3]), np.sin(self.pose[3])
        return np.asarray(xy, float) @ np.array([[c, s], [-s, c]]) + self.pose[:2]
    def way(self, own):
        c, s = np.cos(self.pose[3]), np.sin(self.pose[3])
        return np.array([s, -c]) if own == '-y' else np.array([-s, c])
    def layers(self):
        return [(l['z'][0] + self.pose[2], l['z'][1] + self.pose[2], [self.world(o) for o in l['outlines']]) for l in self.piece['layers']]
    def middle(self):
        return self.world(self.piece['middle'])

def piece(w, d, h, kind):
    return dict(size=[w, d, h], kind=kind, front='-y', middle=[0, 0], layers=[dict(z=[0, h], outlines=[[[-w/2, -d/2], [w/2, -d/2], [w/2, d/2], [-w/2, d/2]]])])

class Room:
    pass

sp = Space(scene.synthetic(A['shell'], {}, {'arrival': [0.0, -2.0, 0.0]}, ways=[('the foot of stair s', [-2.0, 2.2], [-1.0, 2.2], 0.0)] if 'stair' in A else ()))
r = Room()
r.pieces = {'chest of drawers': piece(1.2, 0.5, 0.95, 'container'), 'tapestry': piece(1.38, 0.02, 1.2, 'hung'), 'small hanging': piece(0.62, 0.02, 1.0, 'hung'), 'store barrel': piece(0.6, 0.6, 0.9, 'container'), 'tied sack': piece(0.5, 0.4, 0.6, 'store')}
first = dict(id='drawers', piece='chest of drawers', put={'against': 'n'})
r.things = {'drawers': Thing(first, r.pieces['chest of drawers'], [0.6, 2.23, 0.0, 0.0])}
rows = [first]
if int(A['his']):
    rows.append(dict(id='cloth', piece='small hanging', put={'hung': 'n'}))
    r.things['cloth'] = Thing(rows[-1], r.pieces['small hanging'], [1.0, 2.48, 1.3, 0.0])
c = walls.Composer(sp, r, rows, 'home', '', 2, 'test')
c.floor = 30
c.stand(0.14, 0.4)
c.again()
c.hang(2)
out = dict(rows=[q['id'] for q in c.out], things={i: dict(at=t.pose, kind=t.piece['kind'], word=t.row['piece'], size=t.piece['size'], mid=[float(v) for v in t.middle()]) for i, t in r.things.items()}, bays=[[b.width, b.first] for b in c.bays], walls=[f.height for f in c.faces])
"""


def shell():
    """A room 6 by 5 m with a post in its east wall."""
    return np.concatenate([room(6.0, 5.0), box(2.85, -0.1, 0.0, 3.0, 0.1, 2.6)])


@needs_kit
def test_the_foot_of_a_wall_is_filled_with_every_way_left_open(tmp_path):
    got = kit_eval(tmp_path, CODE, shell=shell(), his=np.array(0))
    stood = {i: t for i, t in got["things"].items() if t["kind"] in ("store", "container") and i != "drawers"}
    assert len(stood) >= 3, got
    for t in stood.values():
        x, y = t["mid"]
        assert min(3 - abs(x), 2.5 - abs(y)) < 0.45, t            # against a wall
        assert np.hypot(x, y + 2.0) > 0.5, t                       # and never where a visitor comes in
    assert max(sum(t["word"] == w for t in stood.values()) for w in {t["word"] for t in stood.values()}) <= 3


@needs_kit
def test_a_wall_set_back_over_its_dado_is_a_wall(tmp_path):
    """A closing shell's walls stand 6 cm behind the face of their dado: the survey gives them the dado's height."""
    dado = np.concatenate([box(-3.0, 2.44, 0.0, 3.0, 2.5, 0.8), box(-3.0, -2.5, 0.0, -2.94, 2.5, 0.8), box(2.94, -2.5, 0.0, 3.0, 2.5, 0.8)])
    got = kit_eval(tmp_path, CODE, shell=np.concatenate([room(6.0, 5.0), dado]), his=np.array(0))
    assert min(got["walls"]) < 1.6 and len(got["walls"]) >= 4 and got["bays"], got["walls"]
    assert any(t["kind"] in ("store", "container") and i != "drawers" for i, t in got["things"].items())


@needs_kit
def test_nothing_is_added_at_a_stairs_foot_nor_counted_there(tmp_path):
    got = kit_eval(tmp_path, CODE, shell=shell(), his=np.array(0), stair=np.array(1))
    added = [t for i, t in got["things"].items() if t["kind"] in ("store", "container") and i != "drawers"]
    assert added
    for t in added:
        x, y = t["mid"]
        assert np.hypot(max(-2.0 - x, x + 1.0, 0.0), y - 2.2) > 0.6 + min(t["size"][:2]) / 2 - 0.1, t


@needs_kit
def test_a_builders_cloth_is_brought_onto_the_middle_of_what_stands_under_it(tmp_path):
    got = kit_eval(tmp_path, CODE, shell=shell(), his=np.array(1))
    c = got["things"]["cloth"]
    assert abs(c["mid"][0] - 0.6) < 0.05 and 0.15 < c["at"][2] - 0.95 < 0.75, c
    shown = [t for t in got["things"].values() if t["kind"] == "hung"]
    assert len(shown) <= 2, shown                                  # a room of 30 m2 shows no crowd of cloths


def test_what_lies_on_a_shelf_is_not_read_as_hung():
    bay = dict(width=2.0, foot=[dict(what="shelf", name="Shelf", at=0.0, wide=1.5, low=0.0, high=1.8)],
               hung=[dict(what="tools and pans", name="Basket", at=0.2, wide=0.3, low=1.0, high=1.3), dict(what="cloth", name="Banner", at=0.0, wide=1.0, low=2.1, high=3.2)], window=[])
    assert [h["name"] for h in wallread.hangs(bay)] == ["Banner"]


def test_a_room_barer_than_the_barest_tenth_is_said_in_words():
    aim = {k: [1.0, 2.0, 3.0] for k in ("furniture_10m2", "small_10m2", "hung_10m_wall")} | {"wall_used": [0.4, 0.6, 0.8], "floor_bare": [0.6, 0.7, 0.8], "tops_bare": [0.5, 0.6, 0.7]}
    got = dict(furniture_10m2=2.5, small_10m2=2.0, hung_10m_wall=1.5, wall_used=0.3, floor_bare=0.85, tops_bare=0.1)
    under, bare = fuller.below(got, aim)
    assert len(under) == 3 and len(bare) == 2 and any("15% floor covered" in w for w in bare)


def test_a_places_table_names_the_rooms_under_the_middle_of_their_kind():
    aim = fuller.measured()["home"]
    full = dict(floor_bare=aim["floor_bare"][1] - 0.02, wall_used=aim["wall_used"][1] + 0.02, furniture_10m2=3, small_10m2=5)
    text, short = density.table("nowhere", {"Mirrim": full, "Hessa": dict(full, floor_bare=0.95), "SeaCave": dict(full, floor_bare=1.0)}, {"Mirrim": "home"})
    assert short == ["Hessa", "SeaCave"] and "near or over" in text and "1 of 3 rooms done" in text


def test_no_word_of_ours_is_a_piece_with_its_makers_script():
    import pytest
    import re
    from pathlib import Path

    from tools.places.stock import split
    from tools.places.stock.plan import plugins_of
    from tools.places.stock.records import Records
    keys = set()
    for f in ("words.json", "palettes.json", "palettes_outdoors.json"):
        keys |= set(re.findall(r'"([^"]+\.es[mpl]:[0-9A-F]{6})"', (Path(density.__file__).parent / f).read_text()))
    try:
        rec = Records.load(plugins_of(keys))
    except FileNotFoundError:
        pytest.skip("a machine without the game's files")
    fine = split.rules().get("harmless_scripts", ())
    assert not {k: s for k in keys if (s := [x for x in (rec.item(k) or {}).get("scripts") or [] if x not in fine])}


def test_an_office_is_read_against_the_rooms_its_own_words_say_it_is():
    from tools.places.placing import fuller
    assert fuller.of_kind("office", 2, "the copyists' room")[1] == "books and learning"
    assert fuller.of_kind("office", 2, "the hearing room") == ("hall", "hall")
    assert fuller.of_kind("office", 2, "the shipping desk")[1] == "store or works"
    assert fuller.of_kind("home", 2, "a court clerk")[1] == "home"


def test_no_kind_of_room_is_passed_as_bare_by_its_use():
    import json

    from tools.places.placing import density, fuller
    from tools.places.placing import table as shapes
    said = fuller.said()
    kinds = json.loads(density.OUT.read_text())["kinds"]
    known = shapes.words()
    for k, theirs in said["kinds"].items():
        assert theirs in kinds, f"a {k} has no figures of Skyrim's to be held to"
        ours = said["same"].get(k, k)
        assert ours in said["goods"], k
        assert said["stand"][ours][""], f"nothing is said to stand in a {k}"
        assert not [w for of in said["stand"][ours].values() for w in of if w not in known], k
    for name, kind in (("SaltHold", "ship's hold"), ("RuctionHall", "hall"), ("Gaol", "old prison"), ("WatchCellar", "cellar"), ("RoomOfHands", "cave shrine"),
                       ("DrownedHall", "flooded ruin"), ("Katariah01", "ship's hold")):
        assert next(k for k, w in density.GUESS if density.re.search(w, name, density.re.I)) == kind


def test_a_great_room_may_have_more_of_a_word_than_a_small_one():
    from tools.places.placing import walls
    c = walls.Composer.__new__(walls.Composer)
    c.kind, c.floor = "store", 20.0
    small = c.most("store barrel"), c.most("stack of crates")
    c.floor = 130.0
    assert small == (3, 1) and (c.most("store barrel"), c.most("stack of crates")) == (6, 4)
    c.kind = "hall"
    assert c.most("candle stand") == 3


def test_a_places_count_says_what_each_room_is_under():
    aim = fuller.measured()["home"]
    full = dict(floor_bare=aim["floor_bare"][1] - 0.02, wall_used=aim["wall_used"][1] + 0.02, furniture_10m2=3, small_10m2=5)
    rooms = {"Mirrim": dict(full), "Hessa": dict(full, floor_bare=0.95)}
    density.table("nowhere", rooms, {"Mirrim": "home", "Hessa": "home"})
    assert rooms["Mirrim"]["under"] == [] and rooms["Hessa"]["under"] == ["floor"] and rooms["Hessa"]["like"] == "home"


def test_a_store_is_filled_with_stores_before_its_clerks_shelves():
    stand = fuller.words("store", "", 2, "a tally clerk")[0]
    assert stand.index("stack of crates") < stand.index("scroll rack")
    stand = fuller.words("works", "", 2, "a carver")[0]
    assert stand[0] == "half-carved block"


def test_a_shelf_is_stood_only_where_a_person_has_room_before_it():
    from types import SimpleNamespace as N
    import numpy as np
    from tools.places.placing import walls
    g = walls.Ground.__new__(walls.Ground)
    g.sp = N(survey=N(lo=np.zeros(3)))
    outline = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 1.4], [0.0, 1.4]])
    shelf = N(layers=lambda: [(0.0, 1.0, [outline])], piece=dict(front="-y"), way=lambda f: np.array([0.0, -1.0]))
    lv = dict(floor=np.ones((40, 40), bool), taken=np.zeros((40, 40), bool), org=np.zeros(2, int))
    none = np.zeros((40, 40), bool)
    assert g.reached(lv, shelf, none)
    lv["taken"][:, :10] = True          # half a metre of floor before it, and a person wants 0.91
    assert not g.reached(lv, shelf, none)


def test_a_room_with_nothing_in_it_counts_as_under_the_mark():
    from tools.places.placing import density
    rooms = {"Yard": {"empty": True}}
    text, short = density.table("nowhere", rooms, {"Yard": "home"})
    assert short == ["Yard"] and "| Yard | home | 0% |" in text and rooms["Yard"] == {"empty": True, "like": "home", "under": ["floor", "walls"]}


def test_a_room_s_kind_once_settled_is_not_guessed_from_its_name():
    """Thorn's SaintRoris is a temple: with its run gone from the machine the table read it by its name, as a home."""
    from tools.places.placing import density
    assert density.like("nowhere", "SaintRoris", {}, {"like": "temple"}) == "temple"
    assert density.like("nowhere", "SaintRoris", {"SaintRoris": "hall"}, {"like": "temple"}) == "hall"
    assert density.like("nowhere", "SaintRoris", {}, None) == "home"
