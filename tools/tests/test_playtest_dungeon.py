"""A quest's dungeon on paper (tools/playtest/dungeon.py): the record's needs against the page's numbered places, one fault for each way that
they can disagree, and the walk: the answer hidden until the player has said what they'd try, a side branch shown only to somebody who looks, the
needs met and missed, and the four questions on leaving. The quest and the page are fixtures (tools/playtest/examples/well.yaml, well-page.js)."""
import copy
import json
import shutil
from pathlib import Path

import pytest

from tools.playtest import dungeon as D
from tools.playtest import milestone as M
from tools.playtest import record as R
from tools.playtest import runner
from tools.playtest.__main__ import main

HERE = Path(__file__).resolve().parents[2] / "tools/playtest/examples"
RECORD, PAGE, PLACE, QUEST = HERE / "well.yaml", HERE / "well-page.js", "example-well-house", "quest.example.well"
A = "answer 1. a 2. b 3. c 4. d"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node is not here")


@pytest.fixture(scope="module")
def design():
    return D.load_page(PAGE)


@pytest.fixture
def both(design):
    return R.load(RECORD), copy.deepcopy(design)


def faults(q, page):
    return D.faults(R.Record(q), {PLACE: page})


def quest(page, n):
    return page["stops"][n - 1]["quest"][QUEST]


def need(q, i):
    return next(n for n in q["dungeons"][0]["needs"] if n["id"] == i)


def to_the_side(page):
    """The words on the door are on something in the side room instead, and the door is an ordinary one."""
    g = quest(page, 4)["gives"].pop()
    quest(page, 4)["has"] = []
    del g["gate"]
    quest(page, 3)["has"].append("thing.example.tablet")
    quest(page, 3)["gives"].append({**g, "miss": "You don't look behind the roots."})


def test_the_fixture_has_no_fault(both, capsys):
    assert faults(*both) == []
    assert main(["needs", str(RECORD), "--page", str(PAGE)]) == 0
    assert "| 4, read |" in capsys.readouterr().out
    assert main(["record", str(RECORD), "--check", "--page", str(PAGE)]) == 0


def test_a_record_whose_dungeon_has_no_page_says_so(capsys):
    assert main(["record", str(RECORD), "--check"]) == 1
    assert "no page" in capsys.readouterr().out


def brk(name):
    def b(f):
        BREAKS.append(pytest.param(f, name, id=f.__name__))
        return f
    return b


BREAKS = []


@brk("no number on the page gives it")
def nothing_gives_it(q, p):
    quest(p, 4)["gives"] = []


@brk("the quest's sheet has no such need")
def a_give_of_nothing(q, p):
    quest(p, 2)["gives"][0]["need"] = "the-weather"


@brk("first met at number 5, after stage 30 has begun at number 4")
def met_too_late(q, p):
    quest(p, 4)["stage"] = 30
    quest(p, 5)["stage"] = [40, 50]
    quest(p, 5)["gives"].append(quest(p, 4)["gives"].pop())
    quest(p, 5)["has"].append("thing.example.tablet")
    quest(p, 4)["has"] = []


@brk("the quest can't go on without it, and it can be missed (number 3: You don't look behind the roots.)")
def a_must_in_a_side_room(q, p):
    to_the_side(p)


@brk("number 3 is a side branch")
def a_side_room_that_says_it_cant_be_missed(q, p):
    to_the_side(p)
    del quest(p, 3)["gives"][1]["miss"]


@brk("no stage waits for thing.example.tablet and no gate does")
def nothing_stops_them_walking_past(q, p):
    del quest(p, 4)["gives"][0]["gate"]


@brk("it's gone when Weeps-At-Wells is killed")
def only_one_mouth_says_it(q, p):
    need(q, "who-cracked-it")["must"] = True
    g = quest(p, 2)["gives"][0]
    del g["miss"]
    g["gate"] = "She holds the door shut until you've talked."
    quest(p, 5)["gives"] = []


@brk("safe doesn't say why it can't be sold, lost or destroyed")
def a_must_thing_that_can_be_sold(q, p):
    need(q, "clay")["must"] = True


@brk('tells what mustn\'t be given away yet (Who the people behind the seal were praying to.): "Sithis"')
def told_too_early_on_the_page(q, p):
    p["stops"][4]["text"] += " It has the name of Sithis on it."


@brk("thing.example.tablet tells what mustn't be given away yet")
def told_too_early_on_a_thing(q, p):
    next(r for r in q["placements"] if r["ref"] == "thing.example.tablet")["text"] += " The dark father will know us."


@brk("the page doesn't say \"A beetle did it\"")
def a_quote_that_isnt_there(q, p):
    quest(p, 5)["gives"][0]["words"] = "A beetle did it"


@brk("npc.example.weeps stands in this dungeon in the record, and no number has it")
def nobody_says_where_she_is(q, p):
    quest(p, 2)["has"] = []


@brk("stage 30 begins in this dungeon, and no number says so")
def a_stage_with_no_number(q, p):
    quest(p, 5)["stage"] = [40, 50]


