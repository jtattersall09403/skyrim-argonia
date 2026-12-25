"""A layout placed in a room in one go (tools/places/placing: relations, proposal, solver), on made-up rooms."""
import json

import numpy as np

from tools.tests.placing_kit import box, kit_eval, needs_kit, room

CODE = """
from tools.places.placing import scene, solver
from tools.places.placing.body import Body
from tools.places.placing.space import Space
L = json.loads(str(A['layout']))
pieces = {k[6:]: A[k] for k in A if k.startswith('piece:')}
sc = scene.synthetic(A['shell'], pieces, {'arrival': [0.0, -1.5, 0.0], **L.get('checks', {})})
sp = Space(sc)
bodies = {}
for t in L['things']:
    key = 'shape:' + t['id']
    bodies[t['id']] = Body.measure(t['id'], A[key]) if key in A else Body.box(t['id'], *t['extent'])
banned = {k: [(np.array(at), near, 'its proof failed there: a way is cut') for at, near in v]
          for k, v in L.get('banned', {}).items()}
res = solver.solve(sp, L['things'], bodies, banned=banned)
out = dict(search=res['search'], faces={f.label: f.to_json() for f in sp.survey.faces}, things=[
    dict(id=r['id'], result=r['result'], codes=[w.code for w in r['reasons']], text=[w.text for w in r['reasons']],
         at=None if r['pose'] is None else [round(float(v), 3) for v in r['pose'].at],
         yaw=None if r['pose'] is None else round(r['pose'].yaw % 360, 1),
         box=None if r['pose'] is None else [[round(float(v), 3) for v in q] for q in r['pose'].box()])
    for r in res['things']])
"""


def run(tmp_path, things, shell=None, pieces=None, shapes=None, checks=None, banned=None):
    arrays = {"shell": room(6.0, 5.0) if shell is None else shell,
              "layout": np.array(json.dumps({"things": things, "checks": checks or {}, "banned": banned or {}}))}
    arrays.update({"piece:" + k: v for k, v in (pieces or {}).items()})
    arrays.update({"shape:" + k: v for k, v in (shapes or {}).items()})
    res = kit_eval(tmp_path, CODE, **arrays)
    return res, {t["id"]: t for t in res["things"]}


def north(res, longer=2.0):
    """The label of the room's north wall face (it looks south)."""
    return max((k for k, f in res["faces"].items() if abs(f["looks"] - 180) < 1 and f["length"] > longer
                and f["a"][1] > 2.4), key=lambda k: res["faces"][k]["length"])


@needs_kit
def test_a_wall_thing_stands_flush_to_its_face_nearest_its_datum(tmp_path):
    res, by = run(tmp_path, [{"id": "chest", "extent": [1.0, 0.6, 0.5], "walls": {"n": 0}, "near": "arrival"},
                             {"id": "cup", "extent": [0.1, 0.1, 0.12], "on": "chest", "where": [0.25, 0.5]},
                             {"id": "stool", "extent": [0.4, 0.4, 0.45], "at": {"of": "chest", "side": "e"}}])
    assert [t["result"] for t in res["things"]] == ["PLACED"] * 3, res["things"]
    c = by["chest"]
    assert abs(c["box"][1][1] - 2.5) < 0.006 and abs(c["at"][0]) < 0.03 and abs(c["at"][2] - 0.003) < 0.002, c
    assert c["yaw"] == 0.0   # its front (-y) looks into the room
    assert abs(by["cup"]["at"][2] - 0.506) < 0.004 and abs(by["cup"]["at"][0] - (-0.25)) < 0.01, by["cup"]
    assert abs(by["stool"]["box"][0][0] - 0.5) < 0.01 and abs(by["stool"]["at"][1] - c["at"][1]) < 0.01, by["stool"]


@needs_kit
def test_a_plinth_under_the_wall_is_what_the_thing_meets(tmp_path):
    # the cellar's and the gaol's walls: a 0.6 m plinth 8 cm proud of the wall above it
    shell = np.concatenate([room(6.0, 5.0), box(-3.0, 2.42, 0.0, 3.0, 2.5, 0.6)])
    res, by = run(tmp_path, [{"id": "crate", "extent": [1.2, 0.8, 0.9], "walls": {"n": 0}, "near": "arrival"},
                             {"id": "web", "extent": [0.8, 0.05, 0.8], "hung": {"wall": "n", "height": 1.4},
                              "near": "arrival", "d": [1.6, 0]}], shell)
    assert by["crate"]["result"] == "PLACED" and abs(by["crate"]["box"][1][1] - 2.42) < 0.006, by["crate"]
    assert by["web"]["result"] == "PLACED" and abs(by["web"]["box"][1][1] - 2.5) < 0.006, by["web"]


