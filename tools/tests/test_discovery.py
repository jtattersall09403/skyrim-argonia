"""A minor place that repeats another is caught; one that is a find of its own passes (tools/newworld/discovery.py)."""
import copy

from tools.newworld import discovery as D

PLACE = {i: {"id": i, "name": n, "place_kind_id": "outpost", "map_label": "", "world_x": x * 70.0, "world_y": 0.0}
         for i, n, x in (("a", "The Bent Oar", 0), ("b", "Honeytree", 100), ("c", "The Coil", 900))}


def rec(name, what, summary, kind="unique-item", detail="a silver ring from the drowned chapel"):
    return {"name": name, "summary": summary, "gives": [{"kind": kind, "detail": detail, "sharp": True}], "discovery": {"what": what, "only": f"A thing to be seen at {name} and nowhere else."}}


GOOD = {
    "a": rec("The Bent Oar", "boat hung in a tree", "Children climb to the boat with a stone from their own village. The oldest stones have writing on them."),
    "b": rec("Honeytree", "house with bees in its crown", "A family smokes out the wasps each morning and sells the wax.", "trainer", "Journeyman Sneak, the mother"),
    "c": rec("The Coil", "camp inside a snake's skeleton", "Hunters sleep between the ribs. The skull is boarded up.", "trainer", "Novice Archery, the scout"),
}
NAMES = [p["name"] for p in PLACE.values()]


def faults(change=None, **edit):
    recs = copy.deepcopy(GOOD)
    if change:
        recs[change].update(edit)
    return D.faults(recs, PLACE, NAMES, {change} if change else None)


def test_three_places_of_their_own_pass():
    assert faults() == []


def test_a_summary_told_again_with_the_name_swapped_is_caught():
    assert any("summary is" in f for f in faults("b", summary="Children climb to Honeytree with a stone from their own village. The oldest stones have writing."))


def test_the_formula_opening_is_caught():
    assert any("formula" in f for f in faults("b", summary="Honeytree is a small farm where wax gets sold."))


def test_a_bare_chest_scenery_and_no_marked_give_are_caught():
    assert any("does not say what is got" in f for f in faults("a", gives=[{"kind": "boss-chest", "detail": "boss chest", "sharp": True}]))
    assert any("scenery" in f for f in faults("a", gives=[{"kind": "treasure", "detail": "a view over the lake", "sharp": True}]))
    assert any("no give is marked" in f for f in faults("a", gives=[{"kind": "treasure", "detail": "coins"}]))


def test_the_same_trainer_next_door_is_caught_and_another_skill_is_not():
    assert any("same as" in f for f in faults("c", gives=[{"kind": "trainer", "detail": "Apprentice Sneak trainer", "sharp": True}]))
    assert not any("same as" in f for f in faults("c"))


def test_a_type_said_twice_is_caught():
    assert any("also said of" in f for f in faults("c", discovery={"what": "House with bees in its crown"}))


def test_a_type_word_shared_by_too_many_is_caught_and_a_name_on_the_map_is_not():
    recs, place = {}, {}
    for n in range(D.SAME_TYPE + 1):
        i = f"p{n}"
        recs[i] = rec(f"Reed{n} Post", f"type {n}", f"word{n}a word{n}b", "unique-item", f"thing{n}")
        place[i] = {"id": i, "name": recs[i]["name"], "place_kind_id": "outpost", "map_label": "", "world_x": 0.0, "world_y": float(n)}
    assert sum("are named 'Post'" in f for f in D.faults(recs, place, [])) == D.SAME_TYPE + 1
    place["p0"]["map_label"] = "Reed0 Post"
    assert not any("are named 'Post'" in f for f in D.faults(recs, place, []))


def test_the_role_follows_the_danger_and_the_distance():
    where, names = {"gideon": (0.0, 0.0), "near": (70.0 * 300, 0.0), "far": (70.0 * 3000, 0.0)}, {"gideon": "Gideon"}
    assert D.role("near", "D1", where, names)[0] == "early help"
    assert D.role("far", "D2", where, names)[0] == "waypost"
    assert D.role("near", "D4", where, names)[0] == "early warning"
    assert D.role("far", "D5", where, names)[0] == "later goal"


def test_a_follower_is_refused():
    assert any("no companions" in f for f in faults("a", gives=[{"kind": "follower", "detail": "the elder's grandson", "sharp": True}]))


def test_a_riddle_for_what_is_only_there_is_caught():
    for said in ("The sky, twice.", "The only fort with curtains in the whole of the marsh.", ""):
        assert any("odd thing" in f or "landmark" in f for f in faults("a", discovery={"what": "boat hung in a tree", "only": said}))


def whole(name, **edit):
    d = {k: f"{name}{k} {name}{k}x" for k in D.SAID} | {"what": f"{name} heap of {name}x", "landmark": f"The {name}one {name}two {name}three {name}four {name}five.", "under": {"scale": "none", "text": "Solid clay."},
         "trick": {k: f"{name}{k} {name}{k}x" for k in ("mass", "odd", "under", "does", "takes")}} | edit
    return {"what": d["what"], "only": d["landmark"], "design": d}


def test_a_place_authored_whole_passes_and_its_faults_are_caught():
    def got(**edit):
        recs = copy.deepcopy(GOOD)
        for i in recs:
            recs[i]["discovery"] = whole({"a": "amber", "b": "basalt", "c": "coral"}[i], **(edit if i == "a" else {}))
        return D.faults(recs, PLACE, NAMES, {"a"})
    assert got() == []
    assert any("office work" in f for f in got(custom="Carters pay a toll at the gate."))
    assert any("moves" in f for f in got(now="The village drifts with the tide."))
    assert any("trick" in f for f in got(trick={"mass": "basaltmass basaltmassx", "odd": "x", "under": "y", "does": "z", "takes": "w"}))
