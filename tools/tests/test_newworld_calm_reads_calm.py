"""A calm animal's base, as the game reads it, never starts a fight: the flee ring only on Skyrim's prey races."""
from tools.newworld.verify import reads_calm

DEER = "0CF89B:Skyrim.esm"


def row(**k):
    return {"aggression": "Unaggressive", "ai_template": "False", "aggro_radius": "False", "confidence": "Cowardly",
            "race": DEER} | k


def test_a_deer_with_the_flee_ring_reads_calm():
    assert reads_calm(row(aggro_radius="True"))


def test_the_flee_ring_on_a_mods_race_reads_hostile():
    """HTBM's fellrunner (CIPHTBMGallimimus) built with the deer's ring attacked the player at Helstrom's gate."""
    assert not reads_calm(row(aggro_radius="True", race="02027D:ArgoniaNewWorld.esm"))


def test_no_ring_and_unaggressive_reads_calm_on_any_race():
    assert reads_calm(row(race="02027D:ArgoniaNewWorld.esm"))
    assert not reads_calm(row(aggression="Aggressive"))
    assert not reads_calm(row(ai_template="True"))