@needs_kit
def test_what_hangs_has_whole_wall_behind_it(tmp_path):
    # a recess 0.3 m deep in the middle of the north wall, from a metre up: Thorn's hangings hung half over theirs
    shell = np.concatenate([room(6.0, 5.0), box(-3.0, 2.2, 0.0, -0.6, 2.5, 2.6), box(0.6, 2.2, 0.0, 3.0, 2.5, 2.6), box(-0.6, 2.2, 0.0, 0.6, 2.5, 1.0)])
    _, by = run(tmp_path, [{"id": "web", "extent": [1.0, 0.05, 0.8], "hung": {"wall": "n", "height": 1.2}, "near": "arrival", "d": [0.4, 0]}], shell)
    lo, hi = by["web"]["box"]
    assert by["web"]["result"] == "PLACED" and (lo[0] > 0.44 or hi[0] < -0.44) and abs(hi[1] - 2.2) < 0.006, by["web"]


@needs_kit
def test_a_pots_handle_touches_the_hook_made_for_it_and_no_other_thing(tmp_path):
    # Gideon's narrow homes: the frame stood 8 mm up on the hearth's stones, its hook met the handle, and seven pots were left out
    frame = np.concatenate([box(-0.5, -0.03, 0.0, -0.44, 0.03, 1.0), box(0.44, -0.03, 0.0, 0.5, 0.03, 1.0), box(-0.5, -0.03, 0.94, 0.5, 0.03, 1.0),
                            box(-0.02, -0.02, 0.6, 0.02, 0.02, 0.94)])
    pot = np.concatenate([box(-0.2, -0.2, 0.0, 0.2, 0.2, 0.25), box(-0.04, -0.01, 0.25, 0.04, 0.01, 0.35)])
    here = {"pose": [0.0, 0.0, 0.0, 0.0], "on": None, "air": False, "along": None}
    hung = {"id": "pot", "put_at": {"pose": [0.0, 0.0, 0.3, 0.0], "or": [], "on": "frame", "air": True, "along": None, "fire": True}}
    stand, crate = {"id": "frame", "put_at": here}, {"id": "crate", "put_at": {**here, "pose": [0.3, 0.0, 0.0, 0.0]}}
    shapes = {"frame": frame, "pot": pot, "crate": box(-0.15, -0.2, 0.0, 0.13, 0.2, 0.5)}
    _, by = run(tmp_path, [stand, hung], shapes={k: shapes[k] for k in ("frame", "pot")})
    assert by["pot"]["result"] == "PLACED" and abs(by["pot"]["at"][2] - 0.3) < 0.005, by["pot"]
    _, by = run(tmp_path, [crate, hung | {"put_at": {**hung["put_at"], "on": None}}], shapes={k: shapes[k] for k in ("crate", "pot")})
    assert by["pot"]["result"] != "PLACED" and "crate" in by["pot"]["text"][0], by["pot"]      # over a fire, and still through nothing else


@needs_kit
def test_a_bench_moves_along_its_wall_so_the_urn_set_at_it_has_room(tmp_path):
    # the gaol's fault: the bench stood clear alone, at the end of its wall, and was refused once an urn was
    # placed beside it; one solve places both
    shell = np.concatenate([room(6.0, 5.0), box(1.0, 1.5, 0.0, 3.0, 2.5, 2.6)])   # the north wall is 4 m, to x = 1
    things = [{"id": "bench", "extent": [2.0, 0.5, 0.5], "walls": {"n": 0}, "near": "check:corner"},
              {"id": "urn", "extent": [0.6, 0.6, 0.9], "walls": {"n": 0}, "at": {"of": "bench", "side": "e"}}]
    res, by = run(tmp_path, things, shell, checks={"corner": [0.6, 1.2, 0.0]})
    assert by["bench"]["result"] == by["urn"]["result"] == "PLACED", res["things"]
    assert by["urn"]["box"][1][0] <= 1.0 + 0.006 and by["bench"]["box"][1][0] <= 0.4 + 0.02, (by["bench"], by["urn"])
    alone, by1 = run(tmp_path, things[:1], shell, checks={"corner": [0.6, 1.2, 0.0]})
    assert by1["bench"]["box"][1][0] > 0.9, by1["bench"]   # alone it stands at the end, nearest its datum


