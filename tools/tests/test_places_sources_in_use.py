"""Every source a drafted place still copies a room from, or is made from, stays declared."""
import json

from tools.places import sources_in_use as U, sources_match as M


def test_every_source_a_drafted_place_names_is_declared():
    """2026-12-23: a design landing cleared the rows of two sources Helstrom's rooms are copied from, and its plan
    failed on main in the owner's fast update."""
    assert not U.faults()


def _tree(tmp_path):
    room = tmp_path / "town/spaces/Inn"
    room.mkdir(parents=True)
    (tmp_path / "town/place.json").write_text(json.dumps({"source_id": "kit.town"}))
    (room / "space.json").write_text(json.dumps({"copy_of": "mod.inn/InnCell"}))
    (tmp_path / "town/spaces/Own").mkdir()
    (tmp_path / "town/spaces/Own/space.json").write_text(json.dumps({"copy_of": "Skyrim.esm/Cell"}))
    rows = [{"source_id": s} for s in ("mod.inn", "mod.old", "mod.new")]
    (tmp_path / "sources_mined.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return rows


def test_a_cleared_row_a_room_is_copied_from_is_named(tmp_path):
    _tree(tmp_path)
    assert U.in_use(tmp_path) == {"mod.inn": ["town/Inn"]} and not U.faults(tmp_path)
    (tmp_path / "sources_mined.jsonl").write_text(json.dumps({"source_id": "mod.new"}) + "\n")
    bad = U.faults(tmp_path)
    assert len(bad) == 1 and "mod.inn" in bad[0] and "town/Inn" in bad[0]


def test_the_match_never_drops_a_source_a_drafted_place_stands_on(tmp_path, monkeypatch):
    rows = _tree(tmp_path)
    monkeypatch.setattr(M, "ROWS", tmp_path / "sources_mined.jsonl")
    M.write_rows({r["source_id"]: r for r in rows}, {"mod.new"})      # the match now gives only mod.new
    assert U.declared(tmp_path) == {"mod.inn", "mod.new"} and not U.faults(tmp_path)
