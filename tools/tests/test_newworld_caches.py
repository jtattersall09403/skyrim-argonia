"""The landmark rewards' rules (tools/newworld/caches.py; docs/design/landmark-rewards.md)."""
from tools.newworld import caches, idspace

K = "King of the Murkmire.esp:"


def row(**kw):
    r = dict(id="cache.t", landmark=next(iter({f["id"] for f in caches.jsonl(caches.FORMS)})), band="D2",
             container=K + "BasketEmpty", lock=None, gold=60, items=[["Skyrim.esm:GemGarnet", 1]], kind="container",
             stage="cleft", tell="the tower has a basket")
    r.update(kw)
    return r


def test_the_committed_rows_name_each_landmark_once_with_a_marsh_container():
    rows = caches.jsonl(caches.ROWS)
    assert len(rows) == len({r["landmark"] for r in rows}) >= 50
    values = {k: 0 for r in rows for k, _ in r.get("items", []) + r.get("loose", [])}
    values.update({u["frm"]: 0 for r in rows for u in r.get("uniques", [])})
    assert caches.row_faults(rows, values) == []


def test_a_reward_over_its_tier_or_nordic_or_in_a_skyrim_chest_is_named():
    v = {"Skyrim.esm:GemGarnet": 100, "Skyrim.esm:GemSapphire": 400, "Skyrim.esm:NordHeroSword": 50}
    assert caches.row_faults([row()], v) == []
    assert any("over T2" in f for f in caches.row_faults([row(items=[["Skyrim.esm:GemSapphire", 1]])], v))
    assert any("Nordic" in f for f in caches.row_faults([row(items=[["Skyrim.esm:NordHeroSword", 1]])], v))
    assert any("not one of the marsh's" in f for f in caches.row_faults([row(container="Skyrim.esm:TreasBanditChest")], v))
    assert any("gold" in f for f in caches.row_faults([row(gold=500)], v))
    assert any("lock" in f for f in caches.row_faults([row(lock="Expert")], v))


def test_form_ids_lie_in_the_caches_range_and_never_twice():
    taken: set = set()
    ids = [int(caches.fid_of(f"cache.{i}", taken), 16) for i in range(500)]
    lo, hi = idspace.SPAN["caches"]
    assert len(set(ids)) == 500 and all(lo <= i <= hi for i in ids)


def test_a_unique_counts_at_its_own_worth_and_a_line_to_tell_is_owed():
    u = [{"id": "x", "frm": "Skyrim.esm:GemGarnet", "name": "X", "value": 900}]
    v = {"Skyrim.esm:GemGarnet": 100}
    assert any("over T2" in f for f in caches.row_faults([row(loose=[["uniq:x", 1]], uniques=u)], v))
    assert any("tell" in f for f in caches.row_faults([row(tell="")], v))


def test_one_staging_for_most_finds_is_named():
    rows = [row(id=f"c{i}", landmark=f, stage="cleft") for i, f in enumerate(sorted({f["id"] for f in caches.jsonl(caches.FORMS)})[:10])]
    assert any("staging cleft" in f for f in caches.row_faults(rows, {"Skyrim.esm:GemGarnet": 100}))
