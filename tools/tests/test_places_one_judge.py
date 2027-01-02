"""One judge for every placing in a room (rooms_rest.judge): what the stroke accepts the rooms rule accepts, and settle
never ends in a state the rule rejects. Read from the real meshes of Gideon's kit rooms at run time (skipped where the
game data is absent): the three placings the stroke once wrote and the rule rejected (2026-12-20, #131), and a few
hundred random placings in one room."""
import copy
import os
import random
import sys
from pathlib import Path

import pytest

from tools.places import rooms_rest, settle

OUT = Path(__file__).resolve().parents[2] / "out"


@pytest.fixture(autouse=True)
def _real_out(_own_out, _own_out_session, monkeypatch):
    """The game data the build made under out/ (read only): the suite's own out/ holds none of it."""
    root = Path(_own_out_session)
    for name, mod in list(sys.modules.items()):
        if not name.startswith("tools.") or mod is None:
            continue
        for attr, v in list(vars(mod).items()):
            if isinstance(v, Path) and v.is_relative_to(root):
                monkeypatch.setattr(mod, attr, OUT / v.relative_to(root))


def _op(space, i, base, kind, pos, rot=4.71239):
    return {"op": "ref.add", "space": space, "n": 1, "stroke": 1, "call": "fault", "at": "2026-12-20T08:07:26Z",
            "ref": {"id": i, "base": base, "kind": kind, "pos": pos, "rot": [0.0, 0.0, rot], "scale": 1.0,
                    "layer": "place", "flags": [], "seat": {"mode": "free", "dz": 0.0}, "why": "test", "tier": "AGENT_INVENTED"}}


BENCH = _op("Home41", "gideon.LOOK144BQPLACE", "Skyrim.esm:021374", "furniture", [300.0, 12.0, 0.45])
BARREL = _op("Home41", "gideon.LOOK146BQPLACE", "Skyrim.esm:000845", "container", [300.0, -50.0, 16.04])
LOOM = _op("HomeWeaver", "gideon.LOOK148BQPLACE", "Valenwood.esp:03287A", "furniture", [300.0, 40.0, 4.0])
CRATE = _op("Home23", "gideon.LOOK128BQPLACE", "King of the Murkmire.esp:08EAE1", "clutter", [300.0, 40.0, 13.92])


def _scene(space, ops=None):
    from tools.places import shape
    from tools.places.look.scene import Scene
    try:
        sc = Scene("gideon", ops, space=space)
    except Exception as e:  # noqa: BLE001 - no game data on this machine
        pytest.skip(f"Gideon's room {space} cannot be read here: {e}")
    if not shape.REAL or not any(p.get("resolved") for p in sc.pieces):
        pytest.skip("the game's meshes are absent here")
    return sc


def _stroke(sc, op):
    """The stroke's verdict as `look place` gives it: settled, then judged by the rule; the ops written, or the why."""
    from tools.places.look import verbs
    ops = verbs.seat_and_clear(sc, [copy.deepcopy(op)])
    verbs.ruled(sc, ops)
    return ops


@pytest.mark.parametrize("space,ctx,op,said", [
    ("Home41", [BENCH], BARREL, "cut"),     # a barrel 23 into a bench: settle lifted it onto the bench
    ("HomeWeaver", [], LOOM, "cut"),        # a loom 23 into the wall: settle took it for a hanging and left it
    ("Home23", [], CRATE, "floats"),        # a crate the game drops: settle called it seated
])
def test_the_three_gideon_placings_the_rule_rejects_are_refused_by_the_stroke_and_by_settle(space, ctx, op, said):
    sc = _scene(space, ctx or None)
    i = op["ref"]["id"]
    assert [f for f in rooms_rest.judge(rooms_rest.after(sc, [op]), {i}) if i in (f["id"], f["into"])]
    try:
        ops = _stroke(sc, op)              # the room's own furniture moves on: settled clear of what it cut is as good as refused
    except ValueError:
        pass
    else:
        assert not rooms_rest.added(sc, ops), "what the stroke writes, the rule accepts"
    placed = _scene(space, ctx + [op])
    got = settle.settle(placed.pieces, [i], {})
    moves = settle.ops(placed, got)
    left = [f for f in rooms_rest.judge(rooms_rest.after(placed, moves), {i}) if i in (f["id"], f["into"])]
    assert left or moves, "settle moves it clear, or the room is rejected and `interiors settle` refuses it"
    assert not any(g["id"] == i and not g["left"] and "raised" in g["did"] and "LOOK144" in str(g.get("on"))
                   for g in got), "never lifted onto the bench it cuts"


def test_the_loom_is_no_wall_thing_and_a_tapestry_is():
    assert not settle.on_wall({"edid": "01loom", "model": "randomresourceships-beds/loom_01.nif",
                               "lo": [-40, -60, 0], "hi": [40, 60, 150]})
    assert settle.on_wall({"edid": "TapestryArgonian01", "model": "clutter/tapestry01.nif",
                           "lo": [0, -60, -80], "hi": [4, 60, 80]})


def test_what_the_stroke_accepts_the_rule_accepts_over_random_placings_in_one_room():
    """PLACING_PROPERTY_N placings (default 60 in the lane check; 300 run by hand on 2026-12-20, 0 disagreements)."""
    from tools.places.look import verbs
    sc = _scene("Home41")
    bases = ["Skyrim.esm:000845", "King of the Murkmire.esp:08EAD7", "Skyrim.esm:021374", "King of the Murkmire.esp:08EAE1"]
    rnd = random.Random(131)
    x1, y1, x2, y2 = sc.plan_box
    accepted = 0
    for n in range(int(os.environ.get("PLACING_PROPERTY_N", "60"))):
        op = _op("Home41", f"gideon.PROP{n:03d}", rnd.choice(bases), None,
                 [rnd.uniform(x1, x2), rnd.uniform(y1, y2), rnd.uniform(0, 40)], rnd.uniform(0, 6.28))
        try:
            ops = verbs.seat_and_clear(sc, [op])
            verbs.ruled(sc, ops)
        except ValueError:
            continue
        accepted += 1
        i = op["ref"]["id"]
        assert not rooms_rest.added(sc, ops), op
        assert not [f for f in rooms_rest.judge(rooms_rest.after(sc, ops), {i}) if i in (f["id"], f["into"])], op
    assert accepted
