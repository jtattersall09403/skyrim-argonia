"""tools/ingame/faults.py: add, list, state, retakes, tally on made-up stills."""
import json

import pytest

from tools.ingame import faults as F


def _still(d, n, label, pos, cell="Wilderness 0A107C6A", ws="ArgoniaBlackMarsh 0A000800", day="2026-12-03"):
    (d / f"{n:03d}-{label}.json").write_text(json.dumps({"taken": f"{day}T10:00:00Z", "state": {
        "pos": pos, "facing": {"x": 5.0, "z": 90.0}, "cell": cell, "worldspace": ws, "hour": 9.5}}))


@pytest.fixture
def env(tmp_path):
    places, stills = tmp_path / "places", tmp_path / "stills"
    (places / "town").mkdir(parents=True)
    stills.mkdir()
    _still(stills, 1, "gate", [0.0, 0.0, 10.0])
    _still(stills, 2, "far", [5000.0, 0.0, 10.0])
    _still(stills, 3, "near", [100.0, 0.0, 10.0])
    _still(stills, 4, "room", [1.0, 2.0, 3.0], cell="ANP_Hut 1B000001", ws="")
    _still(stills, 5, "again", [0.0, 0.0, 10.0], day="2026-12-04")
    return places, stills


def test_add_reads_the_spot(env):
    places, stills = env
    r = F.add("town", 1, "a disc on its rim", "r2c2", "118.36", places=places, stills=stills)
    assert r["id"] == "F001" and r["spot"]["pos"] == [0.0, 0.0, 10.0] and r["spot"]["heading"] == 90.0
    assert r["spot"]["pitch"] == 5.0 and r["spot"]["cell"].startswith("Wilderness") and r["owner_item"] == "118.36"
    assert F.read("town", places)[0]["name"] == "001-gate"


def test_states_and_list(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills)
    with pytest.raises(SystemExit):
        F.move("town", "F001", "seen", n=5, places=places, stills=stills)   # only a cured row is seen
    with pytest.raises(SystemExit):
        F.move("town", "F001", "cured", places=places, stills=stills)        # cured needs a note
    F.move("town", "F001", "cured", "moved it", places=places, stills=stills)
    assert F.move("town", "F001", "seen", n=5, places=places, stills=stills)["state"] == "seen"
    F.move("town", "F001", "reopen", n=5, what="still there", places=places, stills=stills)
    F.add("town", 2, "b", places=places, stills=stills)
    F.move("town", "F002", "not-a-fault", "a real shrine", places=places, stills=stills)
    rows = F.read("town", places)
    assert [r["state"] for r in rows] == ["open", "not-a-fault"] and len(rows[0]["log"]) == 4
    assert "F001  open" in F.table(rows)


def test_retakes_walk_order_and_rooms(env):
    places, stills = env
    for n in (1, 2, 3, 4):
        F.add("town", n, f"f{n}", places=places, stills=stills)
        F.move("town", f"F{n:03d}", "cured", "done", places=places, stills=stills)
    lines = F.retakes("town", places)
    assert [ln.split()[1] for ln in lines] == ["retake-town-F001", "retake-town-F003", "retake-town-F002",
                                              "coc-town-ANP_Hut", "retake-town-F004"]
    assert all("|hour=12'" in ln for ln in lines if "retake-" in ln)   # walk 3's retakes came out at 08:20
    assert "pos=0.0,0.0,170.0|drop=1|angle=5.0,90.0|view=first" in lines[0] and "coc ANP_Hut" in lines[3]


def test_tally_by_session(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills)
    F.move("town", "F001", "cured", "x", places=places, stills=stills)
    F.move("town", "F001", "seen", n=5, places=places, stills=stills)
    t = F.tally(places)
    assert "town: 1 rows; open 0, cured 0, seen 1" in t
    assert "walk 2026-12-03: open 1" in t and "walk 2026-12-04: seen 1" in t
