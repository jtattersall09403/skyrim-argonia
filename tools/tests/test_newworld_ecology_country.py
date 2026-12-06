import json
from types import SimpleNamespace

from tools.newworld.ecology import country as C


def test_quartiles_and_calm():
    q = C.quartiles([0, 0, 1, 2, 3])
    assert q["median"] == 1 and q["q1"] == 0 and q["q3"] == 2 and q["zero_share"] == 0.4
    assert C.calm({"aggr": 0, "conf": 0, "ring": 1})        # a deer: its ring is a flight
    assert not C.calm({"aggr": 0, "conf": 2, "ring": 1})    # a wolf: warns, then attacks
    assert not C.calm({"aggr": 1, "conf": 0, "ring": 0})


def test_proof_judges_each_spot_and_the_median(tmp_path, monkeypatch):
    sky = tmp_path / "sky.json"
    sky.write_text(json.dumps({"life_within_spot": {"road": {"q1": 1, "median": 2, "q3": 3},
                                                    "country": {"q1": 0, "median": 1, "q3": 2}}}))
    spots = tmp_path / "spots.json"
    spots.write_text(json.dumps([{"kind": "road", "place": "a", "x": 1, "y": 2},
                                 {"kind": "country", "place": "a", "x": 3, "y": 4}]))
    monkeypatch.setattr(C, "SKYRIM_OUT", sky)
    monkeypatch.setattr(C, "SPOTS", spots)
    seen = []

    def run(n):
        def f(cmd):
            seen.append(cmd)
            return SimpleNamespace(returncode=0, stdout=f"x\nlife read: {n}\n", stderr="")
        return f
    assert C.proof(run=run(3)) == 0
    assert "--at-least" in seen[0] and seen[0][seen[0].index("--at-least") + 1] == "1"
    assert C.proof(run=run(0)) == 1                          # the road spot's median 0 is under Skyrim's 2
    country = [c for c in seen if "3,4" in c][-1]
    assert country[country.index("--at-least") + 1] == "1"     # a country spot can fail: at least one


def test_country_faults_under_skyrim(tmp_path, monkeypatch):
    sky = tmp_path / "sky.json"
    q = lambda mean, med, q3=None: {"mean": mean, "median": med, "q3": med if q3 is None else q3}
    sky.write_text(json.dumps({"critters": {"road": q(0.26, 0), "country": q(0.36, 0)},
                               "benign_within_spot": {"road": q(2, 2), "country": q(1.4, 1)},
                               "life_within_spot": {"road": q(3.5, 3, 5), "country": q(3.5, 2, 5)}}))
    monkeypatch.setattr(C, "SKYRIM_OUT", sky)
    monkeypatch.setattr(C, "arrivals", lambda places=None: {"a": (0, 0)})
    (tmp_path / "ecology").mkdir()
    (tmp_path / "ecology" / "actors.json").write_text("{}")
    ours = {"cells": {"road": 5, "country": 5}, "critters": {"road": q(0.5, 0), "country": q(0.1, 0)},
            "benign_within_spot": {"road": q(3, 3), "country": q(1, 0)}, "life_within_spot": {"road": q(9, 9), "country": q(4, 2)}}
    monkeypatch.setattr(C, "ours", lambda plugin, places: ours)
    f = C.country_faults(tmp_path)
    assert len(f) == 2 and "0.1 critter" in f[0] and "median 0 of benign" in f[1]
    ours["critters"]["road"] = q(0.79, 1)                   # over three times Skyrim's 0.26
    ours["life_within_spot"]["road"] = q(9, 9, 11)          # over twice Skyrim's upper quartile 5
    f = C.country_faults(tmp_path)
    assert any("a swarm" in x and "spawners a cell" in x for x in f) and any("upper quartile 11" in x for x in f)


def test_the_small_world_is_no_sample_of_the_walked_country():
    from tools.newworld import small
    from tools.newworld.ecology import country as C
    assert C.small_world(small.ROOT / "plugin")
    assert not C.small_world(small.REPO / "out" / "newworld" / "plugin")
    assert C.country_faults(small.ROOT / "plugin") == []


def test_a_torchbug_spot_is_one_life_as_skyrims_spot_is_one_spawner(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "benign_pts", lambda plugin: C.np.zeros((0, 2)))
    (tmp_path / "ecology" / "critters").mkdir(parents=True)
    rows = [{"kind": "torchbug", "why": "still", "x": 0, "y": 0}, {"kind": "torchbug", "why": "still", "x": 150, "y": 0},
            {"kind": "torchbug", "why": "hist", "x": 5000, "y": 0}, {"kind": "torchbug", "why": "hist", "x": 5100, "y": 50},
            {"kind": "mudskipper", "x": 10, "y": 0}, {"kind": "mudskipper", "x": 20, "y": 0}]
    (tmp_path / "ecology" / "critters" / "cy+000.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    assert len(C.life_pts(tmp_path)) == 4
