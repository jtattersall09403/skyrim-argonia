"""The Atlas freshness check: a changed place name or fast travel fare makes it fail."""
import shutil
from pathlib import Path

from tools.newworld import atlas_state as a


def test_place_change_makes_atlas_behind(tmp_path: Path):
    for rel in [*(a.DB / f"{t}.jsonl" for t in a.TABLES), a.TEMPLATE]:
        src = a.ROOT / rel
        if src.exists():
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, tmp_path / rel)
    rec = tmp_path / "atlas.json"
    rec.write_text('{"url": "u", "published_hash": "%s"}' % a.sources_hash(tmp_path))
    assert a.check(tmp_path, rec) is None
    place = tmp_path / a.DB / "place.jsonl"
    place.write_text(place.read_text().replace('"name":"', '"name":"X', 1))
    msg = a.check(tmp_path, rec)
    assert msg and "Atlas behind" in msg and "mark-published" in msg


def test_travel_change_makes_atlas_behind(tmp_path: Path):
    for rel in [*(a.DB / f"{t}.jsonl" for t in a.TABLES), a.TEMPLATE, a.NETWORK]:
        src = a.ROOT / rel
        if src.exists():
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, tmp_path / rel)
    rec = tmp_path / "atlas.json"
    rec.write_text('{"url": "u", "published_hash": "%s"}' % a.sources_hash(tmp_path))
    assert a.check(tmp_path, rec) is None
    net = tmp_path / a.NETWORK
    net.write_text(net.read_text().replace('"fare_base": 10', '"fare_base": 11', 1))
    assert "Atlas behind" in (a.check(tmp_path, rec) or "")
    shutil.copy(a.ROOT / a.NETWORK, net)
    route = tmp_path / a.DB / "travel_route.jsonl"
    route.write_text(route.read_text().replace('"fare":', '"fare":1', 1))
    assert "Atlas behind" in (a.check(tmp_path, rec) or "")


def test_a_partial_publish_is_refused():
    """The Atlas is marked published only when the artifact serves exactly the built files, so a republish of some
    files can never leave the page and its files out of step unnoticed."""
    built = {"index.html": "a", "water_shapes.json": "b"}
    same = {"files": [{"path": "index.html", "sha256": "a"}, {"path": "water_shapes.json", "sha256": "b"}]}
    assert a.served_faults(same, built) == []
    bad = a.served_faults({"files": [{"path": "index.html", "sha256": "old"}, {"path": "gone.json", "sha256": "c"}]}, built)
    assert bad == ["missing on the artifact: water_shapes.json", "served but not built: gone.json",
                   "differs from the build: index.html"]


def test_a_committed_save_leaves_the_atlas_current_and_a_place_file_moves_it(tmp_path: Path):
    """The studio commits the owner's saves and notes under a place's edits/ as he works; no map draws them."""
    import subprocess
    git = lambda *c: subprocess.run(["git", "-C", str(tmp_path), *c], check=True, capture_output=True)  # noqa: E731
    pdir = tmp_path / a.PLACES / "p1"
    (pdir / "edits").mkdir(parents=True)
    (pdir / "place.json").write_text("{}")
    git("init", "-q"), git("config", "user.email", "t@t"), git("config", "user.name", "t")
    git("add", "."), git("commit", "-qm", "init")
    before = a.committed_maps(tmp_path)
    (pdir / "edits/s1.json").write_text("{}")
    git("add", "."), git("commit", "-qm", "save")
    assert a.committed_maps(tmp_path) == before
    (pdir / "place.json").write_text('{"x": 1}')
    git("add", "."), git("commit", "-qm", "record")
    assert a.committed_maps(tmp_path) != before
