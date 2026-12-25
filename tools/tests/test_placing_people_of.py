"""Who is in an outdoor space, as its builder wrote it (tools/places/placing/open_air.py)."""
import pytest

from tools.places.placing.open_air import people_of


def test_a_person_of_a_space_stands_at_a_thing_or_at_a_spot():
    rows = [{"who": "a", "at": "board"}, {"who": "b", "spot": "line.b"}]
    assert people_of({"people": rows}) == rows and people_of({}) == []
    with pytest.raises(SystemExit, match="c"):
        people_of({"people": [{"who": "c"}]})
