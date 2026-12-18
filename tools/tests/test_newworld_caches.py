"""The landmark rewards' rules (tools/newworld/caches.py; docs/design/landmark-rewards.md)."""
from tools.newworld import caches, idspace

K = "King of the Murkmire.esp:"


def row(**kw):
    r = dict(id="cache.t", landmark=next(iter({f["id"] for f in caches.jsonl(caches.FORMS)})), band="D2",
             container=K + "TreasStrongBoxMurkmire", lock=None, gold=60, items=[["Skyrim.esm:GemGarnet", 1]], kind="container",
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
    assert any("never respawn" in f for f in caches.row_faults([row(container=K + "BasketEmpty")], v))   # its goods come back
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


def vrow(i, **kw):
    r = dict(id=f"c{i}", band="D2", region="r", reward="gear", idea=f"idea {i}", stage="cleft", tell=f"word{i} a b c",
             items=[[f"Skyrim.esm:Thing{i}", 1]])
    r.update(kw)
    return r


def test_the_committed_finds_repeat_nothing():
    rows = caches.jsonl(caches.ROWS)
    kinds = {k: k for r in rows for k, _ in r.get("items", []) + r.get("loose", [])}
    kinds.update({u["frm"]: u["frm"] for r in rows for u in r.get("uniques", [])})
    assert caches.variety_faults(rows, kinds) == []
    assert {"D1", "D5"} <= {r["band"] for r in rows}


def test_a_repeat_of_any_kind_is_named():
    k = {f"Skyrim.esm:Thing{i}": "gem" for i in range(4)}
    k["Skyrim.esm:Ring"] = "jewellery"
    two = [vrow(0), vrow(1, items=[["Skyrim.esm:Ring", 1]], stage="cairn")]
    assert caches.variety_faults(two, k) == []
    f = caches.variety_faults([vrow(0), vrow(1, items=[["Skyrim.esm:Thing0", 1]], stage="cairn")], k)
    assert any(x.startswith("good ") for x in f)
    assert any(x.startswith("kinds 'gem'") for x in caches.variety_faults([vrow(0), vrow(1, stage="cairn")], k))
    assert any(x.startswith("staging ") for x in caches.variety_faults([vrow(0), vrow(1, items=[["Skyrim.esm:Ring", 1]])], k))
    assert any(x.startswith("gold ") for x in caches.variety_faults(
        [vrow(0, gold=99), vrow(1, items=[["Skyrim.esm:Ring", 1]], stage="cairn", gold=99)], k))
    assert any(x.startswith("idea ") for x in caches.variety_faults(
        [vrow(0), vrow(1, items=[["Skyrim.esm:Ring", 1]], stage="cairn", idea="idea 0")], k))
    assert any(x.startswith("opening ") for x in caches.variety_faults(
        [vrow(0), vrow(1, items=[["Skyrim.esm:Ring", 1]], stage="cairn", tell="word0 a b d")], k))


def test_boxes_may_be_most_finds_but_too_much_gold_is_named():
    k = {f"Skyrim.esm:Thing{i}": f"k{i}" for i in range(12)}
    rows = [vrow(i, stage=f"s{i}", container=K + "TreasStrongBoxMurkmire", name=f"box {i}") for i in range(12)]
    assert caches.variety_faults(rows, k) == []
    rows = [vrow(i, stage=f"s{i}", gold=100 + i) for i in range(12)]
    assert any(x.startswith("gold in 12 of 12") for x in caches.variety_faults(rows, k))


def test_each_band_has_a_floor_from_the_fixed_scale():
    assert [caches.floor(b) for b in ("D1", "D2", "D3", "D4", "D5")] == [50, 80, 250, 700, 1600]


def test_a_find_under_its_floor_or_whose_only_gift_is_staging_is_named():
    info = {"Skyrim.esm:GemGarnet": {"value": 100, "kind": "gem"}, "Skyrim.esm:Wine": {"value": 7, "kind": "food"},
            "Skyrim.esm:SkillBlock1": {"value": 50, "kind": "skill-book"}}
    good = vrow(0, items=[["Skyrim.esm:GemGarnet", 1]])
    assert caches.useful_faults([good], info) == []
    bed = vrow(1, items=[["Skyrim.esm:Wine", 1]], reward="rest")                 # a bed and a bottle of wine
    shrine = vrow(2, items=[], shrine="Skyrim.esm:ShrineOfZenithar", reward="blessing")
    patch = vrow(3, items=[], plant={"base": "Skyrim.esm:TreeFloraNirnroot01", "n": 4}, reward="harvest")
    note = vrow(4, items=[["uniq:n", 1]], uniques=[{"id": "n", "frm": "x", "name": "N", "value": 0, "text": "go"}])
    f = caches.useful_faults([bed, shrine, patch, note], info)
    assert len(f) == 4 and all("under band D2's floor 80" in x for x in f)
    assert caches.useful_faults([vrow(5, band="D3", items=[["Skyrim.esm:SkillBlock1", 1]])], info) == []
    assert caches.useful_faults([dict(note, opens="c0"), good], info) == []      # a note that leads to a real reward
    assert caches.useful_faults([vrow(6, items=[["Skyrim.esm:Wine", 1]], gold=80)], info) == []


def test_every_committed_find_is_worth_its_floor():
    import pytest
    rows = caches.jsonl(caches.ROWS)
    try:
        info = caches.item_info(rows)
    except (FileNotFoundError, OSError):
        pytest.skip("the game's plugins are not on this machine")
    assert caches.useful_faults(rows, info) == []


def test_a_spot_is_a_landmark_of_its_own():
    rows = [dict(id="cache.spot.x", landmark="spot.x", spot={"x": 1.0, "y": 2.0, "r": 15, "what": "islet", "why": "w"})]
    lm = caches.landmarks(rows)
    assert lm["spot.x"]["x"] == 1.0 and lm["spot.x"]["kind"] == "islet"


def test_the_readback_reads_a_find_laid_on_its_spot_which_has_no_container(tmp_path, monkeypatch):
    import json
    import struct
    from tools.argonia_world import esm
    from tools.newworld import caches as C
    d = tmp_path / "refs/caches"
    d.mkdir(parents=True)
    (d / "bases.json").write_text(json.dumps({"bases": [{"ref": "new:find1", "item": {"edid": "ANW_Find_1", "name": "Old Blade"}}]}))
    (d / "cy+000.jsonl").write_text(json.dumps({"fid": "F00001", "cache": "row1", "cls": "find", "base": "new:find1",
                                                "x": 1.0, "y": 2.0, "z": 3.0}) + "\n")
    (tmp_path / "ArgoniaNewWorld.esm").write_bytes(b"")
    monkeypatch.setattr(C, "ROWS", tmp_path / "rows.jsonl")
    (tmp_path / "rows.jsonl").write_text("")

    class R:
        def __init__(self, sig, fid, edid=None, subs=None):
            self.sig, self.formid, self.edid, self.subs = sig, fid, edid, subs or {}

        def zstr(self, k):
            return self.subs.get(k)

        def sub(self, k):
            return self.subs.get(k)

        def all(self, k):
            return []

    def stream(_p, _sigs, laid=0x000777):
        base = 0x000777
        class P:
            def records(self):
                yield R("WEAP", base, "ANW_Find_1", {"FULL": "Old Blade"})
                yield R("REFR", 0xF00001, None, {"DATA": struct.pack("<6f", 1, 2, 3, 0, 0, 0), "NAME": struct.pack("<I", laid)})
        return P()
    monkeypatch.setattr(esm.Plugin, "stream", staticmethod(stream))
    assert C.readback(tmp_path) == 0
    monkeypatch.setattr(esm.Plugin, "stream", staticmethod(lambda p, s: stream(p, s, 0x000778)))
    assert C.readback(tmp_path) == 1          # the find laid is another thing's reference
