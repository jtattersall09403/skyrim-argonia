"""The tall-plant screen budget (owner #118 item 6): which plants count, and that a cell at the budget sits at Skyrim's
lushest ground's 99th percentile (0.21) and refuses the next shoulder-high bush."""
from tools.newworld.place import place as P


def test_what_counts_as_a_screen():
    bush = [-60, -60, 0, 60, 60, 150]
    assert P.screen_width("understorey", bush, 1.0) == 120
    assert P.screen_width("herb", [-20, -20, 0, 20, 20, 40], 1.0) == 0          # under the shoulder
    assert P.screen_width("canopy_tree", bush, 1.0) == 0                        # a trunk, not a screen
    assert P.screen_width("boulder", bush, 1.0) == 0
    assert P.screen_width("understorey", bush, 0.5) == 0                        # scaled under the shoulder


def test_budget_is_skyrims_lushest():
    full = [P.SCREEN_MAX]
    assert abs(P.screen_share(full) - P.SCREEN_P) < 1e-9
    assert P.screen_share([P.SCREEN_MAX, 120]) > P.SCREEN_P
