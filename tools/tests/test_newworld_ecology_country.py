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
    sky.write_text(json.dumps({"benign_within_spot": {"road": {"q1": 1, "median": 2, "q3": 3},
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
            return SimpleNamespace(returncode=0, stdout=f"x\nbenign read: {n}\n", stderr="")
        return f
    assert C.proof(run=run(3)) == 0
    assert "--at-least" in seen[0] and seen[0][seen[0].index("--at-least") + 1] == "1"
    assert C.proof(run=run(0)) == 1                          # the road spot's median 0 is under Skyrim's 2
