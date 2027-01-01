"""The paper games play what a quest does with a person who moves about (docs/design/blocks.md, "Designed, not built"): a day, an
errand that ends when the player goes off, any drink at all, a move behind a fade, and an arrival that is only counted. They are
played on main quest 5, the record that asks for all of them."""
import copy
from pathlib import Path

import pytest

from tools.playtest import game as G
from tools.playtest import record as R
from tools.questform import paper

REPO = Path(__file__).resolve().parents[2]
MN05, NED = "quest.main.mn05", "npc.mn05.nedhiel"
ALE = "034C5E:Skyrim.esm"


@pytest.fixture(scope="module")
def form():
    from tools.argonia_world import db
    from tools.questform import __main__ as Q
    got, terms, lines = Q.terms_of(db.open(), MN05)
    assert paper.waits_only(terms), lines
    return paper.stand_ins(got)


def sent(form, stage=20):
    """The game with the quest at `stage`, and three drinks in hand."""
    f = copy.deepcopy(form)
    f["triggers"] = [t for t in f["triggers"] if t["kind"] != "quest_stage"]
    g = G.Game([f], {}, strict=False)
    g.begin()
    if stage:
        g._apply(MN05, [{"do": "set_stage", "stage": stage}], None)
    g.s["items"][ALE] = 3
    return g


def topics(g):
    """What can be said to Nedhiel where she is, by its topic, in the order on screen."""
    g.do(f"go #{NED}")
    g.do(f"talk #{NED}")
    return [x[2][1]["id"].split("@")[0].removeprefix("topic.mn05-") for x in g._menu(NED)]


def say(g, *said):
    for t in said:
        there = topics(g)
        assert t in there, f"{t} is not offered: {there}"
        g.do(f"say {there.index(t) + 1}")


def persuade(g):
    g.do("wait evening")
    say(g, "stories", "drink-1", "drink-2", "drink-3", "afraid")


def test_she_talks_about_the_island_only_at_her_seat_in_the_evening(form):
    g = sent(form)
    assert "ned-island" in topics(g) and "stories" not in topics(g)
    g.do("wait evening")
    assert "stories" in topics(g) and "ned-island" not in topics(g)


def test_three_drinks_and_a_hard_word_and_she_is_at_the_boat(form):
    g = sent(form)
    persuade(g)
    assert ALE not in g.s["items"] and g.stage(MN05) == 30
    assert g.beside(NED, "mark.mn05.berth")
    say(g, "ready")
    assert g.stage(MN05) == 40 and g.beside(NED, "mark.mn05.isle-nedhiel")
    assert g._on("thing.mn05.boat-isle") and not g._on("thing.mn05.boat-truowa")
    say(g, "back")
    assert g.beside(NED, "mark.mn05.nedhiel-seat") and g._on("thing.mn05.boat-truowa")       # it is still evening


def test_she_goes_home_when_the_player_goes_off_and_walks_again_unpersuaded(form):
    g = sent(form)
    persuade(g)
    g.do("go #npc.mn.nesh-deeka")
    for _ in range(3):
        g.do("wait")
    assert g.s["numbers"]["flag.mn05.walks"] == 0
    g.do("wait morning")
    assert "ned-evening" in topics(g)
    g.do("wait evening")
    say(g, "go-again")
    say(g, "ready")
    assert g.stage(MN05) == 40


def test_left_on_the_island_a_day_she_takes_the_boat_home(form):
    g = sent(form)
    persuade(g)
    say(g, "ready")
    g.do("go #npc.mn.nesh-deeka")
    g.do("wait evening")
    g.do("wait evening")
    assert g._on("thing.mn05.boat-truowa") and not g._on("thing.mn05.boat-isle")
    assert g.beside(NED, "mark.mn05.nedhiel-seat")


@pytest.mark.parametrize("when", ["stories", "ready"])
def test_when_she_is_dead_the_boat_itself_takes_them_both_ways(form, when):
    g = sent(form)
    persuade(g)
    if when == "ready":
        say(g, "ready")
    g.do(f"go #{NED}")
    g.do(f"fight #{NED} win")
    if when == "stories":
        assert g.stage(MN05) == 32
        g.do("go #thing.mn05.boat-truowa")
        g.do("use #thing.mn05.boat-truowa")
        assert g.stage(MN05) == 40
    g.do("go #thing.mn05.boat-isle")
    g.do("use #thing.mn05.boat-isle")
    assert g._on("thing.mn05.boat-truowa") and not g._on("thing.mn05.boat-isle")


