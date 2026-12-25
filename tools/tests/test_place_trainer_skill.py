from tools.places.people import trainer_of


def test_a_trainer_give_names_its_skill_as_people_write_it():
    """Helstrom's "Journeyman One-handed" read as no skill and the deploy's plan refused the place."""
    assert trainer_of("Journeyman One-handed (the levy's leader, at the Levy's Post)") == ("Journeyman", "OneHanded")
    assert trainer_of("Expert Light Armour (a hunter)") == ("Expert", "LightArmor")
    assert trainer_of("Journeyman Archery (the fletcher)") == ("Journeyman", "Archery")
    assert trainer_of("Master Restoration") == ("Master", "Restoration")


def test_a_trainers_level_is_read_wherever_the_record_says_it():
    """Thorn's "Speech, Expert" and Tsonac's "Alteration, Expert" were built to 50, and every Adept fell to a default."""
    assert trainer_of("Speech, Expert, a Vicecanon's factor in the market") == ("Expert", "Speech")
    assert trainer_of("the captain, an Adept trainer in Heavy Armor") == ("Adept", "HeavyArmor")
    assert trainer_of("Illusion, Journeyman (to Apprentice spells) trainer") == ("Journeyman", "Illusion")
    assert trainer_of("Journeyman Marksman trainer, a watch-leader") == ("Journeyman", "Archery")
    assert trainer_of("Archery, Apprentice, taught by the headwoman") == (None, "Archery")   # no trainer of the game's stops there


def test_every_trainer_a_record_promises_has_a_skill_and_a_level_of_the_games():
    import json
    from pathlib import Path
    from tools.places.people import TRAINER_LEVEL, TRAINER_SKILL
    gives = Path(__file__).resolve().parents[2] / "newworld/story/data/db/place_give.jsonl"
    rows = [r for r in map(json.loads, gives.read_text(encoding="utf-8").splitlines()) if r["give_kind_id"] == "trainer"]
    read = {f"{r['place_id']} {r['seq']}": trainer_of(r["detail"]) for r in rows}
    assert rows and {k: v for k, v in read.items() if v[0] not in TRAINER_LEVEL or v[1] not in TRAINER_SKILL} == {}


def test_the_draft_check_names_a_trainer_the_build_cannot_read():
    from tools.places.draft.check import trainer_faults
    folk = [{"id": "a", "services": [{"seq": 1, "kind": "trainer", "detail": "Journeyman Swordplay (the levy)"}]},
            {"id": "b", "services": [{"seq": 2, "kind": "trainer", "detail": "Journeyman One-handed (the levy)"}]}]
    assert [f.split()[0] for f in trainer_faults(folk)] == ["a"]
    assert [f.split()[0] for f in trainer_faults([{"id": "c", "services": [{"seq": 3, "kind": "trainer", "detail": "Apprentice Archery"}]}])] == ["c"]
