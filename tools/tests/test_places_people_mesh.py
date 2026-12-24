"""Every person's spots stand on the walking mesh the place's arrival reaches (tools/places/people_mesh.py), and a shut
shell carries no walking mesh (tools/places/shut_in.py)."""
import json

import numpy as np

from tools.navmesh import nvnm, params
from tools.places import check as C, people_mesh as PM, shut_in as X

W, P = "ArgoniaNewWorld.esm", "ArgoniaNWPlaces.esp"


def nv(*quads):
    """A mesh of flat rectangles (x0, y0, x1, y1, z), each an island of its own."""
    verts, tris = [], np.zeros(2 * len(quads), nvnm.TRI)
    for i, (x0, y0, x1, y1, z) in enumerate(quads):
        verts += [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]
        a, t = 4 * i, 2 * i
        tris[t] = ((a, a + 1, a + 2), (-1, -1, t + 1), nvnm.FOUND, 0)
        tris[t + 1] = ((a, a + 2, a + 3), (t, -1, -1), nvnm.FOUND, 0)
    return nvnm.Nvnm(1, (0, 0), None, np.array(verts, np.float32), tris)


def walls(x0, y0, x1, y1, z0=0.0, z1=300.0, sides="wesn"):
    out = []
    for s, (a, b) in {"s": ((x0, y0), (x1, y0)), "n": ((x0, y1), (x1, y1)), "w": ((x0, y0), (x0, y1)), "e": ((x1, y0), (x1, y1))}.items():
        if s in sides:
            out += [[[*a, z0], [*b, z0], [*b, z1]], [[*a, z0], [*b, z1], [*a, z1]]]
    return np.array(out, float)


STREET, INSIDE = (0, 0, 2000, 1000, 100), (400, 1300, 700, 1600, 90)
SHELL = walls(350, 1250, 750, 1650)


def row(*quads):
    return {"fid": 0x10, "space": "exterior", "cell": [0, 0], "nv": nv(*quads)}


def test_the_inside_of_a_shut_shell_loses_its_mesh():
    n = row(STREET, INSIDE)
    n["nv"].doors = np.array([(0, nvnm.PATHING_DOOR, 7)], nvnm.DOOR_TRI)
    assert X.drop([n], SHELL) == 2
    v = n["nv"]
    assert len(v.tris) == 2 and len(v.verts) == 4 and v.verts[:, 1].max() == 1000
    assert v.tris["e"][0][2] == 1 and v.tris["e"][1][0] == 0 and v.doors["tri"].tolist() == [0]
    assert X.drop([n], SHELL) == 0


def test_a_shell_open_on_one_side_a_doors_arrival_and_a_walk_aloft_stay():
    assert X.drop([row(STREET, INSIDE)], walls(350, 1250, 750, 1650, sides="wen")) == 0
    assert X.drop([row(STREET, INSIDE)], SHELL, [[500.0, 1400.0, 95.0]]) == 0
    assert X.drop([row(STREET, (400, 1300, 700, 1600, 900))], walls(350, 1250, 750, 1650, 800, 1100)) == 0


def test_a_low_kerb_shuts_nothing_in():
    assert X.drop([row(STREET, INSIDE)], walls(350, 1250, 750, 1650, 0, 90 + X.BAND[0] - 1)) == 0


def test_links_into_a_cut_mesh_follow_its_new_numbers():
    a, b = row(INSIDE, STREET), {**row((2000, 0, 6000, 5000, 100)), "fid": 0x11}
    for n, t, k, other, ot in ((a, 2, 1, 0x11, 1), (b, 1, 2, 0x10, 2)):
        n["nv"].links = np.array([(nvnm.PORTAL, other, ot)], nvnm.LINK)
        n["nv"].tris["e"][t][k] = 0
        n["nv"].tris["flags"][t] |= nvnm.EDGE_LINK[k]
    a["nv"].doors = np.array([(2, nvnm.PATHING_DOOR, 7)], nvnm.DOOR_TRI)
    assert X.drop([a, b], SHELL) == 2
    assert a["nv"].doors["tri"].tolist() == [0] and a["nv"].tris["e"][0].tolist() == [-1, 0, 1] and a["nv"].tris["v"].max() == 3
    assert b["nv"].links["tri"].tolist() == [0] and a["nv"].links["tri"].tolist() == [1]


