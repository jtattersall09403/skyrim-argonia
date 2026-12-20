"""What an author asks of a room (tools/places/placing/queries.py), on made-up rooms: a run said free is a run the
solver stands the thing on."""
import numpy as np

from tools.tests.placing_kit import box, kit_eval, needs_kit, room

CODE = """
from tools.places.placing import queries, scene, solver
from tools.places.placing.body import Body
from tools.places.placing.space import Space
pieces = {k[6:]: A[k] for k in A if k.startswith('piece:')}
sp = Space(scene.synthetic(A['shell'], pieces, {'arrival': [0.0, -1.5, 0.0]}))
pl = queries.plan(sp)
chest = Body.box('chest', 1.0, 0.6, 0.5)
fits = queries.fit(sp, chest, None, ['n'])
long = queries.fit(sp, Body.box('long', 4.4, 0.6, 0.5), None, ['n'])
res = solver.solve(sp, [{'id': 'chest', 'walls': {'n': 0}, 'near': 'arrival', 'd': [2.4, 0]}], {'chest': chest})
out = dict(plan=pl, fits=fits, long=long, box=[[float(v) for v in q] for q in res['things'][0]['pose'].box()])
"""


@needs_kit
def test_the_plan_says_each_wall_and_the_run_of_it_that_is_free(tmp_path):
    # a 6 x 5 m room with a cupboard standing against the middle of its north wall
    res = kit_eval(tmp_path, CODE, **{"shell": room(6.0, 5.0), "piece:cupboard": box(-0.5, 1.9, 0.0, 0.5, 2.5, 1.8)})
    pl = res["plan"]
    north = [f for f in pl["faces"] if f["side"] == "n" and f["length"] > 5.5]
    assert len(north) == 1 and abs(north[0]["length"] - 6.0) < 0.1, pl["faces"]
    free = north[0]["free"]
    # the wall is free either side of the cupboard and never behind it
    assert len(free) == 2 and abs(free[0][1] - free[1][0]) > 0.95, free
    assert abs(north[0]["free_m"] - 5.0) < 0.25, north[0]
    assert [w for w in pl["walls"] if w["side"] == "n"][0]["faces"] == [north[0]["face"]]
    assert "arrival" in pl["points"] and pl["standing"][0]["what"] == "cupboard"
    assert abs(pl["standing"][0]["tops"][-1]["z"] - 1.8) < 0.02


@needs_kit
def test_where_a_thing_is_said_to_fit_the_solver_stands_it(tmp_path):
    res = kit_eval(tmp_path, CODE, **{"shell": room(6.0, 5.0), "piece:cupboard": box(-0.5, 1.9, 0.0, 0.5, 2.5, 1.8)})
    runs = res["fits"][0]["runs"]
    assert len(runs) == 2 and all(b - a >= 1.0 for a, b in runs), runs
    assert res["long"][0]["runs"] == [] and res["long"][0]["longest"] == 0.0   # 4.4 m has no 4.4 m free
    lo, hi = res["box"]
    assert hi[0] <= -0.5 + 0.01 or lo[0] >= 0.5 - 0.01, res["box"]   # the solver's chest stands in a run said free
    assert np.isclose(hi[1], 2.5, atol=0.006)
