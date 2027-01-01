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
    assert g.s["numbers"]["flag.mn05.saw-warriors"] == 1 and g.stage(MN05) == 0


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