def ctx(tmp_path, spots, quads=(STREET, INSIDE), solids=SHELL, ring=64):
    (tmp_path / "arrival.json").write_text(json.dumps({"x": 1000, "y": 100}))
    (tmp_path / "place.json").write_text('{"kind": "kit"}')
    n = C.Nav(f"{W}:000600", "exterior", (0, 0), nv(*quads), lambda r: "")
    refs = [{"fk": f"{P}:{0x100 + i:06X}", "space": "exterior", "pos": list(p), "base_type": bt} for i, (p, bt) in enumerate(spots)]
    packs = [{"fk": f"{P}:{0x200 + i:06X}", "edid": f"x_work{i}", "location": r["fk"], "radius": ring} for i, r in enumerate(refs)]
    c = {"place_id": "t", "place_dir": tmp_path, "navs": {n.fk: n}, "solids": solids,
         "plan": {"refs": [], "people": {"npcs": [{"fk": f"{P}:000010"}], "actors": [{"fk": f"{P}:000011"}], "markers": []}},
         "dump": {"refs": refs, "packages": packs, "npcs": [{"fk": f"{P}:000010", "name": "Ann", "edid": "t_ANN", "packages": [p["fk"] for p in packs]}],
                  "actors": [{"fk": f"{P}:000011", "base": f"{P}:000010"}]}}
    return c, C.components(c["navs"], {})


def said(tmp_path, *spots, **kw):
    return [r["fault"].split(":")[0] for r in PM.judged(*ctx(tmp_path, spots, **kw))]


def test_each_way_a_spot_is_wrong(tmp_path):
    assert said(tmp_path, ((500, 500, 100), None)) == [""]
    assert said(tmp_path, ((500, 1060, 100), None)) == ["off"]                    # past a body's width of the street
    assert said(tmp_path, ((500, 1060, 100), "FURN")) == [""]                     # a seat is reached from beside it
    assert said(tmp_path, ((550, 1450, 90), None)) == ["cut off"]                 # inside the shell
    crate = walls(480, 480, 510, 510, 100, 250)
    assert said(tmp_path, ((495, 495, 100), None), solids=crate) == ["in a solid"]
    near = (500, 1040, 700, 1200, 100)                                            # an island in his ring, he off the mesh
    assert said(tmp_path, ((600, 1019, 100), None), quads=(STREET, near), solids=np.zeros((0, 3, 3))) == ["beside a shut island"]


def test_the_checks_say_it_for_a_kit_place(tmp_path):
    c, comp = ctx(tmp_path, [((550, 1450, 90), None)])
    assert C.kit_place(c) and "is cut off" in PM.faults(c, comp)[0]
    assert "a closed inside carries walking mesh: 2 triangles" in X.left(c["navs"], comp, SHELL)[0]
    assert X.left(c["navs"], comp, SHELL, [[550, 1450, 90]]) == []


def test_fix_moves_a_point_onto_the_arrivals_mesh_and_never_through_a_wall(tmp_path):
    at = {"space": "exterior", "pos": [500, 1060, 100]}
    (tmp_path / "people.jsonl").write_text(json.dumps({"id": "t.ANN", "work": at, "routine": [{"at": dict(at)}]}) + "\n")
    c, comp = ctx(tmp_path, [((500, 1060, 100), None)], solids=np.zeros((0, 3, 3)))
    moved, owed = PM.fix(c, comp)
    r = json.loads((tmp_path / "people.jsonl").read_text())
    assert len(moved) == 1 and not owed and r["work"]["pos"] == r["routine"][0]["at"]["pos"] and r["work"]["pos"][1] <= 1000 - PM.INSET / 2
    (tmp_path / "people.jsonl").write_text(json.dumps({"id": "t.ANN", "work": at}) + "\n")
    c, comp = ctx(tmp_path, [((500, 1060, 100), None)], solids=walls(-500, 1020, 2500, 1021, 0, 300, "s"))
    moved, owed = PM.fix(c, comp)
    assert not moved and len(owed) == 1


