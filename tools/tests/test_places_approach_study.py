"""The approach study's navmesh walk, its people and its sound reading (tools/places/approach_study.py)."""
import numpy as np

from tools.places import approach_study as S


def strip_graph(n=60, step=140.0, raised_from=40):
    """A straight line of triangles heading east, the last ones a bridge over the land."""
    mid = np.asarray([[i * step, 0.0, 500.0 if i >= raised_from else 0.0] for i in range(n)])
    nbr = [[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)]
    return {"mid": mid, "raised": mid[:, 2] > 0, "nbr": nbr}


def test_the_walk_follows_the_navmesh_onto_a_bridge_and_keeps_its_height():
    N = strip_graph()
    G = np.zeros((2, 2), np.float32)   # no painted road at all: the raised triangles are the made way
    routes = S.nav_routes(N, G, (0.0, 0.0, 128.0), [0.0, 0.0, 0.0], 7000.0)
    assert len(routes) == 1
    r = routes[0]
    assert r[0][:2] == [0, 0] and r[-1][0] > 6000
    assert any(q[2] == 500 for q in r)


def test_people_count_only_when_live_and_by_role():
    assert S.live({"flags": []}) and not S.live({"flags": ["initially_disabled"]}) and not S.live({"enable_parent": {"ref": "x"}})
    assert S.role_of("WhiterunGuard") == "guard" and S.role_of("CarriageDriver") == "carriage driver"
    assert S.role_of("Hulda") == "person"
