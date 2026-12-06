"""A place's torchbugs: every living Hist and sap pool has a torchbug spawner near, past findings owed."""
import json

from tools.places.draft import sap, torchbugs

BASES = {"K:hist": {"edid": "ArgoniaTreeHist01", "bounds": [[-200, -200, 0], [200, 200, 900]]}}


def ext(*more):
    return [{"id": "p.T1", "base": "K:hist", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0},
            {"id": "p.sap.T1", "base": sap.POOL, "pos": [0.0, 0.0, -4.0], "rot": [0, 0, 0], "scale": 2.2}, *more]


def test_a_hist_and_its_pool_without_torchbugs_are_found_and_one_near_cures_both():
    found = torchbugs.findings(ext(), BASES)
    assert any("p.T1: a Hist" in f for f in found) and any("p.sap.T1: a sap pool" in f for f in found)
    bug = {"id": "p.bug", "base": torchbugs.SPAWNER, "pos": [400.0, 0.0, 0.0]}
    assert len(torchbugs.findings(ext(bug), BASES)) == 2              # a lone spawner is no group
    assert torchbugs.findings(ext(bug, dict(bug, id="p.bug2", pos=[450.0, 100.0, 0.0])), BASES) == []
    far = dict(bug, pos=[torchbugs.REACH + 600, 0.0, 0.0])
    assert len(torchbugs.findings(ext(far), BASES)) == 2


def test_only_an_owed_finding_with_a_reason_passes(tmp_path):
    found = torchbugs.findings(ext(), BASES)
    (tmp_path / torchbugs.OWED).write_text(json.dumps({"owed": [{"finding": found[0], "why": "roots fill the ring"}, found[1]]}))
    got = torchbugs.faults(ext(), BASES, tmp_path)
    assert len(got) == len(found) - 1 and "no reason" in got[0]          # the bare owed row still fails
    assert torchbugs.faults(ext(), BASES, tmp_path / "none") == found
