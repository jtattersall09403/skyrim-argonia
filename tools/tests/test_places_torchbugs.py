"""A place's torchbugs: every living Hist and sap pool has a swarm of torchbug spawners near, every other torchbug spot
is a swarm too, past findings owed."""
import json

from tools.places.draft import sap, torchbugs

BASES = {"K:hist": {"edid": "ArgoniaTreeHist01", "bounds": [[-200, -200, 0], [200, 200, 900]]}}


def ext(*more):
    return [{"id": "p.T1", "base": "K:hist", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0},
            {"id": "p.sap.T1", "base": sap.POOL, "pos": [0.0, 0.0, -4.0], "rot": [0, 0, 0], "scale": 2.2}, *more]


def test_a_hist_and_its_pool_need_a_swarm_and_every_spot_is_one():
    found = torchbugs.findings(ext(), BASES)
    assert any("p.T1: a Hist" in f for f in found) and any("p.sap.T1: a sap pool" in f for f in found)
    bug = {"id": "p.bug", "base": torchbugs.SPAWNER, "pos": [400.0, 0.0, 0.0]}
    pair = [bug, dict(bug, id="p.bug2", pos=[450.0, 100.0, 0.0])]
    got = torchbugs.findings(ext(*pair), BASES)                           # a couple of spawners is no swarm
    assert sum("a Hist" in f or "a sap pool" in f for f in got) == 2 and sum("torchbug spot" in f for f in got) == 2
    swarm = [dict(bug, id=f"p.bug{i}", pos=[400.0 + 60 * i, 40.0 * (i % 2), 0.0]) for i in range(torchbugs.HIST_SWARM)]
    assert torchbugs.findings(ext(*swarm), BASES) == []
    far = [dict(b, pos=[torchbugs.REACH + 600 + b["pos"][0], b["pos"][1], 0.0]) for b in swarm[:torchbugs.SWARM]]
    got = torchbugs.findings(ext(*far), BASES)                            # a spot away from the Hist: a swarm of its own
    assert len(got) == 2 and not any("torchbug spot" in f for f in got)
    assert any("torchbug spot" in f for f in torchbugs.findings(ext(*far[:2]), BASES))


def test_only_an_owed_finding_with_a_reason_passes(tmp_path):
    found = torchbugs.findings(ext(), BASES)
    (tmp_path / torchbugs.OWED).write_text(json.dumps({"owed": [{"finding": found[0], "why": "roots fill the ring"}, found[1]]}))
    got = torchbugs.faults(ext(), BASES, tmp_path)
    assert len(got) == len(found) - 1 and "no reason" in got[0]          # the bare owed row still fails
    assert torchbugs.faults(ext(), BASES, tmp_path / "none") == found


def test_an_owed_row_holds_its_subject_when_the_rule_is_reworded(tmp_path):
    found = torchbugs.findings(ext(), BASES)
    old = torchbugs.subject(found[0]) + ": a Hist with no torchbugs within 12 m"
    (tmp_path / torchbugs.OWED).write_text(json.dumps({"owed": [{"finding": old, "why": "roots fill the ring"}]}))
    assert found[0] not in torchbugs.faults(ext(), BASES, tmp_path)
