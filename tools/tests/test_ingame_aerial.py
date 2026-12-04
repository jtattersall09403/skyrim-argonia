import json
import math

from tools.ingame import aerial as A

# a state line as the hand plugin wrote it at the proving ground (ingame-check, 2026-12-04), trimmed
RECORDED = {"wait": "settled", "taken": "2026-12-04T12:00:15.1055037Z",
            "state": {"pos": [-41869.2, 221309.9, 231.4], "facing": {"x": 3.0, "z": 90.0}, "hour": 12.67,
                      "first_person": True, "settled": True, "worldspace": "ArgoniaBlackMarsh 0A000800",
                      "weather": "ANW_W_LakeUlaish_Cloudy 0A080B61"}}
TABLE = {"ANW_W_LakeUlaish_Fair": 0x3080B60, "ANW_W_LakeUlaish_Cloudy": 0x3080B61}


def _b(x, y, z=100.0, kind="building"):
    return {"pos": [x, y, z], "kind": kind}


def test_the_view_is_aimed_at_the_buildings_from_the_way_in_and_kept_near():
    refs = [_b(x, y) for x in range(0, 2001, 500) for y in range(0, 1001, 500)] + [_b(90000, 0)] + \
           [_b(-30000, 0, kind="tree")]
    vs = A.views(refs, {"x": 1000.0, "y": -20000.0})           # the way in is to the south
    assert len(vs) == 1
    v = vs[0]
    assert abs(v["mid"][0] - 1000) < 1 and abs(v["mid"][1] - 500) < 1    # the far building and the tree do not pull it
    f, m = v["feet"], v["mid"]
    assert f[1] < m[1] and abs(f[0] - m[0]) < 1 and v["heading"] % 360 == 0 and 30 <= v["pitch"] <= 40
    assert math.hypot(f[0] - m[0], f[1] - m[1]) <= A.MAX_BACK
    assert f[2] + A.EYE <= 100 + A.ROOF + A.MAX_OVER_ROOFS + 1


def test_a_city_too_wide_for_a_frame_is_two_or_three_parts_never_higher():
    refs = [_b(x, y) for x in range(0, 30001, 1000) for y in range(0, 3001, 1000)]
    vs = A.views(refs, None, "s")
    assert 2 <= len(vs) <= A.MAX_PARTS
    for v in vs:
        f, m = v["feet"], v["mid"]
        assert math.hypot(f[0] - m[0], f[1] - m[1]) <= A.MAX_BACK + 1
        assert f[2] + A.EYE <= 100 + A.ROOF + A.MAX_OVER_ROOFS + 1


def test_a_small_camp_is_seen_from_over_its_trees():
    v = A.views([_b(0, 0), _b(300, 0), _b(0, 300)], None, "se")[0]
    assert v["feet"][2] + A.EYE - v["mid"][2] >= 1900


def test_the_fair_weather_of_the_family_shown_with_the_games_load_index():
    assert A.fair(RECORDED["state"]["weather"], TABLE) == "0A080B60"
    assert A.fair("ANW_W_LakeUlaish_Rain_B 0A0802A3", TABLE) == "0A080B60"
    assert A.fair("SkyrimClear 0000081A", TABLE) is None


def test_a_still_is_refused_when_the_player_fell_the_weather_or_hour_is_wrong():
    v = {"feet": RECORDED["state"]["pos"]}
    assert A.refusal(RECORDED, v, "0A080B61") is None
    assert "fair" in A.refusal(RECORDED, v, "0A080B60")
    fell = {"state": {**RECORDED["state"], "pos": [-41869.2, 221309.9, -2000.0]}}
    assert "collision" in A.refusal(fell, v, None)
    assert "settle" in A.refusal({"state": {**RECORDED["state"], "settled": False}}, v, None)


def test_dry_run_turns_collision_back_on_and_shows_the_hud(capsys):
    A.take(["jal-veesa"], dry=True)
    out = capsys.readouterr().out.splitlines()
    assert "aerial-tcl -Console tcl" in out[0] and "aerial-tcl-off -Console tcl" in out[-1]
    n = sum("|tm" in ln or ln.endswith("-Console tm") for ln in out)
    assert n >= 2 and n % 2 == 0     # each hide put back
    assert any("aerial-jal-veesa -Console fw" in ln and "-Wait" in ln for ln in out)


def test_the_guess_rises_over_a_tree_in_the_line_of_sight():
    refs = [_b(0, 0), _b(300, 0), _b(0, 300)]
    v = A.views(refs, None, "s")[0]
    f, m = v["feet"], v["mid"]
    tree = {"pos": [m[0], (f[1] + m[1]) / 2, m[2]], "kind": "tree", "scale": 1.0}
    w = A.clear_of_trees(v, refs + [tree])
    eye_z = w["feet"][2] + A.EYE
    assert w["feet"][:2] == f[:2] and eye_z / 2 + m[2] / 2 >= m[2] + A.TREE_H     # over the tree half way along
    assert A.clear_of_trees(v, refs) == v or A.clear_of_trees(v, refs)["feet"] == f      # no tree: unmoved


def test_a_pose_is_taken_as_given_and_kept_for_later(tmp_path):
    v = A.pose_view("100,200,3000,45,35")
    assert v["feet"] == [100.0, 200.0, 3000.0 - A.EYE] and v["heading"] == 45 and A.as_pose(v) == [100.0, 200.0, 3000.0, 45, 35]
    path = tmp_path / "aerials.json"
    path.write_text('{"helstrom": {"sha256": "x"}}')
    A.save_pose("helstrom-2", A.as_pose(v), path)
    A.save_pose("helstrom", [1, 2, 3, 4, 5], path)
    assert A.saved_poses(path) == {"helstrom-2": [100.0, 200.0, 3000.0, 45, 35], "helstrom": [1, 2, 3, 4, 5]}
    assert json.loads(path.read_text())["helstrom"]["sha256"] == "x"
