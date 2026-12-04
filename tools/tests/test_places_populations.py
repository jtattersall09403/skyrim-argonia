from tools.places import populations as P


def test_rule_for_kinds():
    assert P.rule_for("town", "town", "friendly").id == "town"
    assert P.rule_for("city", "small-city", "friendly").ceiling == 37
    assert P.rule_for("tribal-camp", None, "hostile").id == "hostile-camp"
    assert P.rule_for("tribal-camp", None, "wary").id == "tribal-camp"
    assert P.rule_for("estate", "outpost", "friendly").id == "farm"
    assert P.rule_for("imperial-ruin", None, "abandoned") is None


def test_record_fault_over_ceiling_only():
    r = P.RULES["village"]
    assert P.record_fault({"name": "X", "population": 10, "rule": r}) is None
    f = P.record_fault({"name": "X", "population": 12, "rule": r})
    assert "12 people" in f and "ceiling of 10" in f


def test_outdoor_share_by_day():
    row = {"routine": [{"start": 0, "hours": 8, "at": {"space": "hut"}}, {"start": 8, "hours": 6, "at": {"space": "exterior"}},
                       {"start": 14, "hours": 10, "at": {"space": "hut"}}]}
    assert P._outdoor_share(row) == 0.5
    assert P._outdoor_share({"home": "exterior"}) == 1.0


def test_place_faults():
    ok = P.Measure("a", P.RULES["outpost"], 3, 0, 0, 3.0)
    assert P.place_faults(ok) == []
    many = P.Measure("a", P.RULES["outpost"], 8, 0, 2, 6.8)
    f = P.place_faults(many)
    assert any("ceiling of 5" in x for x in f) and any("outdoors" in x for x in f)
    dense = P.Measure("a", P.RULES["town"], 15, 0, 3, 1.0)
    assert any("per interior" in x for x in P.place_faults(dense))
    camp = P.Measure("a", P.RULES["hostile-camp"], 8, 4, 2, 7.0)
    assert any("over 3" in x for x in P.place_faults(camp))
