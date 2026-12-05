"""The look's --hour (tools/places/look/verbs.py take_hour): the hour the people are drawn at, out of the args."""
import pytest

from tools.places.look import verbs


def test_hour_is_taken_out_of_the_args():
    args, h = verbs.take_hour(["at", "x.Y", "--hour", "17", "--people"])
    assert (args, h) == (["at", "x.Y", "--people"], 17.0)


def test_no_hour_leaves_the_args():
    assert verbs.take_hour(["at", "x.Y"]) == (["at", "x.Y"], None)


@pytest.mark.parametrize("bad", [["--hour"], ["--hour", "noon"], ["--hour", "25"]])
def test_a_bad_hour_is_refused(bad):
    with pytest.raises(ValueError):
        verbs.take_hour(bad)
