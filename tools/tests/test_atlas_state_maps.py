"""The Atlas is behind only when a committed input changes (tools/newworld/atlas_state.py): the generated place maps
under out/ and a working tree's uncommitted edits never move it; a committed place file or the map code does."""
import subprocess
from pathlib import Path

from tools.newworld import atlas_state


def git(root, *a):
    subprocess.run(["git", *a], cwd=root, check=True, capture_output=True)


def repo(tmp: Path) -> Path:
    git(tmp, "init", "-q")
    git(tmp, "config", "user.email", "t@t")
    git(tmp, "config", "user.name", "t")
    for rel, text in {"newworld/places/tp/place.json": "{}", "tools/places/placemap.py": "v1",
                      "tools/places/studio/web/js/placemap.js": "j", "tools/places/studio/web/css/placemap.css": "c"}.items():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_text(text)
    git(tmp, "add", "-A")
    git(tmp, "commit", "-qm", "base")
    return tmp


def test_generated_maps_and_uncommitted_edits_never_move_it(tmp_path):
    root = repo(tmp_path)
    h = atlas_state.sources_hash(root)
    maps = root / "out" / "places" / "maps"
    maps.mkdir(parents=True)
    (maps / "tp.json").write_text('{"key":"a"}')
    assert atlas_state.sources_hash(root) == h
    (maps / "tp.json").write_text('{"key":"b"}')
    assert atlas_state.sources_hash(root) == h
    (maps / "tp.json").unlink()
    assert atlas_state.sources_hash(root) == h
    (root / "newworld/places/tp/place.json").write_text('{"edited": 1}')   # a studio or agent edit not committed
    assert atlas_state.sources_hash(root) == h


def test_a_committed_place_or_map_code_change_moves_it(tmp_path):
    root = repo(tmp_path)
    h = atlas_state.sources_hash(root)
    (root / "newworld/places/tp/place.json").write_text('{"edited": 1}')
    git(root, "commit", "-qam", "place")
    h2 = atlas_state.sources_hash(root)
    assert h2 != h
    (root / "tools/places/studio/web/js/placemap.js").write_text("j2")
    git(root, "commit", "-qam", "code")
    assert atlas_state.sources_hash(root) != h2


def test_a_places_time_log_parts_never_move_it(tmp_path):
    root = repo(tmp_path)
    h = atlas_state.sources_hash(root)
    for name in ("timelog.jsonl", "timelog-0001.jsonl"):
        (root / "newworld/places/tp" / name).write_text('{"t":"cmd"}\n')
    git(root, "add", "-A")
    git(root, "commit", "-qm", "log")
    assert atlas_state.sources_hash(root) == h


def test_a_committed_place_design_moves_it(tmp_path):
    """A place's design.md is shown on its Atlas page (tools/newworld/map_page.py), so a committed change of it makes
    the Atlas behind."""
    root = repo(tmp_path)
    h = atlas_state.sources_hash(root)
    (root / "newworld/places/tp/design.md").write_text("# Tp\n\nA hall.\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "design")
    assert atlas_state.sources_hash(root) != h
