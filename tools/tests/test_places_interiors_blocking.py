"""The room check's `blocking` rule: furniture at a stair's head or foot, a doorway or an arrival, and a bed standing
free of every wall, read from triangles."""
import numpy as np

from tools.places import interiors


def box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return np.array([[c[i] for i in t] for t in f])


def piece(pid, kind, edid, x=0, y=0, z=0):
    return {"id": pid, "kind": kind, "edid": edid, "model": pid, "base": pid,
            "m": [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]}


def tris_of(shapes):
    def f(p):
        t = shapes[p["id"]]
        m = np.asarray(p["m"], float)
        return t + m[:3, 3]
    return f


def stair():
    # a flight rising along +y from z 0 to 100: steps as a wedge of boxes
    t = np.concatenate([box((-60, i * 20, 0), (60, i * 20 + 20, 10 * (i + 1))) for i in range(10)])
    return t


def room(bed_xy, bed_z=0):
    shapes = {"stair": stair(), "bed": box((-45, -100, 0), (45, 100, 50)),
              "wall": box((-300, 400, 0), (300, 420, 300))}
    ps = [piece("stair", "building", "StoneStairs01"), piece("bed", "furniture", "BedDouble", *bed_xy, bed_z),
          piece("wall", "static", "RoomWall01")]
    return ps, shapes


def run(ps, shapes, **kw):
    return interiors.blocking(ps, tris=tris_of(shapes), **kw)


def test_a_bed_at_a_stair_head_fails():
    ps, sh = room((0, 280), 100)      # the head landing at y 200, z 100; the bed's foot end lies 80 past it... bed spans 180..380
    got = [x for x in run(ps, sh) if x["rule"] == "way"]
    assert got and got[0]["id"] == "bed" and "head of stair" in got[0]["blocks"]


def test_the_bed_two_metres_away_passes():
    ps, sh = room((0, 700))
    ps[2] = piece("wall", "static", "RoomWall01", 0, 400)    # a wall beside it for the second rule
    sh["wall"] = box((-300, 0, 0), (300, 20, 300))
    ps[1]["m"][1][3] = 120
    sh["bed"] = box((-45, -100, 0), (45, 100, 50))
    # the stair's head is 300 units from the bed's nearest face, the wall lies against its far end
    ps[0]["m"][1][3] = -700
    got = run(ps, sh)
    assert [x for x in got if x["rule"] == "way"] == []


def test_a_bed_standing_free_fails_and_one_by_a_wall_passes():
    ps, sh = room((0, 0))
    sh["wall"] = box((-300, 400, 0), (300, 420, 300))
    ps[0]["m"][1][3] = -2000
    free = [x for x in run(ps, sh) if x["rule"] == "free"]
    assert free and free[0]["id"] == "bed"
    ps[1]["m"][1][3] = 400 - 100 - 10      # its head end 10 units from the wall
    assert [x for x in run(ps, sh) if x["rule"] == "free"] == []


def test_a_door_and_an_arrival_are_ways():
    shapes = {"bed": box((-45, -100, 0), (45, 100, 50)), "wall": box((-300, -600, 0), (300, -580, 300)),
              "door": box((-50, -5, 0), (50, 5, 200))}
    ps = [piece("bed", "furniture", "BedDouble", 0, 0), piece("wall", "static", "RoomWall01"),
          piece("door", "door", "LoadDoor", 0, 130)]
    ps[2]["door"] = {"to_space": "exterior"}
    got = run(ps, shapes, arrivals=[([0, -150, 0], "x")])
    blocks = {x["blocks"] for x in got if x["rule"] == "way"}
    assert any("doorway" in b for b in blocks) or any("arrival" in b for b in blocks)


def test_a_bed_standing_at_the_head_level_blocks_it():
    # the bed's base a few units under the head tread (z 100): it stands on the same loft
    ps, sh = room((0, 280), 94)
    got = [x for x in run(ps, sh) if x["rule"] == "way"]
    assert got and "head of stair" in got[0]["blocks"] and got[0]["dist"] <= 40
    ps, sh = room((0, 280), -300)      # a floor below the loft is no block
    assert [x for x in run(ps, sh) if x["rule"] == "way"] == []
