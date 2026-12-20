from tools.places import study

PLAN = "# A room\n## Who lives here\nA poor baker.\n"
HELD = ("## Large\n- CommonTable01 024CB9: work table, 213x103x63\n- BasicWoodenPlate01 031941, BasicTankard01\n"
        "## Wall\n- HangingGarlicBraid 034D30\n## Lacks\n- baker's peel\n")


def test_prompt_in_plain_words_without_lacks_or_repeats():
    p = study.prompts(PLAN, HELD, "a poor baker's house")
    full = p["full"]
    assert "- work table" in full and "basic wooden plate, basic tankard" in full
    assert "024CB9" not in full and "213x103" not in full and "CommonTable01" not in full
    assert "peel" not in full
    assert "What happens here" not in full
    assert "hanging garlic braid" in p["walls"]
