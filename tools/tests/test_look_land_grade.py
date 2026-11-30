"""`look land --grade`: a road's bed graded along a course laid by hand, level across its width at an even grade from
end to end, its shoulders blended back to the ground."""
import pytest

from tools.places.look.verbs import grade_heights


def bumpy(gx, gy):   # a lumpy hillside: rising to the north, with a mound every other vertex
    return gy * 40.0 + (25.0 if (gx + gy) % 2 else 0.0)


def test_the_bed_is_level_across_and_even_along():
    g = grade_heights([(0.0, 0.0), (0.0, 1280.0)], 256.0, 256.0, [0.0, 400.0], bumpy)
    bed = {k: v for k, v in g.items() if abs(k[0] * 128) <= 128 and 0 <= k[1] <= 10}
    for (gx, gy), z in bed.items():
        assert z == pytest.approx(400.0 * gy * 128 / 1280.0)        # even grade, the same across the bed
    steps = [bed[(0, b + 1)] - bed[(0, b)] for b in range(10)]
    assert max(steps) == pytest.approx(min(steps))                  # no lumps along the bed


def test_the_shoulder_blends_back_to_the_ground():
    g = grade_heights([(0.0, 0.0), (0.0, 1280.0)], 256.0, 384.0, [0.0, 400.0], bumpy)
    bed = g[(1, 6)]
    assert bed == pytest.approx(240.0)
    for gx in (2, 3):   # in the shoulder: between the bed's height and the ground's own at that vertex
        assert min(bed, bumpy(gx, 6)) <= g[(gx, 6)] <= max(bed, bumpy(gx, 6))
    assert (5, 6) not in g                                          # past the shoulder: untouched
