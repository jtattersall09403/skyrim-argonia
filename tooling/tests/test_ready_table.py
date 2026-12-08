"""tooling/ready_table.py: "ready" is verifiable in one look, and refused unless every row is green against its own
game files."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ready_table import judge  # noqa: E402


def folder(tmp_path, rows, held=("camp", "helstrom"), game=None):
    d = tmp_path / "g"; (d / "places/plugin").mkdir(parents=True)
    (d / "places/plugin/ArgoniaNWPlaces.esp").write_bytes(b"esp")
    h = hashlib.sha256(b"esp").hexdigest()[:16]
    (d / "places/plugin/build.json").write_text(json.dumps({"all_places": list(held)}))
    (d / "verdicts.json").write_text(json.dumps({"game_files": game or h, "places": [
        {"place": p, "checked_against": h if against is None else against, "checks": c} for p, c, against in rows]}))
    return d


G = {"people": "green", "streets": "green"}


def test_all_green_against_its_own_game_files_is_ready(tmp_path):
    ok, lines, _ = judge(folder(tmp_path, [("camp", G, None), ("helstrom", G, None)]))
    assert ok and len(lines) == 2


def test_a_red_row_is_refused(tmp_path):
    ok, lines, _ = judge(folder(tmp_path, [("camp", G, None), ("helstrom", {**G, "streets": "red 5"}, None)]))
    assert not ok and any("helstrom" in ln and "streets red 5" in ln for ln in lines)


def test_a_row_judged_against_other_game_files_is_refused(tmp_path):
    ok, lines, _ = judge(folder(tmp_path, [("camp", G, None), ("helstrom", G, "0000000000000000")]))
    assert not ok and any("does not stand for its inputs" in ln for ln in lines)


def test_a_table_missing_a_place_the_plugin_holds_is_refused(tmp_path):
    ok, lines, _ = judge(folder(tmp_path, [("camp", G, None)]))
    assert not ok and any("the plugin holds" in ln for ln in lines)


def test_game_files_without_a_table_are_refused(tmp_path):
    d = folder(tmp_path, [("camp", G, None)]); (d / "verdicts.json").unlink()
    assert not judge(d)[0]
