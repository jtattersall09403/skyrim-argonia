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


def _stage(n, *results, ending="none"):
    return {"number": n, "shown": True, "ending": ending, "results": list(results)}


def _line(lid, speaker, at, sets=None, gold=None, answers=()):
    return {"id": lid, "speaker": speaker, "first_stage": at, "answers": list(answers),
            "conditions": [{"is": "gold_at_least", "gold": gold}] if gold else [],
            "results": [{"do": "set_stage", "stage": sets}] if sets else []}


# the earlier quest pays at a stage the start state jumps past (setstage runs only the stage it sets); of a choice of
# two kits only the first is carried; a cup given and taken back on the way is not carried; a failed ending is not
EARN = {"quest": {"id": "earn", "editor_id": "ARG_EARN", "start": {"by": "game", "stage": 10}}, "triggers": [], "refs": [],
        "stages": [_stage(10), _stage(20, {"do": "give_item", "item": "cup", "count": 1}),
                   _stage(30, {"do": "take_item", "item": "cup", "count": 1}),
                   _stage(40, {"do": "give_gold", "amount": 100}, {"do": "give_gold", "amount": 25}),
                   _stage(51, {"do": "give_item", "item": "sword", "count": 1}),
                   _stage(52, {"do": "give_item", "item": "bow", "count": 1}),
                   _stage(90, {"do": "give_gold", "amount": 50}, ending="completed"),
                   _stage(95, {"do": "give_gold", "amount": 999}, ending="failed")],
        "lines": [_line("pick", "smith", 40, answers=["pick.sword", "pick.bow"]),
                  _line("pick.sword", "smith", 40, sets=51), _line("pick.bow", "smith", 40, sets=52)]}
SPEND = {"quest": {"id": "spend", "editor_id": "ARG_SPEND",
                   "start": {"by": "quest_stage", "quest": "earn", "quest_stage": 90, "stage": 10}},
         "triggers": [], "refs": [], "stages": [_stage(10), _stage(90, ending="completed")],
         "lines": [_line("buy", "seller", 10, sets=90, gold=150)]}


def test_a_start_state_carries_what_the_passed_stages_gave():
    by = {"earn": EARN, "spend": SPEND}
    assert S.lines("spend", by) == ["setstage ARG_EARN 90", "player.additem sword 1", "player.additem f 125"]
    assert S.held_gold("spend", by) == 175


def test_a_price_out_of_reach_of_what_the_quests_give_is_a_fault():
    assert S.check({"earn": EARN, "spend": SPEND}) == []
    dear = {**SPEND, "lines": [_line("buy", "seller", 10, sets=90, gold=200)]}
    assert S.check({"earn": EARN, "spend": dear}) == ["spend: buy asks 200 gold; the quests up to it give 175"]


ORDER = {"skyrim.esm": [0, False], "argonianewworld.esm": [10, False], "ccbgssse001-fish.esm": [1, True]}


def test_every_form_key_is_typed_as_its_load_order_form_id():
    """Walk 2026-12-09, F064: MN05's start state typed `player.additem 020200:ArgoniaNewWorld.esm 1`, which the console
    refuses ("Item not found"); it takes the form id the running game gives the record."""
    out = S.console(["player.additem 020200:ArgoniaNewWorld.esm 1", "player.addspell Skyrim.esm:012FCD",
                     "player.additem 000801:ccBGSSSE001-Fish.esm 2", "setstage ARG_MN04 90", "player.additem f 175"], ORDER)
    assert out == ["player.additem 0A020200 1", "player.addspell 00012FCD", "player.additem FE001801 2",
                   "setstage ARG_MN04 90", "player.additem f 175"]
    assert S.syntax_faults(out) == []


def test_a_line_the_console_refuses_is_named():
    bad = S.syntax_faults(["player.additem 020200:ArgoniaNewWorld.esm 1", "player.additem 020200ArgoniaNewWorld.esm 1",
                           "givegold 5"])
    assert len(bad) == 3
