from tools.places.people import trainer_of


def test_a_trainer_give_names_its_skill_as_people_write_it():
    """Helstrom's "Journeyman One-handed" read as no skill and the deploy's plan refused the place."""
    assert trainer_of("Journeyman One-handed (the levy's leader, at the Levy's Post)") == ("Journeyman", "OneHanded")
    assert trainer_of("Expert Light Armour (a hunter)") == ("Expert", "LightArmor")
    assert trainer_of("Journeyman Archery (the fletcher)") == ("Journeyman", "Archery")
    assert trainer_of("Master Restoration") == ("Master", "Restoration")


def test_the_draft_check_names_a_trainer_the_build_cannot_read():
    from tools.places.draft.check import trainer_faults
    folk = [{"id": "a", "services": [{"seq": 1, "kind": "trainer", "detail": "Journeyman Swordplay (the levy)"}]},
            {"id": "b", "services": [{"seq": 2, "kind": "trainer", "detail": "Journeyman One-handed (the levy)"}]}]
    assert [f.split()[0] for f in trainer_faults(folk)] == ["a"]
