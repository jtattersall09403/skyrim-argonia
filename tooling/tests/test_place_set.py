"""The places a change's own check builds are chosen by the tool from the change (2026-12-10: hel-land76, 57 minutes,
and land18n, 85, each named all seven places for a builder change the two proving places prove)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import place_set as S  # noqa: E402


def test_the_set_is_the_changed_places_plus_the_proving_two_for_the_checks_code(tmp_path):
    for p in ("helstrom", "outpost-m6-m66", "jal-veesa", "proving-ground"):
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
    assert S.needed(["newworld/places/jal-veesa/spaces/x/refs.jsonl"], tmp_path) == ["jal-veesa"]
    assert S.needed(["tools/places/build.py"], tmp_path) == []
    assert S.needed(["tools/places/check.py"], tmp_path) == ["helstrom", "outpost-m6-m66"]
    assert S.needed(["tools/places/check.py", "newworld/places/jal-veesa/people.jsonl"], tmp_path) == \
        ["helstrom", "jal-veesa", "outpost-m6-m66"]
    assert S.needed(["tools/places/tests/test_x.py", "docs/x.md"], tmp_path) == []


def test_named_places_beyond_the_set_are_dropped_unless_kept_with_a_reason():
    seven = ["helstrom", "jal-veesa", "tribal-camp-m2-m68", "outpost-m13-m65", "proving-ground", "outpost-m11-m63",
             "outpost-m6-m66"]
    out, say = S.choose(seven, ["helstrom", "outpost-m6-m66"])
    assert out == ["helstrom", "outpost-m6-m66"] and len(say) == 5 and all("dropped" in s for s in say)
    out, say = S.choose(["helstrom"], ["helstrom", "outpost-m6-m66"])
    assert out == ["helstrom", "outpost-m6-m66"] and "added" in say[0]
    out, say = S.choose(["jal-veesa"], ["helstrom", "outpost-m6-m66"], keep="its stalls read the changed code")
    assert out == ["jal-veesa", "helstrom", "outpost-m6-m66"] and "kept" in say[0]
    assert S.choose([], [])[0] == []


def test_check_my_place_takes_its_places_from_the_tool_and_prints_its_times():
    sh = (Path(__file__).resolve().parents[1] / "check_my_place.sh").read_text()
    assert 'tooling/place_set.py "${named[@]}" "${keep[@]}"' in sh and "waited" in sh and "for memory" in sh
