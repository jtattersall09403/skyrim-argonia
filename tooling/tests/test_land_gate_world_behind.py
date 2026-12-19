"""A branch that changes a place while main holds a world run it lacks is told "rebase first" in seconds."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as G  # noqa: E402


def _git(r, *a):
    subprocess.run(["git", "-C", str(r), "-c", "user.email=t@t", "-c", "user.name=t", *a], check=True, capture_output=True)


def test_world_run_on_main_the_branch_lacks(tmp_path):
    r = tmp_path / "r"
    (r / "newworld/places/p").mkdir(parents=True)
    (r / "newworld/sources").mkdir(parents=True)
    (r / "newworld/sources/world_formids.json").write_text("{}")
    (r / "newworld/places/p/refs.jsonl").write_text("{}\n")
    _git(r, "init", "-q", "-b", "main")
    _git(r, "add", ".")
    _git(r, "commit", "-qm", "base")
    _git(r, "checkout", "-qb", "lane")
    (r / "newworld/places/p/refs.jsonl").write_text('{"id": 1}\n')
    _git(r, "commit", "-qam", "lane change")
    assert G.world_behind("main", r) == ""
    _git(r, "checkout", "-q", "main")
    (r / "newworld/sources/world_formids.json").write_text('{"a": 1}')
    _git(r, "commit", "-qam", "world run: the tracked files it rewrote")
    _git(r, "checkout", "-q", "lane")
    assert "world run" in G.world_behind("main", r)
