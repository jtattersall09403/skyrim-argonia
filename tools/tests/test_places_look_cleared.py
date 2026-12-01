"""The look scene leaves out the world plants the place clears, by the build's own rule: a clear row takes the nearest
world ref of its base within CLEAR_TOL in plan, so a plant the world reseated a little since is still off."""
from tools.places.look.scene import cleared_ids


def test_a_reseated_plant_is_still_cleared_and_each_row_takes_one():
    world = [{"id": "w1", "base": "B", "pos": [100.0, 100.0, 128.8]},    # its row says z 129.4: the world reseated it
             {"id": "w2", "base": "B", "pos": [130.0, 100.0, 10.0]},     # a second of the same base, near
             {"id": "w3", "base": "C", "pos": [100.0, 100.0, 0.0]},      # another base at the same spot
             {"id": "w4", "base": "B", "pos": [500.0, 500.0, 0.0]}]      # far off
    clears = [{"base": "B", "pos": [100.0, 100.0, 129.4]}]
    assert cleared_ids(world, clears) == {"w1"}
    clears.append({"base": "B", "pos": [101.0, 100.0, 0.0]})            # a second row there takes the next nearest
    assert cleared_ids(world, clears) == {"w1", "w2"}
    assert cleared_ids(world, [{"base": "B", "pos": [300.0, 300.0, 0.0]}]) == set()   # nothing within the tolerance


def test_the_studio_reads_the_builds_tolerance():
    """The studio's clearRows (edits.js, its own test clear_rows.test.mjs) reaches as far as the build."""
    import re
    from pathlib import Path
    from tools.places.build import CLEAR_TOL
    js = (Path(__file__).resolve().parents[2] / "tools/places/studio/web/js/edits.js").read_text()
    assert float(re.search(r"export const CLEAR_TOL = ([\d.]+);", js).group(1)) == CLEAR_TOL
