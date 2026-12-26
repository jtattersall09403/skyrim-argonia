"""A book case's bare boards are filled with books (tools/places/placing/booked.py), and goods lie under a batten (lay.py)."""
import math

import numpy as np

from tools.places.placing import booked, lay
from tools.places.placing.body import Body, rot
from tools.tests.placing_kit import box

CASE = "ArgoniaOwn.esp:0F700C"


def shelf(peg=False):
    """Three boards 1 m long and 27 cm deep between two posts, a back at +y; `peg`: a sliver hung just under the second."""
    parts = [box(-0.5, -0.12, z, 0.5, 0.15, z + 0.02) for z in (0.1, 0.55, 0.75)] + [box(-0.5, 0.15, 0.0, 0.5, 0.17, 1.3)]
    parts += [box(s * 0.5 - 0.02, -0.12, 0.0, s * 0.5 + 0.02, 0.15, 1.3) for s in (-1, 1)]
    if peg:
        parts.append(box(-0.02, -0.1, 0.538, 0.02, 0.12, 0.544))
    return Body.measure("shelf", np.concatenate(parts))


def book(tip=None):
    """27 by 33 by 6 cm, the pages 1 cm in from the boards but at the spine (-x)."""
    T = np.concatenate([box(-0.13, -0.16, 0, 0.13, 0.16, 0.01), box(-0.13, -0.16, 0.05, 0.13, 0.16, 0.06), box(-0.13, -0.16, 0.01, 0.12, 0.15, 0.05)])
    P = T.reshape(-1, 3) @ rot(tip or 0.0).T
    lo, hi = P.min(0), P.max(0)
    return Body.measure("book", (P - [*(lo[:2] + hi[:2]) / 2, lo[2]]).reshape(-1, 3, 3))


OF = [(f"b{i}", book(), book(booked.STOOD)) for i in range(5)]


def test_books_fill_a_case_from_end_to_end_with_their_spines_out():
    boards = lay.boards(shelf())
    low, tight = booked.lines(boards[0], OF, ["t", 0]), booked.lines(boards[1], OF, ["t", 1])
    assert booked.STOOD in {tip for _, tip, _ in low} and len(low) >= 5
    assert {tip for _, tip, _ in tight} == {None} and tight                   # 18 cm clear: they lie there
    for got in (low, tight):
        for _, _, (x, y, _z, yaw) in got:
            assert abs(x) < 0.5 and y - 0.13 > -0.16 and y + 0.13 <= 0.155      # proud of the front by a finger at most, never through the back
            assert -math.sin(math.radians(yaw)) * 1 < -0.99                    # the spine, -x as modelled, to the open side (-y)
    xs = sorted(p[0] for _, tip, p in low if tip)
    assert min(b - a for a, b in zip(xs, xs[1:])) >= 0.06                       # none through its neighbour
    assert all(a[0] != b[0] for a, b in zip(low, low[1:]))


def test_a_board_that_has_something_on_it_is_left_and_a_second_run_adds_nothing(monkeypatch):
    def tris(b):
        T = 70 * np.asarray({CASE: shelf().tris, "row": box(0.3, 0.0, 0.12, 1.2, 0.1, 0.4)}.get(b, book().tris), float)
        if b == "lamp":
            raise SystemExit("no model")
        return dict(tris=T, lo=T.reshape(-1, 3).min(0), hi=T.reshape(-1, 3).max(0))
    monkeypatch.setattr(booked, "BOOKS", ("a", "b", "c"))
    monkeypatch.setattr(booked, "cases", lambda: {CASE})

    def of(rows):
        return booked.filled("R", rows, lambda b, tip=None: (tris(b), shelf() if b == CASE else book(tip)), tris)
    at = dict(pos=[700.0, 0.0, 0.0], rot=[0.0, 0.0, 1.0], scale=1.0)
    case = dict(id="CASE", base=CASE, **at)
    row = dict(id="ROW", base="row", **at)        # books its maker made in one piece: its origin is far from the board they lie on
    full, less = of([case, dict(id="LAMP", base="lamp", **at)]), of([case, row])
    assert full and less and min(r["pos"][2] for r in less) > 70 * 0.5 > min(r["pos"][2] for r in full)
    assert not of([case, *full])


def test_a_sliver_under_the_next_board_stands_on_nothing():
    a, b = lay.boards(shelf())[0], lay.boards(shelf(peg=True))[0]
    j = a.shape[1] // 2
    assert (np.abs(b.h[8:-8, j] - b.z) < 0.02).all() and a.h.shape == b.h.shape


def test_a_book_of_the_list_is_there_once():
    assert len(set(booked.BOOKS)) == len(booked.BOOKS) > 20


def test_a_book_in_a_case_is_in_its_air_and_one_in_a_block_is_in_its_solid():
    from tools.places import interiors
    case, at = np.asarray(shelf().tris), np.array([0.0, 0.0, 0.0])
    stood = np.asarray(book(booked.STOOD).tris) * 0.8 + at + [0.0, 0.0, 0.13]
    assert interiors._in_air(stood, case)
    assert not interiors._in_air(stood, np.asarray(box(-0.5, -0.5, 0.0, 0.5, 0.5, 1.3)))
