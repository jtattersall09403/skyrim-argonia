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


B25 = next(b for b in yaml.safe_load((SKILL / "bans.yaml").read_text()) if b["id"] == "B25-butting-nouns")


def hits25(sentence):
    return lint.matches(B25, sentence)


def test_flags_a_second_noun_butting_against_the_first():
    flagged = [
        "a town built around a Hist its people say is asleep",
        "Tsonac is a terraced city built around a Hist its people say is asleep.",
        "A wreck the fishers call cursed lies off the point.",
        "They found a ruin no one remembers building.",
        "He was the man the camp says drowned.",
        "a figurehead its crew swears by",
        "built around a Hist they say is asleep",
        "They avoid the ford the weir-keepers say floods.",
        "She saw the tree Heem-Jasa believes is dying.",
        "It keeps a name the Dunmer gave it.",
        "the river he escaped through",
        "the house he lives in",
        "She plaits the mats her mother sells at the jetty market.",
        "He climbed the tree the cats use.",
        "The ground the tribes avoid is empty.",
        "the cow buffalo avoid",
        "the tree cats climb",
        "the temple people pray at",
    ]
    missed = [s for s in flagged if not hits25(s)]
    assert not missed, missed


def test_a_name_or_bare_plural_is_a_warning_and_a_pronoun_or_determiner_phrase_is_a_hard_hit():
    assert [t for _, t in hits25("the river he escaped through")] == ["hard"]
    assert [t for _, t in hits25("a Hist its people say is asleep")] == ["hard"]
    assert [t for _, t in hits25("the tree cats climb")] == ["soft"]
    assert [t for _, t in hits25("the temple people pray at")] == ["soft"]


def test_leaves_plain_relatives_and_ordinary_sentences():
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
        "I know that they say it is cursed.",
        "On this dock they call me the Broker.",
        "A warden heard the strangers called the Unbound.",
        "The Argonian Account says the forest is old.",
        "The merchant Teegya said Mud Tree was a fort.",
        "The Marque Landing captain says his privateers sank her.",
        "The Hist, they say, is asleep.",
        "ground that the tribes avoid",
        "The tribes avoid that ground.",
        "Cats climb that tree.",
        "People pray at the temple.",
        "The guards left the gate and the tribes followed the road.",
        "The day he left, the guards were told.",
        "He remembers the day he left and the way she walked.",
        "In the morning the guards left the camp.",
        "After the storm the tribes returned to the river.",
        "The fishers, the hunters, the tribes and the guards came.",
        "The marsh frogs sing at night.",
        "A river guard says the ford is shut.",
        "She told the elder he was wrong.",
        "They gave the man the key.",
        "All we know is that the Hist is asleep.",
        "The Thane Orsa said the ford was open.",
        "The journal says the player may rest.",
        "The harbour master charges a mooring toll.",
    ]
    noisy = [(s, hits25(s)) for s in clean if hits25(s)]
    assert not noisy, noisy


def test_ban_examples_agree_with_the_detector():
    assert all(hits25(s) for s in B25["bad"])
    assert not any(hits25(s) for s in B25["good"])