def test_somebody_who_meets_her_before_the_errand_is_taken_over(form):
    g = sent(form, stage=None)
    persuade(g)
    say(g, "ready")
    assert g.stage(MN05) == 0 and g.beside(NED, "mark.mn05.isle-nedhiel")
    g.do("go #thing.mn05.carving-warriors")
    for _ in range(2):
        g.do("use #thing.mn05.carving-warriors")
    assert g.s["numbers"]["counter.mn05.tablets"] == 1 and g.stage(MN05) == 0       # read twice, counted once


def test_the_record_plays_the_same_evening():
    g = R.Game(R.load(REPO / "newworld/story/quests/main/mn05.yaml"))
    g.s["stage"] = 25
    g.s["done"] = [0, 10, 20, 25]
    g.s["at"] = "The Half-Stair"
    assert NED not in g.visible()
    g.do("wait evening")
    assert NED in g.visible()
    for _ in range(3):
        g.do("buy ale")
    for words in ("stories", "here's a drink", "have another", "one more", "you're afraid"):
        g.do("talk Nedhiel")
        out = g.do(f"say {words}")
        assert "not a topic" not in out, (words, out)
    assert g.s["stage"] == 30 and g.where(NED) == "The Front Landing of Truowa"
    g.s["pending"] = []
    g.s["want_notes"] = False
    g.do("go Front Landing")
    g.do("talk Nedhiel")
    out = g.do("say I'm ready")
    assert "The screen goes black." in out and g.s["at"] == "The Shore of Xal-Bok" and g.s["stage"] == 40


def test_she_is_thirsty_again_until_the_third_drink(form):
    g = sent(form)
    g.s["items"][ALE] = 1
    g.do("wait evening")
    say(g, "stories", "drink-1")
    assert ALE not in g.s["items"] and "stories-more" in topics(g) and "drink-2" not in topics(g)
    say(g, "stories-more")


def test_on_her_way_down_she_says_at_the_boat(form):
    g = sent(form)
    persuade(g)
    assert "walking" not in topics(g)       # she's there already
    g.ents[NED]["errands"] = []             # and here she hasn't got there yet
    assert "walking" in topics(g) and "ready" not in topics(g)


def test_a_boat_rowed_over_when_she_is_dead_comes_home_by_itself(form):
    g = sent(form)
    g.do(f"go #{NED}")
    g.do(f"fight #{NED} win")
    g.do("go #thing.mn05.boat-truowa")
    g.do("use #thing.mn05.boat-truowa")
    assert g._on("thing.mn05.boat-isle")
    lies = g._pos(NED)
    g.do("go #npc.mn.nesh-deeka")
    g.do("wait evening")
    g.do("wait evening")
    assert g._on("thing.mn05.boat-truowa") and not g._on("thing.mn05.boat-isle") and g._pos(NED) == lies


def test_the_island_is_asked_about_before_anybody_has_sent_the_player(form):
    g = sent(form, stage=None)
    g.do("go #npc.mn05.livia-carro")
    g.do("talk #npc.mn05.livia-carro")
    there = [x[2][1]["id"] for x in g._menu("npc.mn05.livia-carro")]
    assert any("mn05-that-island" in t for t in there) and not any("where-nedhiel" in t for t in there), there


def read(g, *tablets):
    for t in tablets:
        g.do(f"go #thing.mn05.{t}")
        g.do(f"use #thing.mn05.{t}")


def test_each_tablet_read_moves_the_quest_and_one_read_early_counts_when_its_turn_comes(form):
    g = sent(form)
    g._apply(MN05, [{"do": "set_stage", "stage": 40}], None)
    read(g, "carving-eye", "carving-root")
    assert g.stage(MN05) == 50                  # the second is still unread, and the journal still asks for it
    read(g, "carving-power")
    assert g.stage(MN05) == 60
    read(g, "carving-warriors", "carving-guardian")
    assert g.stage(MN05) == 65                  # somebody who reads it and turns away hasn't met what's in the hall
    g.do("go #mark.mn05.hall")
    assert g.stage(MN05) == 70
    for small in ("thing.mn05.carvers-table", "item.mn05.letter-old-knot"):        # optional: no stage moves
        g.do(f"go #{small}")
        g.do(f"use #{small}")
    assert g.stage(MN05) == 70


def test_a_grey_tablet_has_no_words_and_one_in_colour_moves_the_quest_when_it_is_read():
    from tools.playtest import dungeon as D
    rec = R.load(REPO / "newworld/story/quests/main/mn05.yaml")
    g = R.Game(rec, pages=D.pages_for(rec))
    g.s["stage"], g.s["done"], g.s["at"] = 40, [0, 10, 20, 25, 30, 40], "outpost-9-m85"
    w = g.walk()
    w.enter()
    w.s["at"] = next(i for i, s in enumerate(w.stops, 1) if "thing.mn05.carving-eye" in (D.part(s, MN05).get("has") or []))
    assert "can't make out any words" in g.do("read tablet of the jewel") and g.s["stage"] == 40
    assert "Leave your sandals" in g.do("read keepers' slab")        # the page's own, and no stage waits on it
    g.do("try 'wet the wall'")
    assert g.s["stage"] == 40
    g.do("read tablet of the jewel")
    assert g.s["stage"] == 50 and g.s["counters"]["counter.mn05.tablets"] == 1


