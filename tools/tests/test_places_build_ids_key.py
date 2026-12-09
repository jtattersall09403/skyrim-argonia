"""A plan stands only on the form ids it was made with: a key renumbered off another lane's makes the place planned
again (2026-12-09: the shared test reused Helstrom's plan of the old ids and the write failed, two records with one
FormKey 016347, after the map alone had changed)."""
import json
from pathlib import Path

from tools.places import build as B
from tools.places import formids as F

REPO = Path(__file__).resolve().parents[2]


def place(tmp_path):
    pdir, shard = tmp_path / "places/p", tmp_path / "out/shards/p"
    pdir.mkdir(parents=True)
    shard.mkdir(parents=True)
    F.write(pdir, {"ref:p.A": 0x16346, "ref:p.B": 0x16347, "door:Hut": 0x16346})
    plan = {"refs": [{"id": "p.A", "fk": B.key_of(B.PLUGIN, 0x16346)}, {"id": "p.B", "fk": B.key_of(B.PLUGIN, 0x16347)}]}
    (shard / "plan.json").write_text(json.dumps(plan))
    return pdir, shard


def test_a_plan_kept_with_its_ids_stands_until_one_is_renumbered(tmp_path):
    pdir, shard = place(tmp_path)
    (shard / B.IDS_FILE).write_text(B.ids_digest(pdir))
    assert B.ids_stand(pdir, shard)
    F.renumber(pdir, ["ref:p.B"])
    assert not B.ids_stand(pdir, shard)          # planned again: the write never meets the old id


def test_a_plan_made_before_its_ids_were_kept_is_held_to_them_ref_by_ref(tmp_path):
    pdir, shard = place(tmp_path)
    assert B.ids_stand(pdir, shard) and (shard / B.IDS_FILE).read_text() == B.ids_digest(pdir)   # adopted
    (shard / B.IDS_FILE).unlink()
    F.renumber(pdir, ["ref:p.B"])
    assert not B.ids_stand(pdir, shard) and not (shard / B.IDS_FILE).exists()


def test_the_build_the_refresh_and_a_shared_plan_each_ask_whether_the_ids_stand():
    src = (REPO / "tools/places/build.py").read_text()
    main = src[src.index("def main("):]
    assert main.index("not ids_stand(pdir, shard)") < main.index('log(f"build {pid}: unchanged")')
    assert "(shard / IDS_FILE).write_text(ids_digest(pdir))" in main
    share = src[src.index("def shared_shard("):src.index("def kept_problems(")]
    assert "ids_stand(pdir, src)" in share
    assert "B.ids_stand(" in (REPO / "tools/places/refresh.py").read_text()


def test_a_place_refreshed_and_untouched_stands_for_the_places_step(tmp_path, monkeypatch):
    """49494f93e: the refresh planned and checked every place, then the places step read each as "its check does not
    stand for its inputs": current() looked for the form ids under the repo root, not the place's folder."""
    from tools.places import handover
    from tools.places import refresh as R
    root, out = tmp_path, tmp_path / "out/places"
    pdir, shard = root / "newworld/places/p", out / "shards/p"
    shard.mkdir(parents=True)
    pdir.mkdir(parents=True)
    F.write(pdir, {"ref:p.A": 0x16346})
    (shard / "plan.json").write_text(json.dumps({"refs": [{"id": "p.A", "fk": B.key_of(B.PLUGIN, 0x16346)}]}))
    (shard / B.IDS_FILE).write_text(B.ids_digest(pdir))     # as the build leaves it
    monkeypatch.setattr(R, "check_of", lambda o, pid: {"esp_sha256": "e"})
    monkeypatch.setattr(R, "exact", lambda o, pid, sha: True)
    monkeypatch.setattr(handover, "current_check", lambda r, o, pid: ({}, True, "current"))
    assert R.current(root, out, "p", "e") == (True, "current")
    F.renumber(pdir, ["ref:p.A"])
    assert R.current(root, out, "p", "e")[0] is False