def test_two_people_on_one_spot_at_one_hour_are_stood_apart(tmp_path):
    def one(i, start, pos=(500, 500, 100)):
        return {"id": f"t.{i}", "name": i, "routine": [{"start": start, "hours": 6, "kind": "work", "at": {"space": "exterior", "pos": list(pos), "radius": 64}}]}
    (tmp_path / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [one("A", 8), one("B", 10), one("C", 9), one("N", 20)]))
    c, comp = ctx(tmp_path, [((500, 500, 100), None)], solids=np.zeros((0, 3, 3)))
    moved, owed = PM.apart(c, comp)
    at = {r["name"]: r["routine"][0]["at"]["pos"] for r in map(json.loads, (tmp_path / "people.jsonl").read_text().splitlines())}
    assert len(moved) == 2 and not owed and at["A"] == at["N"] == [500, 500, 100]     # the night's one has the spot to himself
    assert min(np.hypot(*np.subtract(at[a][:2], at[b][:2])) for a, b in ("AB", "AC", "BC")) >= PM.APART
    assert PM.apart(c, comp) == ([], [])


def test_a_kit_room_is_meshed_finer_than_the_world():
    assert params.recast(True)["cs"] < params.recast()["cs"] and params.recast(True)["agentHeight"] < params.recast()["agentHeight"]
    assert {k for k, v in params.recast(True).items() if v != params.recast()[k]} <= set(params.ROOM)


def door_ctx(tmp_path, lands):
    """A room whose door lands one at `lands` outside, its mesh naming the street's triangle however far off."""
    c, _ = ctx(tmp_path, [((50, 50, 0), None)])
    c["dump"]["refs"][0]["space"] = "Room"
    c["dump"]["refs"] += [{"fk": f"{P}:000300", "space": "exterior", "pos": lands, "door": {"to_ref": f"{P}:000301", "to_pos": [50, 50, 0]}},
                          {"fk": f"{P}:000301", "space": "Room", "pos": [50, 0, 0], "door": {"to_ref": f"{P}:000300", "to_pos": lands}}]
    room = nv((0, 0, 100, 100, 0))
    c["navs"][f"{P}:000400"] = C.Nav(f"{P}:000400", "Room", None, room, lambda r: "")
    c["navs"][f"{P}:000400"].doors = [(0, f"{P}:000301")]
    c["navs"][f"{W}:000600"].doors = [(0, f"{P}:000300")]
    return c, C.components(c["navs"], {f"{P}:000300": f"{P}:000301", f"{P}:000301": f"{P}:000300"})


def test_a_room_whose_door_lands_off_the_mesh_shuts_its_people_in(tmp_path):
    assert [r["fault"] for r in PM.judged(*door_ctx(tmp_path, [500, 950, 100]))] == [""]
    assert [r["fault"].split(":")[0] for r in PM.judged(*door_ctx(tmp_path, [500, 1200, 100]))] == ["no way out"]


class Land:
    box = (-3, -3, 3, 3)


def test_a_quarter_past_the_provinces_edge_is_meshed_as_ours(monkeypatch):
    from tools.navmesh import stitch, world
    from tools.places import build as B
    monkeypatch.setattr(world, "navmesh_cells", lambda land, table=None: {(0, 0)})
    past = B.edge_cells(np.concatenate([SHELL, SHELL - [4096, 0, 0], SHELL + [9 * 4096, 0, 0]]), Land)
    assert past == {(-1, 0)}
    a, b = row(STREET), {**row((-500, 0, 0, 1000, 100)), "fid": stitch.fid(stitch.NAVM_FIRST + 5), "cell": [-1, 0], "nvmi": b"x"}
    a["nv"].links = np.array([(nvnm.PORTAL, b["fid"], 0)], nvnm.LINK)
    B.own_edge_cells([a, b], past)
    assert b["fid"] == B.raw_fid(B.NAV_SELF, stitch.NAVM_FIRST + 5) == a["nv"].links["navm"][0] and a["joined"] and b["nvmi"] is None


def test_no_places_id_block_takes_the_edge_meshes_ids():
    from tools.navmesh.stitch import NAVM_FIRST
    from tools.places import build as B
    n = (NAVM_FIRST - B.BLOCK_FIRST) // B.BLOCK_SIZE
    assert B.block_holds_edge_navm(n) and B.block_holds_edge_navm(n + 1) and not B.block_holds_edge_navm(n - 1) and not B.block_holds_edge_navm(n + 4)
