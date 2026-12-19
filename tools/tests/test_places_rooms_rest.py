"""The `rooms` rule on the case the owner saw: Giovesse's key chest, set with its origin at the kit reserve's
underside height, sunk 19 units into the key bench the kit built into hut 2; the room's settle seats it."""
import json
import shutil

import pytest

from tools.places.seat import PLACES

CHEST = "giovesse.9J81BB0SG3XXV5PGZ7H30E755K"
SUNK_Z = 63.21   # the kit reserve's base height (0.903 m) written as the chest's origin, as it was built


@pytest.fixture
def giovesse(tmp_path):
    if not (PLACES / "giovesse" / "place.json").exists():
        pytest.skip("no Giovesse place files")
    shutil.copytree(PLACES / "giovesse", tmp_path / "giovesse")
    f = tmp_path / "giovesse" / "spaces" / "Outshut2" / "refs.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    for r in rows:
        if r["id"] == CHEST:
            r["pos"][2] = SUNK_Z
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    try:
        from tools.places import rooms_rest
        rooms_rest.room_faults("giovesse", "Outshut2", tmp_path)
    except (FileNotFoundError, KeyError) as e:   # no built bundles or meshes on this machine
        pytest.skip(f"no meshes: {e}")
    return tmp_path, f


def test_the_sunk_chest_is_seated_by_the_hand_found_by_rooms_and_cured_by_settle(giovesse):
    from tools.places import rooms_rest, settle
    from tools.places.look.scene import Scene
    places, f = giovesse
    _hand_stroke_seats_the_chest_and_refuses_one_it_cannot(places)
    found = rooms_rest.room_faults("giovesse", "Outshut2", places)
    assert any(CHEST in x and "cuts" in x for x in found), found
    sc = Scene("giovesse", None, places=places, space="Outshut2")
    got = next(g for g in settle.settle(sc.pieces, [CHEST], {}) if g["id"] == CHEST)
    assert not got["left"] and got["dz"] > 15
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    for r in rows:
        if r["id"] == CHEST:
            r["pos"] = [r["pos"][0] + got["dx"], r["pos"][1] + got["dy"], r["pos"][2] + got["dz"]]
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert not [x for x in rooms_rest.room_faults("giovesse", "Outshut2", places) if CHEST in x]


def _hand_stroke_seats_the_chest_and_refuses_one_it_cannot(places):
    """A move or place in the room seats the thing as it is written; one settle cannot seat is refused."""
    from tools.places.look import verbs
    from tools.places.look.scene import Scene
    sc = Scene("giovesse", None, places=places, space="Outshut2")
    sess = {"strokes": [], "n": 0}
    ops = verbs.hand(sc, "move", [CHEST, "0", "0", "0", "--piece"], sess)
    assert ops[0]["after"]["pos"][2] > SUNK_Z + 15 and "raised" in ops[0]["_seated"], ops[0].get("_seated")
    with pytest.raises(ValueError, match="not written"):   # a second chest into the first one's place
        verbs.hand(sc, "place", ["King of the Murkmire.esp:B7F081", f"-25.48,63.14,{SUNK_Z}", "--why", "t"], sess)
    typed = verbs.hand(sc, "move", [CHEST, "0", "0", "0", "--piece", "--force"], sess)
    assert typed[0]["after"]["pos"][2] == SUNK_Z
