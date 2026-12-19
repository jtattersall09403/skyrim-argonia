"""The journal records every way a person tells (tools/questform/journal_ways.py)."""
from pathlib import Path

from tools.questform import directions as D
from tools.questform import journal_ways as J

TOLD = ("Leave the square by the banner and follow the Hist Road to the South Gate. A street climbs on your right "
        "past the board. Climb it to the Xanmeer's great stone door.")


def q(journal, monkeypatch, told=False):
    monkeypatch.setattr(D, "line_text", lambda ref, code: TOLD)
    if told:
        return {"id": "q", "code": "T", "stages": [
            {"id": 10, "successors": [{"to": 12, "when": {"topicHeardFrom": ["topic.x", "npc.p"]}}]},
            {"id": 12, "told": 10, "journalText": journal}]}
    return {"id": "q", "code": "T", "stages": [{"id": 10, "sends": {"from": "a", "to": "b", "lines": ["topic.x"]},
                                                "journalText": journal}]}


def test_a_journal_without_the_route_fails(monkeypatch):
    assert J.faults(q("He said to ask there. I should go.", monkeypatch))


def test_a_journal_with_the_route_passes(monkeypatch):
    j = "I follow the Hist Road past the banner, then climb the street to the Xanmeer's stone door."
    assert J.faults(q(j, monkeypatch)) == []


def test_a_told_stage_is_judged_on_the_topic_that_moves_to_it(monkeypatch):
    assert J.faults(q("He pointed the way.", monkeypatch, told=True))
    assert J.faults(q("Follow the Hist Road past the banner and climb the street.", monkeypatch, told=True)) == []


def test_the_built_main_quests_pass():
    paths = [str(p) for p in sorted(Path("newworld/story/quests/main").glob("mn0[1-5].yaml"))]
    assert J.run(paths) == 0
