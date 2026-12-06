"""An added door or container whose base has no name shows no prompt in the game: the draft check refuses it."""
from tools.places.draft.check import unnamed_use

BASES = {
    "Skyrim.esm:10AA96": {"type": "DOOR", "edid": "MetalCageDoor01NoName", "name": None, "model": "Clutter\\Common\\MetalCageDoor01.nif"},
    "Skyrim.esm:0AA043": {"type": "DOOR", "edid": "MetalCageDoor01", "name": "Cage Door", "model": "Clutter\\Common\\MetalCageDoor01.nif"},
    "Skyrim.esm:PRISON": {"type": "DOOR", "edid": "PrisonMarker", "name": None, "model": "Marker_Prison.nif"},
}


def test_unnamed_added_door_refused():
    assert unnamed_use([{"id": "a", "base": "Skyrim.esm:10AA96"}], BASES)


def test_named_door_marker_and_carried_pass():
    refs = [{"id": "a", "base": "Skyrim.esm:0AA043"}, {"id": "b", "base": "Skyrim.esm:PRISON"},
            {"id": "c", "base": "Skyrim.esm:10AA96", "src": "s1"}]
    assert unnamed_use(refs, BASES) == []
