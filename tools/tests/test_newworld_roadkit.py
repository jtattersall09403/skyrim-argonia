import numpy as np

from tools.newworld import roadkit, roadpieces


def test_simplify_keeps_ends_and_corners():
    p = np.array([[0, 0], [1, 0.01], [2, 0], [2, 1], [2, 2]], float)
    q = roadkit.simplify(p, 0.1)
    assert (q[0] == p[0]).all() and (q[-1] == p[-1]).all()
    assert any((q == [2, 0]).all(1))
    assert not any((q == [1, 0.01]).all(1))


def test_held_run_mask_takes_the_longest_run():
    s = np.arange(10)[:, None] * np.ones((1, 2))
    k = np.array([1, 1, 0, 1, 1, 1, 1, 0, 1, 0], bool)
    assert (roadpieces.held_run_mask(s, k)[:, 0] == [3, 4, 5, 6]).all()


def test_pieces_split_to_the_edge_limit():
    # the kit-side shim imports the kit at load; its pieces() is plain numpy: read it by source
    src = roadkit.SHIM.read_text()
    a = src.index("PIECE = ")
    b = src.index("def worn(")
    ns = {"np": np, "W": {}}
    exec(src[a:b], ns)
    tris = ns["pieces"]([np.array([[0, 0, 0], [5, 0, 0], [0, 5, 0]], float)])
    assert all(max(np.linalg.norm(t[(i + 1) % 3] - t[i]) for i in range(3)) <= ns["PIECE"] for t in tris)
    assert abs(sum(np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / 2 for t in tris) - 12.5) < 1e-6
