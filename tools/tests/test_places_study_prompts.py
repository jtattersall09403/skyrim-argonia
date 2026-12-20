from tools.places import study

PLAN = ("# A room\n## In plain words\nA poor baker's house and bakery; he bakes at dawn. Rule: culture first "
        "(people.md row 28).\n## Who lives here\nNotes that never reach the generator.\n")
HELD = ("## Large\n- CommonTable01 024CB9: work table, 213x103x63\n- BasicWoodenPlate01 031941, BasicTankard01\n"
        "- CookingSpitSm01, FirewoodPileSmall01\n## Wall\n- HangingGarlicBraid 034D30, ImpWallSconce\n"
        "## Lacks\n- baker's peel\n")


def test_prompt_in_plain_words_without_notes_or_lacks():
    p = study.prompts(PLAN, HELD, "a poor baker's house")
    full = p["full"]
    assert "- work table" in full and "basic wooden plate, basic tankard" in full
    for gone in ("024CB9", "213x103", "CommonTable01", "peel", "Rule", "people.md", "never reach"):
        assert gone not in full
    assert "he bakes at dawn" in full
    assert "hanging garlic braid" in p["walls"]


def test_fires_and_lamps_said_lit_and_exempt():
    full = study.prompts(PLAN + "## Parts\nThe hearth.\n", HELD, "a house")["full"]
    assert "a fire burning in the hearth" in full and "every sconce lit" in full
    assert "always allowed" in full and "never in its mouth" in full
    assert "Same game-render look and light as the image" not in full


def test_a_dark_place_says_dark():
    plan = "# Hold\n## In plain words\nA wreck's hold.\n## Light\nDark: nobody tends a flame here.\n"
    assert "Light: dark" in study.prompts(plan, HELD, "a hold")["full"]


def test_a_lit_space_with_a_dark_part_is_lit_by_its_own_words():
    """2026-12-20: a cellar whose braziers burn and whose bypass is dark was studied as dark."""
    plan = ("# Cellar\n## In plain words\nA store.\n## Light\nBoth iron fire baskets burn, the brazier burns. The bypass "
            "is dark: nobody goes there. The old candle is out.\n")
    full = study.prompts(plan, HELD, "a cellar")["full"]
    assert "Light: dark" not in full and "the brazier burns" in full and "flame showing" in full


def test_every_prompt_carries_the_place_its_users_and_mood():
    plan = ("# Gate\n## In plain words\nThe grand stair up to the ducal gate.\n"
            "## The whole place\nA ruined Imperial castle, haunted; its ward belongs to the dead.\n"
            "## Who comes\nA ghost-hunter by day; nobody after dark.\n"
            "## Since its makers\nAbandoned a century; walls broken, ivy in every joint.\n"
            "## Mood\nForsaken, watchful.\n")
    full = study.prompts(plan, HELD, "a stair")["full"]
    for said in ("haunted", "nobody after dark", "ivy in every joint", "Forsaken, watchful", "grand stair"):
        assert said in full
    assert "Every thing shows the life of the people named above" in full


def test_piece_names_read_as_words():
    for line, said in [("- CookingSpitSm01, CraftingCookingPotSmNoHandle", "cooking spit small, cooking pot small no handle"),
                       ("- CandleLanternwithCandle01", "candle lantern with candle"),
                       ("- flour sack (Skyrim.esm food)", "flour sack")]:
        assert study.plain(line) == "- " + said


def test_plan_prose_kept_whole_and_the_spaces_own_sections_first():
    space = ("# Market\n## In plain words\nA paved court. Two traders keep stalls here by day: Oleen-Ta sells herbs; "
             "Ri'shana sells pots.\n## The mood a player should feel\nBusy and fragrant.\n")
    whole = ("# Town\n## In plain words\nA walled harbour town.\n## The mood a player should feel\nCivil and warm.\n"
             "## Who comes here today, and who never would\nTownsfolk; no squatters: the watch keeps the streets.\n")
    full = study.prompts(space + "\n" + whole, HELD, "a market court")["full"]
    for said in ("A paved court.", "Two traders keep stalls here by day: Oleen-Ta sells herbs; Ri'shana sells pots.",
                 "Busy and fragrant.", "Townsfolk; no squatters: the watch keeps the streets."):
        assert said in full
    assert "A walled harbour town" not in full and "Civil and warm" not in full


def test_an_outdoor_space_is_dressed_from_the_ground_with_no_walls_study():
    pr = study.prompts("# Court\n## In plain words\nA fish market court.\n", HELD, "a market court", outdoor=True)
    assert set(pr) == {"full"}
    assert "Dress the ground first" in pr["full"] and "The walls matter most" not in pr["full"]
    assert "paving" in pr["full"] and "ceiling" not in pr["full"]
    assert "The walls matter most" in study.prompts(PLAN, HELD, "a room")["full"]


def test_light_is_the_spaces_own_whole_words():
    held = "## Goods\n- Woven baskets of live eels\n"
    whole = "# Town\n## The mood a player should feel\nWarm.\n## Notes\nThe temple burns candles and lamps.\n"
    full = study.prompts("# Court\n## In plain words\nA gate court.\n", held, "a court", outdoor=True, whole=whole)["full"]
    assert "oven" not in full.split("Light:")[1] and "candle" not in full.split("Light:")[1]
    assert "Warm." in full


def test_a_fire_named_only_among_the_lacks_is_not_said_lit():
    """Giovesse's Gaol: 'a dead brazier' listed as a lack made the prompt say 'a fire burning in the brazier'."""
    plan = "# Gaol\n\n## Parts\nA desk and a bench.\n\n## Lacks (held nowhere)\nShackles and a dead brazier.\n"
    assert "brazier" not in study.light_of(plan, [])
