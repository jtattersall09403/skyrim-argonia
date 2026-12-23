"""A cliff of land at a kit city's foot graded back to a bank (tools/places/kit_banks.py)."""
import numpy as np

from tools.places import kit_banks as B


def cliff():
    """Water to the west, a hill 900 high standing straight out of it; a wall far to the south."""
    A = np.full((60, 60), -60.0)
    A[:, 20:] = 900.0
    y, _ = np.mgrid[:60, :60]
    return A, np.minimum((y + 4) * 128.0, 2500.0)


def test_a_cliff_is_found_and_graded_to_a_bank_with_nothing_raised():
    A, near = cliff()
    pick, found = B.groups(A, near)
    assert len(found) == 1
    D = B.graded(A, pick, near)
    assert D.max() <= 0 and (D[A < B.WATER] == 0).all()
    mid = B.slopes(A + D)[15:50]
    assert np.percentile(mid[mid > 0], 90) < 50 and not B.groups((A + D)[15:50], near[15:50])[1]


def test_the_apron_of_a_piece_is_never_moved():
    A, near = cliff()
    near[30:32] = 128.0
    assert (B.graded(A, B.groups(A, near)[0], near)[30:32] == 0).all()
