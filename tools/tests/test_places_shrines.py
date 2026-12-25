"""A place's shrines (tools/places/build.py plan_shrines): each carries the place's one blessing under records of its own."""
from pathlib import Path

from tools.places import build


class Ids:
    path = Path("/x/t/formids.json")

    def __init__(self):
        self.n = 0

    def __call__(self, key):
        self.n += 1
        return f"P:{self.n:X}"


def test_two_shrines_carry_the_blessing_under_their_own_editor_ids(monkeypatch):
    monkeypatch.setattr(build, "jsonl", lambda _p: [{"place_id": "t", "give_kind_id": "shrine-blessing",
                                                     "detail": "a blessing of the Hist (Resist Disease for eight hours)"}])
    refs = [{"id": "t.hist", "fk": "P:100", "base": "X.esm:000001"}, {"id": "t.bowl", "fk": "P:101", "base": "X.esm:000002"}]
    P = {"place": {"place_id": "t", "stations": {"found": {"shrine": ["t.hist", "t.bowl"]}}}}
    out = build.plan_shrines(P, {"by_id": {r["id"]: r for r in refs}}, Ids())
    assert len(out) == 2
    edids = [m["edid"] for s in out for m in s["mgefs"]] + [s["spell"]["edid"] for s in out]
    assert len(edids) == len(set(edids)), edids


def test_a_temple_of_the_nine_keeps_skyrims_own_shrine():
    from tools.places import check
    ctx = {"dump": {}}
    assert check.shrine_problems(ctx, {"refs": {1: {"base": "Skyrim.esm:0D9881", "base_edid": "ShrineofDibella"}}}) == []
    assert check.shrine_problems(ctx, {"refs": {1: {"base": "Skyrim.esm:0D9881", "base_edid": "BannerCompany"}}})
