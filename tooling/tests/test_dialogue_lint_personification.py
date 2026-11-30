"""B01 personification in the dialogue linter: an inanimate subject doing a person's act is flagged, plain facts are not."""
import importlib.util
import pathlib
import re

import yaml

SKILL = pathlib.Path(__file__).resolve().parents[2] / ".claude" / "skills" / "dialogue-write"
spec = importlib.util.spec_from_file_location("dialogue_lint", SKILL / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
B01 = next(b for b in yaml.safe_load((SKILL / "bans.yaml").read_text()) if b["id"] == "B01-personification")
RX = re.compile(lint.pattern(B01))

FLAGGED = [
    "The roll adds more months for food.",
    "The hold heard you.",
    "Whoever is left inside, the fire takes.",
    "The village would say otherwise.",
    "The tally book keeps every name.",
    "The town has not trusted us since.",
    "The marsh is watching you.",
    "Hereguard's ledger says you owe ten months.",
    "The lodge talks of salt.",
]
CLEAN = [
    "The overseer adds months for food on the roll.",
    "They heard you in the hold.",
    "The ledger is kept in the chest.",
    "The roll burned in the fire.",
    "Ussa-Rekh keeps our carved tokens in the chest.",
    "The roll is called at dawn.",
]


def test_flags_inanimate_subject_doing_a_persons_act():
    missed = [s for s in FLAGGED if not RX.search(s)]
    assert not missed, missed


def test_leaves_people_passives_and_plain_facts():
    noisy = [s for s in CLEAN if RX.search(s)]
    assert not noisy, noisy


B24 = next(b for b in yaml.safe_load((SKILL / "bans.yaml").read_text()) if b["id"] == "B24-thing-means")
RX24 = re.compile(lint.pattern(B24))


def test_flags_a_thing_that_means_shows_or_says():
    flagged = [
        "Jars by a hide mean someone is keeping sap",
        "Fresh tracks at the ford show that the patrol has passed.",
        "A cold hearth says the camp was left in a hurry.",
        "The empty barrels suggest the smugglers have gone.",
        "The letter proves he lied.",
    ]
    missed = [s for s in flagged if not RX24.search(s)]
    assert not missed, missed


def test_b24_leaves_a_person_who_saw_and_judged():
    clean = [
        "In the vision, I saw a stack of jars at the entrance of a concealed hide.",
        "It looked like someone might be keeping stolen sap in them.",
        "Ussa-Rekh showed me the jars and told me where the hide was.",
        "The hearth was cold, so I thought the people there had left in a hurry.",
    ]
    noisy = [s for s in clean if RX24.search(s)]
    assert not noisy, noisy


B25 = next(b for b in yaml.safe_load((SKILL / "bans.yaml").read_text()) if b["id"] == "B25-squeezed-who-says")
RX25 = re.compile(lint.pattern(B25))


def test_flags_a_who_says_clause_squeezed_into_a_noun_phrase():
    flagged = [
        "a town built around a Hist its people say is asleep",
        "Tsonac is a terraced city built around a Hist its people say is asleep.",
        "A wreck the fishers call cursed lies off the point.",
        "They found a ruin no one remembers building.",
        "He was the man the camp says drowned.",
        "a figurehead its crew swears by",
        "around a Hist they say is asleep",
        "A wreck the Brethren call cursed lies off the point.",
        "They avoid the ford the weir-keepers say floods.",
        "She saw the tree Heem-Jasa believes is dying.",
        "It keeps a name the Dunmer gave it.",
    ]
    missed = [s for s in flagged if not RX25.search(s)]
    assert not missed, missed


def test_leaves_plain_relatives_and_ordinary_reported_speech():
    clean = [
        "Its people say the Hist is asleep.",
        "The town is built around a sleeping Hist.",
        "According to the people who live there, the Hist around which the town is built has been asleep for forty years.",
        "The Hist that its people say is asleep lies under the square.",
        "A man who the camp says drowned came back.",
        "The fishers call the wreck cursed.",
        "Nobody remembers who built the ruin.",
        "Tell the elder the guards say it is cursed.",
        "The way the guards say it makes me wary.",
        "the answer the player would say",
        "I know that they say it is cursed.",
        "On this dock they call me the Broker.",
        "A warden heard the strangers called the Unbound.",
        "The word for the tribes they claimed.",
        "The Argonian Account says the forest is old.",
        "The merchant Teegya said Mud Tree was a fort.",
        "the moorings the boats call at",
        "The Marque Landing captain says his privateers sank her.",
        "The Hist, they say, is asleep.",
    ]
    noisy = [s for s in clean if RX25.search(s)]
    assert not noisy, noisy


def test_ban_examples_agree_with_the_pattern():
    assert all(RX25.search(s) for s in B25["bad"]) and not any(RX25.search(s) for s in B25["good"])
