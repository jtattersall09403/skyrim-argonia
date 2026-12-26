"""A kit taken in again may give a static's key another model: nothing that drew the old one is taken for current."""
import json

from tools.places import draft_bundle
from tools.places.look import daemon, scene

KEY = "ArgoniaOwn.esp:0E0515"


def _place(tmp_path, model):
    (tmp_path / "town/spaces/Room").mkdir(parents=True, exist_ok=True)
    (tmp_path / "town/spaces/Room/refs.jsonl").write_text(json.dumps({"id": "town.A", "base": KEY}) + "\n")
    f = tmp_path / "kit_statics.json"
    f.write_text(json.dumps({KEY: {"model": model}, "ArgoniaOwn.esp:0E0999": {"model": "other.nif"}}))
    return draft_bundle.kit_models(tmp_path / "town", f)


def test_a_places_bundle_key_holds_the_models_its_own_rows_use(tmp_path):
    a, b = _place(tmp_path, "Bunk21.nif"), _place(tmp_path, "WallWatch20.nif")
    assert a != b and "other.nif" not in b
    assert draft_bundle.kit_models(tmp_path / "nowhere", tmp_path / "kit_statics.json") == ""


def test_the_look_starts_again_when_our_own_rows_change(tmp_path):
    own = tmp_path / "newworld/sources/own"
    own.mkdir(parents=True)
    (own / "kit_statics.json").write_text("{}")
    was = daemon.code_stamp(tmp_path)
    (own / "kit_statics.json").write_text('{"a": 1}')
    assert daemon.code_stamp(tmp_path) != was


def test_a_scene_reads_our_own_bases_as_they_stand_now(monkeypatch):
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {KEY: {"key": KEY, "model": "new.nif"}})
    assert scene._own_now({KEY: {"model": "old.nif"}, "Skyrim.esm:000001": {"model": "a.nif"}}) == {KEY: {"key": KEY, "model": "new.nif"}}


def test_a_kits_bed_and_chest_go_to_the_build_with_their_own_box():
    """The record copied from (Skyrim's bed) has another box: checks that read the built record would judge that."""
    from tools.places import own_bases
    rows = {t["sig"]: k for k, t in own_bases.PACK_STATICS.items() if t.get("sig") in ("FURN", "CONT") and t.get("copy")}
    ids = iter(range(1, 99))
    plan = own_bases.plan_own([{"base": k} for k in rows.values()], lambda _k: next(ids), "town")
    got = {r["kind"]: r.get("bounds") for r in plan if r["kind"] in ("furniture", "container")}
    assert got == {{"FURN": "furniture", "CONT": "container"}[s]: own_bases.PACK_STATICS[k]["bounds"] for s, k in rows.items()}
