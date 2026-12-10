"""A calm animal behaves as its kind's bindings row says: a shy kind flees with the deer's ring, every other stands."""
from tools.newworld.verify import reads_calm
from tools.newworld.ecology.place import FLEES


def row(**k):
    return {"aggression": "Unaggressive", "ai_template": "False", "aggro_radius": "False", "confidence": "Cowardly"} | k


def test_a_shy_kind_flees_with_the_deers_ring():
    assert reads_calm(row(aggro_radius="True"), flees=True)
    assert not reads_calm(row(), flees=True)


def test_a_standing_kind_carries_no_ring():
    """HTBM's fellrunner built with the deer's ring turned to fight at Helstrom's gate: it stands now."""
    assert reads_calm(row(), flees=False)
    assert not reads_calm(row(aggro_radius="True"), flees=False)
    assert "fellrunner" not in FLEES and "river-otter" in FLEES


def test_an_aggressive_or_templated_copy_never_reads_calm():
    assert not reads_calm(row(aggression="Aggressive"), flees=False)
    assert not reads_calm(row(ai_template="True"), flees=False)
