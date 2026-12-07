"""tools/questform/startstate.py: the console lines a quest is walked from, alone."""
from tools.questform import startstate as S


def _q(i, start, triggers=(), refs=(), lines=(), give=()):
    return {"quest": {"id": i, "editor_id": "ARG_" + i.upper(), "start": start},
            "stages": [{"number": 10, "shown": True, "results": [{"do": "give_item", "item": g} for g in give]},
                       {"number": 90, "shown": True, "results": []}],
            "triggers": list(triggers), "refs": list(refs), "lines": list(lines)}


BY = {
    "a": _q("a", {"by": "game", "stage": 10}, give=["coin"]),
    "b": _q("b", {"by": "quest_stage", "quest": "a", "quest_stage": 90, "stage": 10}),
    "c": _q("c", {"by": "game", "stage": 0},
            triggers=[{"kind": "quest_stage", "quest": "b", "quest_stage": 90, "prerequisite": 0, "sets": 10}],
            lines=[{"first_stage": 10, "conditions": [{"is": "item_count_at_least", "item": "coin", "count": 1}]}]),
}


def test_the_chain_is_set_in_order_and_items_given():
    assert S.lines("c", BY) == ["setstage ARG_A 90", "setstage ARG_B 90", "player.additem coin 1"]
    assert S.lines("a", BY) == []
    assert S.next_quests("b", BY) == ["c"]
