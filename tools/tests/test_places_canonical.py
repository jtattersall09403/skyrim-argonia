"""A place's files written back in canonical order (tools/places/canonical.py) pass the draft check's round trip."""
import shutil
from pathlib import Path

from tools.places import canonical
from tools.places.draft import check

REPO = Path(__file__).resolve().parents[2]


def test_a_shuffled_place_file_is_put_back_in_order(tmp_path):
    src = REPO / "newworld/places/outpost-m6-m66"
    places = tmp_path / "newworld" / "places"
    shutil.copytree(src, places / "outpost-m6-m66")
    f = places / "outpost-m6-m66" / "people.jsonl"
    lines = f.read_text().splitlines()
    assert len(lines) > 1
    f.write_text("\n".join(reversed(lines)) + "\n")
    assert check.round_trip("outpost-m6-m66", places)
    assert any(c.endswith("people.jsonl") for c in canonical.canonicalise("outpost-m6-m66", places))
    assert check.round_trip("outpost-m6-m66", places) == []


def test_every_writer_through_the_hands_writes_a_place_file_in_canonical_order(tmp_path):
    """A row appended by a script or a stage lands in its place in the order, so the lane check finds nothing to
    reorder (2026-12-09: Helstrom's landing refused for HR12Pottery's refs, two rows appended at the end)."""
    from tools.places import hands
    pdir = tmp_path / "newworld/places/p"
    (pdir / "spaces/Room").mkdir(parents=True)
    (pdir / "place.json").write_text("{}\n")
    rows = [{"id": "p.B"}, {"id": "p.C"}, {"id": "p.A"}]
    hands.write_rows(pdir / "spaces/Room/refs.jsonl", rows)
    hands.write_rows(pdir / "people.jsonl", rows)
    hands.write_rows(tmp_path / "other.jsonl", rows)
    ids = lambda f: [ln.split('"')[3] for ln in f.read_text().splitlines()]   # noqa: E731
    assert ids(pdir / "spaces/Room/refs.jsonl") == ids(pdir / "people.jsonl") == ["p.A", "p.B", "p.C"]
    assert ids(tmp_path / "other.jsonl") == ["p.B", "p.C", "p.A"]   # not a place file: as given


def test_a_reorder_moves_no_row_so_the_places_own_check_stands(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(REPO / "tooling"))
    import place_stamp as S
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    places = tmp_path / "newworld" / "places"
    shutil.copytree(REPO / "newworld/places/outpost-m6-m66", places / "outpost-m6-m66")
    S.write(["outpost-m6-m66"], tmp_path)
    f = places / "outpost-m6-m66" / "people.jsonl"
    lines = f.read_text().splitlines()
    f.write_text("\n".join(reversed(lines)) + "\n")
    assert S.stamped("outpost-m6-m66", tmp_path)          # the same rows in another order: the check stands
    assert canonical.canonicalise("outpost-m6-m66", places)
    assert S.stamped("outpost-m6-m66", tmp_path)          # put back in order by the lane check: it still stands
    f.write_text(f.read_text() + lines[0].replace('"id":"', '"id":"zz', 1) + "\n")
    assert not S.stamped("outpost-m6-m66", tmp_path)      # a row more: the place's check is owed again


def test_a_name_that_is_no_place_is_refused_and_nothing_is_made(tmp_path):
    """`canonical --help` once wrote a place folder named `--help` with a place.json of its own."""
    import pytest

    from tools.places import canonical
    with pytest.raises(SystemExit):
        canonical.canonicalise("--help", tmp_path)
    assert not (tmp_path / "--help").exists()
