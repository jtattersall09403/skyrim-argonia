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
