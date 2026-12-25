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


def test_a_spike_and_a_thin_dyke_at_the_water_are_worn_down_and_a_mound_is_left():
    A, near = np.full((40, 40), -60.0), np.full((40, 40), 900.0)
    A[10, 10] = 130.0                                    # one spike out of the water
    A[20:30, 20] = 130.0                                 # a dyke one vertex wide
    y, x = np.mgrid[:40, :40]
    A = np.maximum(A, 110 - 50 * np.hypot(y - 10, x - 30) / 2)       # a round mound
    assert B.crests(A, near)[1].any()
    D = B.worn(A, near)
    assert D.max() <= 0 and not B.crests(A + D, near)[1].any()
    assert (A + D)[10, 10] < 20 and ((A + D)[21:29, 20] < 40).all() and D[10, 30] == 0


def test_a_bank_never_takes_in_a_cell_no_place_carries():
    D = np.zeros((40, 40))
    D[5, 5] = D[5, 32] = -8.0                # inside cell 0,0; on the edge it shares with 1,0
    cells, beyond = B.by_cell(D, 0, 0, {(0, 0)})
    assert beyond == 1 and dict(cells) == {(0, 0): {(5, 5): -8.0}}
    cells, beyond = B.by_cell(D, 0, 0, {(0, 0), (1, 0)})
    assert not beyond and cells[0, 0][5, 32] == cells[1, 0][5, 0] == -8.0