@brk("has thing.example.spoon, which the record doesn't place")
def a_thing_nobody_placed(q, p):
    quest(p, 5)["has"].append("thing.example.spoon")


@pytest.mark.parametrize("change, says", BREAKS)
def test_each_disagreement_is_a_fault(both, change, says):
    q, page = both
    change(q, page)
    got = faults(q, page)
    assert any(says in f for f in got), got


def game(q, page):
    g = R.Game(q, pages={PLACE: page})
    g.begin()
    for c in (A, "talk teeka", "say 1", A):
        g.do(c)
    return g, g.do("go well house")


def test_the_answer_waits_for_what_the_player_would_try_and_they_are_always_let_through(both):
    g, out = game(*both)
    assert "[The Well House] The wet stair" in out and "try '...'" in out
    assert "Say first what you make" in g.do("on")
    assert "can't travel" in g.do("go yulca")
    g.do("try follow the water")
    g.do("on")
    g.do("try talk to her")
    out = g.do("on")
    assert "A stone door" in out and "The door listens" not in out and "mudcrabs" not in out
    out = g.do("try kick it")
    assert "The door listens" in out and "mudcrabs" in out
    assert "still shut" in g.do("on")          # nobody gets past without reading the door
    g.do("read carved door")
    assert "The seal" in g.do("on")


def test_a_side_room_is_shown_only_to_somebody_who_looks(both):
    g, _ = game(*both)
    g.do("try x")
    out = g.do("on")
    assert "footprints" not in out and "Look about first" in g.do("explore 1")
    assert "Pot of Wet Clay" not in g.do("take clay").replace("There is no", "")
    assert "footprints" in g.do("look")
    assert "Pot of Wet Clay" in g.do("explore 1")
    g.do("take clay")
    g.do("try mend it")
    assert "The listening room" in g.do("on")
    assert g.walk().s["met"]["clay"] == 3


def finish(g):
    for c in ("try x", "on", "try x", "on", "try x", "read carved door", "on", "try x", "use seal"):
        out = g.do(c)
    return out


def test_a_fact_in_a_side_room_is_missed_by_a_player_who_walks_past(both):
    q, page = both
    to_the_side(page)
    need(q, "water-maddens")["must"] = False
    assert faults(q, page) == []
    g, _ = game(q, page)
    finish(g)
    late = g.s["pending"][0]
    assert late["stage"] == 30 and late["missed"] == ["The spring behind the seal drives anybody who drinks it out of their mind."]
    assert "went on without it: The spring behind the seal" in M.markdown(QUEST, [late])
    assert "MISSED" in g.walk().report() and "(never seen: a side branch)" in g.walk().report()


def test_the_dungeons_own_questions_come_when_the_quest_ends_inside(both):
    g, _ = game(*both)
    out = finish(g)
    assert g.s["pending"][0]["missed"] == [] and "Close the crack with clay" not in out
    g.do(A)
    g.do("choose 1")
    out = g.do(A)
    assert "You leave The Well House" in out and "What happened in this place long ago?" in out
    row = g.s["pending"][0]
    assert "drove them out of their minds" in row["plan"]["ago"][0] and "Weeps-At-Wells" in row["plan"]["who"][0]
    assert any("(met at number 4)" in x for x in row["plan"]["learnt"]) and "praying to" in row["plan"]["unknown"][0]
    assert "Long ago" in M.markdown(QUEST, [{**row, "answers": ["a", "b", "c", "d"]}])
    assert M.NOTES_ASK in g.do(A)


def test_leaving_by_the_last_place_asks_once_and_coming_back_starts_at_the_door(both):
    g, _ = game(*both)
    for c in ("try x", "on", "try x", "on", "try x", "read carved door", "on", "try x"):
        g.do(c)
    assert "What happened in this place long ago?" in g.do("leave")
    g.do(A)
    assert "Outside The Well House" in g.do("look")
    assert "The wet stair" in g.do("go well house")
    g.do("on")
    g.do("leave")
    assert not g.s["pending"]


def test_a_session_keeps_the_page_and_writes_what_was_met(tmp_path):
    folder, _ = R.new(RECORD, root=tmp_path, page=PAGE)
    sess = json.loads((folder / "session.json").read_text())
    assert sess["max_commands"] == 60 + 5 * D.COMMANDS_A_PLACE and list(sess["pages"]) == [PLACE]
    for c in (A, "talk teeka", "say 1", A, "go well house"):
        assert R.do(folder, c, "why not")[0] == 0
    assert json.loads((folder / "run.json").read_text())["needs_missed"] == ["water-maddens", "who-cracked-it", "clay"]
    assert "| 1 | The wet stair |" in (folder / "dungeon.md").read_text()


def test_the_player_is_told_how_to_walk_a_dungeon_only_when_there_is_one():
    assert "'explore <n>'" in runner.brief("play", "", "record", dungeon=True)
    assert "explore" not in runner.brief("play", "", "record")
