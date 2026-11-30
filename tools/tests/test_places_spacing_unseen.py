"""Who sees what (place-story): the distance holds for every hostile and hidden thing; sight is tested only for a thing
that must be unseen: by default a hidden thing and a hostile person, never a creature; the plan's hostiles row
overrides either way; an accepted sight finding the rule no longer makes is said to be stale."""
from tools.places import spacing as S

STOP = [{"name": "Hulzeeth", "pos": [0.0, 0.0], "what": "work spot"}]


class Flat:
    def height(self, x, y):
        return 0.0


def crab(m, **kw):
    return {"id": "q/crab", "name": "Mudcrab", "what": "hostile", "pos": [m * S.M, 0.0, 0.0], "creature": True} | kw


def hide(m):
    return {"id": "q/hide", "name": "the smugglers' hide", "what": "hidden", "pos": [m * S.M, 0.0, 0.0]}


def failing(got):
    return [f for f in got if f["check"] == "hostile"]


def test_a_mudcrab_in_plain_sight_needs_only_the_distance():
    assert not failing(S.hostile_findings([crab(61)], STOP, "outpost", S.Sight(Flat(), [])))
    got = failing(S.hostile_findings([crab(59)], STOP, "outpost", S.Sight(Flat(), [])))
    assert len(got) == 1 and not got[0].get("sight") and "1 m short" in got[0]["say"]


def test_a_hide_in_sight_at_200_m_fails():
    got = failing(S.hostile_findings([hide(200)], STOP, "outpost", S.Sight(Flat(), [])))
    assert len(got) == 1 and got[0].get("sight")


def test_the_plan_row_overrides_the_default_and_the_rule_is_printed():
    rows = [{"id": "q/crab", "unseen": True, "reasoning": "the crab guards the note the elder must not see"}]
    rules = []
    got = S.hostile_findings([crab(90)], STOP, "outpost", S.Sight(Flat(), []), rows, rules)
    assert failing(got) and failing(got)[0].get("sight")
    rule = rules[0]
    assert "sight tested" in rule["say"] and "plan's hostiles row" in rule["say"]
    off = S.hostile_findings([hide(90)], STOP, "outpost", S.Sight(Flat(), []), [{"id": "q/hide", "unseen": False, "reasoning": "x"}])
    assert not failing(off)


def test_an_accepted_creature_sight_finding_is_said_to_be_stale():
    rules = []
    found = S.hostile_findings([crab(90)], STOP, "outpost", S.Sight(Flat(), []), None, rules)
    got = S.stale_accepts({"q/crab"}, found + rules)
    assert len(got) == 1 and "sight is not tested now" in got[0]["say"] and "drop it" in got[0]["say"]
