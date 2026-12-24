"""A nested kept row whose recording holds the same files as its outer row's never ends the outer row's recording."""
from tools.places.draft import rowcache


def test_an_equal_set_is_not_taken_in_place_of_the_rows_own():
    outer, inner = {"a"}, {"a"}
    stack = [outer, inner]
    rowcache._drop(stack, inner)
    assert len(stack) == 1 and stack[0] is outer
    outer.add("b")
    rowcache._drop(stack, outer)
    assert stack == []