@pytest.mark.parametrize("stage", [70, 72, 75])
@pytest.mark.parametrize("extra", [(), ("read-table",), ("read-letter",), ("read-table", "read-letter")])
def test_the_report_can_be_opened_and_finished_at_every_stage_it_waits_at(form, stage, extra):
    """Whatever else was read, and after a talk that was broken off: nothing but the five tablets is asked for."""
    g = sent(form)
    for n in extra:
        g._apply(MN05, [{"do": "set_number", "number": f"flag.mn05.{n}", "value": 1}], None)
    g._apply(MN05, [{"do": "set_stage", "stage": stage}], None)
    g.do("go #npc.mn.nesh-deeka")
    g.do("talk #npc.mn.nesh-deeka")
    said = 0
    while g.stage(MN05) != 90 and said < 12:
        shown = g._answers() if g.s["question"] else g._menu(g.s["talking"])
        mine = [i for i, m in enumerate(shown, 1) if m[1] == "line" and m[2][0] == MN05 and "nesh-who" not in m[2][1]["id"]]
        g.do(f"say {mine[0]}")
        said += 1
    assert g.stage(MN05) == 90


def test_nobody_goes_on_from_the_fifth_tablet_without_its_words_or_gets_out_again_the_way_they_came():
    from tools.playtest import dungeon as D
    rec = R.load(REPO / "newworld/story/quests/main/mn05.yaml")
    g = R.Game(rec, pages=D.pages_for(rec))
    g.s["stage"], g.s["done"], g.s["at"] = 65, [0, 10, 20, 25, 30, 40, 50, 55, 60, 65], "outpost-9-m85"
    w = g.walk()
    w.enter()
    hall = next(i for i, s in enumerate(w.stops, 1) if D.part(s, MN05).get("enters") == "mark.mn05.hall")
    w.s["at"] = hall
    g.do("look")
    assert g.s["stage"] == 65 and not g.walk().shut()
    g.do("try 'the two who stand'")
    g.do("read tablet of the warriors")
    assert g.s["stage"] == 70
    g.s["pending"] = []
    assert "shut behind you" in g.do("leave") and g.walk().s["in"]
    w.s["at"] = hall - 1                        # and somebody who never went in can walk out
    assert "shut behind you" not in g.do("leave")


def test_what_the_page_alone_shows_can_be_looked_at_and_what_the_record_places_can_be_read_and_stolen():
    from tools.playtest import dungeon as D
    q = R.load(REPO / "newworld/story/quests/main/mn05.yaml")
    g = R.Game(q, pages=D.pages_for(q))
    g.begin()
    g.s.update(stage=25, pending=None, questions=None)
    shelf = [f"thing.mn05.shelf-drink-{n}" for n in (1, 2, 3)]
    g.s["at"] = g.where(shelf[0])
    for _ in shelf:
        assert "Added: Ale" in g.c_take("Ale unseen")
    assert g.holds({"hasKind": ["alcohol", 3]})                         # nobody without gold is stuck
    assert "sells:" in g.c_talk("Hums-at-Dusk")
    g.s["at"] = "outpost-9-m85"
    w = g.walk()
    w.s["in"] = True
    w.s["at"] = 1
    assert g._came("mark.mn05.front")
    for n, thing, words in ((2, "keepers' slab", "Leave your sandals"), (6, "notebook", "make my drawing of the pool"), (14, "scroll", "No more pupils come")):
        w.s["at"] = n
        assert words in g.c_read(thing)
    assert "nothing" in g.c_use("chest").lower() and "There is no" in g.c_use("piano")
    assert g.apply([{"setFactionRank": ["faction.toh-reel-ka-contact", 0]}]) == []
    g.s["stage"] = 10                                                   # nobody is offered an answer before its question
    nesh = "npc.mn.nesh-deeka"
    assert "topic.mn05-errand" not in {t["id"] for t in g._open_topics(nesh)}
    g.s["heard"].append(["topic.mn05-report", nesh])
    assert {t["id"] for t in g._open_topics(nesh)} == {"topic.mn05-report", "topic.mn05-errand"}
    assert g.R.must_name("helstrom:keym:door:HelstromXanmeer:King of the Murkmire.esp:84072C") == "Runners' Room Key"
