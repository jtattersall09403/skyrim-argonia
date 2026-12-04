import math

from tools.ingame import aerial as A

# a state line as the hand plugin wrote it at the proving ground (ingame-check, 2026-12-04), trimmed
RECORDED = {"wait": "settled", "taken": "2026-12-04T12:00:15.1055037Z",
            "state": {"pos": [-41869.2, 221309.9, 231.4], "facing": {"x": 3.0, "z": 90.0}, "hour": 12.67,
                      "first_person": True, "settled": True, "worldspace": "ArgoniaBlackMarsh 0A000800",
                      "weather": "ANW_W_LakeUlaish_Cloudy 0A080B61"}}
TABLE = {"ANW_W_LakeUlaish_Fair": 0x3080B60, "ANW_W_LakeUlaish_Cloudy": 0x3080B61}


def test_the_view_is_oblique_from_the_side_and_aimed_at_the_middle():
    pts = [[x, y, 100.0] for x in range(0, 4001, 500) for y in range(0, 2001, 500)] + [[90000.0, 0.0, 0.0]]
    v = A.view(pts, "se")
    assert v["pitch"] == A.PITCH and v["heading"] == 315.0           # from the south-east, looking north-west, down
    assert abs(v["mid"][0] - 2000) < 500 and abs(v["mid"][1] - 1000) < 100   # the lone far piece does not pull it
    f, m = v["feet"], v["mid"]
    assert f[0] > m[0] and f[1] < m[1] and f[2] > m[2]
    eye = [f[0], f[1], f[2] + A.EYE]
    slant = math.dist(eye, m)
    assert slant * math.tan(math.radians(A.FOV / 2)) >= v["radius"]   # the footprint fits the view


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
    assert sum("|tm" in ln or ln.endswith("-Console tm") for ln in out) == 2
    assert any("aerial-jal-veesa -Console fw" in ln and "-Wait" in ln for ln in out)
