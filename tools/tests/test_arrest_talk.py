"""Our guards' arrest dialogue (tools/places/arrest_talk.json, built by ArgoniaPlaces/Build/CrimeTalk.cs): every slot
of each law is written, and no line names Skyrim's law (a Jarl, a hold, a Thane, Skyrim, the Legion or the Empire's
law here), counts a debt in months, or, at a native place, speaks of a cell."""
import json
import re
from pathlib import Path

import pytest

from tools.places import people

WORDS = json.loads(people.ARREST_TALK.read_text())
SLOTS = {"forcegreet", "wanted_petty", "wanted", "blocking_hello", "pay_prompt", "pay", "resist_prompt",
         "never_mind_prompt", "never_mind", "persuade_prompt", "persuade", "bribe_prompt", "bribe", "pursuit", "knock_over"}
FOREIGN_ONLY = {"jail_prompt", "jail", "resist"}
SKYRIM = re.compile(r"\b(jarls?|thanes?|skyrim|nords?|stormcloaks?|legion|empire|imperials?|talos|dragons?|dragonborn|"
                    r"holds?(?= (?:guard|law|crime|of)\b)|the hold|this hold|arrow in the knee|sovngarde|months?)\b", re.I)
CELL = re.compile(r"\b(jail|prison|cells?|dungeon|locked up)\b", re.I)


def lines(law: str):
    for slot, v in WORDS[law].items():
        for s in ([v] if isinstance(v, str) else v):
            yield slot, s


def test_every_slot_is_written():
    assert set(WORDS["native"]) == SLOTS, set(WORDS["native"]) ^ SLOTS
    assert set(WORDS["foreign"]) == SLOTS | FOREIGN_ONLY, set(WORDS["foreign"]) ^ (SLOTS | FOREIGN_ONLY)
    assert all(s.strip() for law in WORDS for _, s in lines(law))


@pytest.mark.parametrize("law", ["native", "foreign"])
def test_no_line_names_skyrims_law(law):
    bad = [(slot, s) for slot, s in lines(law) if SKYRIM.search(s) or (law == "native" and CELL.search(s))]
    assert not bad, bad


def test_the_check_reads_skyrims_routes():
    """The routes the place check closes are the ones measured: Skyrim's guard dialogue faction and guard voices."""
    from tools.places import check
    assert check.STOCK_GUARD_FACTION == "Skyrim.esm:02BE3B"
    assert set(check.STOCK_GUARD_VOICES) == {"MaleGuard", "MaleNordCommander", "FemaleNord"}
    assert check.STOCK_GUARD_FACTION not in people.GUARD_TALK.values()
    assert Path(people.__file__).read_text().count("STOCK_GUARD_DIALOGUE") == 1   # named, never given to a guard


@pytest.mark.parametrize("law", ["native", "foreign"])
def test_never_mind_promises_no_pardon(law):
    """The never-mind line runs vanilla's fragment, which clears no bounty: its words let the player go and say the
    debt is still owed, never that it is let pass or forgotten."""
    for s in ([WORDS[law]["never_mind"]] if isinstance(WORDS[law]["never_mind"], str) else WORDS[law]["never_mind"]):
        assert not re.search(r"let it (pass|go)|pardon|forget|forgiven|settled|closed", s, re.I), s
        assert re.search(r"still", s, re.I), s