@needs_kit
def test_a_later_group_sends_the_search_back_to_the_group_in_its_way(tmp_path):
    # the review's case: a table free to slide on a wall takes the one stretch a cupboard needs; both are placed
    shell = np.concatenate([room(6.0, 5.0), box(-3.0, 1.5, 0.0, -1.0, 2.5, 2.6), box(1.5, 1.5, 0.0, 3.0, 2.5, 2.6)])
    faces, _ = run(tmp_path, [], shell)
    w = north(faces)   # the 2.5 m of north wall between the two piers
    things = [{"id": "table", "extent": [1.2, 0.7, 0.75], "walls": {w: 0}, "near": "arrival"},
              {"id": "cupboard", "extent": [1.1, 0.5, 1.8], "walls": {w: 0}, "near": "arrival"}]
    res, by = run(tmp_path, things, shell)
    assert by["table"]["result"] == by["cupboard"]["result"] == "PLACED", res["things"]
    assert res["search"]["went_back"] >= 1 and not res["search"]["unresolved"], res["search"]
    xs = sorted([by["table"]["box"], by["cupboard"]["box"]], key=lambda b: b[0][0])
    assert xs[0][1][0] <= xs[1][0][0] + 0.004 and xs[0][0][0] >= -1.0 - 0.006 and xs[1][1][0] <= 1.5 + 0.006, xs


@needs_kit
def test_what_cannot_stand_is_told_with_its_measure_and_the_rest_is_placed(tmp_path):
    faces, _ = run(tmp_path, [])
    res, by = run(tmp_path, [{"id": "bed", "extent": [7.0, 1.4, 0.5], "walls": {north(faces): 0}},
                             {"id": "rug", "extent": [1.0, 1.0, 0.0], "from": {"of": "arrival", "d": [0, 1.5]}},
                             {"id": "loose", "extent": [0.3, 0.3, 0.3], "on": "bed", "optional": True},
                             {"id": "ghost", "extent": [0.3, 0.3, 0.3], "on": "nothing"},
                             {"id": "plate", "extent": [0.3, 0.3, 0.02], "on": "rug", "where": [3.0, 0.5]}])
    assert by["bed"]["codes"] == ["FACE_TOO_SHORT"] and "7.00 m" in by["bed"]["text"][0], by["bed"]
    assert by["rug"]["result"] == "PLACED" and by["loose"]["result"] == "OPTIONAL_OMITTED", res["things"]
    assert by["ghost"]["result"] == "INVALID_INPUT" and by["plate"]["result"] == "UNSUPPORTED", res["things"]


@needs_kit
def test_a_thing_is_placed_by_a_piece_that_already_stands_and_never_through_one(tmp_path):
    old_table = np.concatenate([box(-0.7, 0.2, 0.7, 0.7, 1.0, 0.75)] + [
        box(x, y, 0.0, x + 0.08, y + 0.08, 0.7) for x in (-0.7, 0.62) for y in (0.2, 0.92)])
    cupboard = box(-0.5, 1.9, 0.0, 0.5, 2.5, 1.8)
    res, by = run(tmp_path, [{"id": "bowl", "extent": [0.25, 0.25, 0.1], "on": "old table", "where": [0.5, 0.5]},
                             {"id": "stool", "extent": [0.4, 0.4, 0.45], "at": {"of": "old table", "side": "w"}},
                             {"id": "rack", "extent": [1.2, 0.4, 1.0], "walls": {"n": 0}, "near": "arrival"}],
                  pieces={"old table": old_table, "old cupboard": cupboard})
    assert [t["result"] for t in res["things"]] == ["PLACED"] * 3, res["things"]
    assert abs(by["bowl"]["at"][2] - 0.753) < 0.004 and by["stool"]["box"][1][0] <= -0.7 + 0.01, (by["bowl"], by["stool"])
    r = by["rack"]["box"]
    assert r[1][0] <= -0.5 + 0.006 or r[0][0] >= 0.5 - 0.006, r   # beside the old cupboard, never in it


@needs_kit
def test_a_place_the_proof_refused_is_not_taken_again(tmp_path):
    # the proof (the room's judge, the kit's walking check) refuses a thing where it stood; solved again, the thing
    # and what is set by it stand elsewhere on the same wall, and where no other place is, the proof's words are told
    things = [{"id": "chest", "extent": [1.0, 0.6, 0.5], "walls": {"n": 0}, "near": "arrival"},
              {"id": "stool", "extent": [0.4, 0.4, 0.45], "at": {"of": "chest", "side": "e"}}]
    _, first = run(tmp_path, things)
    at = first["chest"]["at"]
    _, by = run(tmp_path, things, banned={"chest": [(at, 0.5)]})
    assert by["chest"]["result"] == "PLACED" and 0.5 < abs(by["chest"]["at"][0] - at[0]) < 0.62, by["chest"]
    assert abs(by["chest"]["box"][1][1] - 2.5) < 0.006   # still flush to its wall
    assert abs(by["stool"]["box"][0][0] - by["chest"]["box"][1][0]) < 0.01, by["stool"]
    _, by = run(tmp_path, things, banned={"chest": [(at, 9.0)]})
    assert by["chest"]["result"] == "UNSATISFIED" and "its proof failed there: a way is cut" in by["chest"]["text"][-1]
