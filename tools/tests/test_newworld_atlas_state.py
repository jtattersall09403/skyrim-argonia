"""The Atlas freshness check: a changed place name or fast travel fare makes it fail."""
import shutil
from pathlib import Path
import json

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
    assert msg and "Atlas behind" in msg and "pages.py owed" in msg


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


def test_an_owed_place_keeps_the_check_passing_until_anything_else_moves(tmp_path: Path):
    """finalise commits a place's new files with its page owed: main stays green until the page is published."""
    import subprocess
    git = lambda *c: subprocess.run(["git", "-C", str(tmp_path), *c], check=True, capture_output=True)  # noqa: E731
    for pid in ("p1", "p2"):
        (tmp_path / a.PLACES / pid).mkdir(parents=True)
        (tmp_path / a.PLACES / pid / "place.json").write_text("{}")
    git("init", "-q"), git("config", "user.email", "t@t"), git("config", "user.name", "t")
    git("add", "."), git("commit", "-qm", "init")
    rec = tmp_path / "atlas.json"
    rec.write_text(json.dumps({"published_hash": a.sources_hash(tmp_path)}))
    assert a.owe(["p1"], tmp_path, rec) is None and json.loads(rec.read_text())["owed"]["places"] == ["p1"]
    (tmp_path / a.PLACES / "p1/place.json").write_text('{"x": 1}')
    git("add", "."), git("commit", "-qm", "finalise p1")
    assert a.check(tmp_path, rec) is None                      # behind by the owed place alone
    (tmp_path / a.PLACES / "p2/place.json").write_text('{"y": 1}')
    git("add", "."), git("commit", "-qm", "another place")
    assert a.check(tmp_path, rec) and a.owe(["p1"], tmp_path, rec)   # anything else is behind, and owing is refused


def test_only_what_a_place_map_reads_moves_the_atlas(tmp_path: Path):
    """A rulings row, a walk fault, a walk record, the time log, the ledger or a note leave the page as it is; a
    file the map is drawn from (a table, a room, an agent's edit) moves it."""
    import subprocess
    git = lambda *c: subprocess.run(["git", "-C", str(tmp_path), *c], check=True, capture_output=True)  # noqa: E731
    pdir = tmp_path / a.PLACES / "p1"
    (pdir / "spaces/s").mkdir(parents=True)
    (pdir / "place.json").write_text("{}")
    git("init", "-q"), git("config", "user.email", "t@t"), git("config", "user.name", "t")
    git("add", "."), git("commit", "-qm", "init")
    before = a.committed_maps(tmp_path)
    for f in ("rulings.jsonl", "walk-faults.jsonl", "walks.jsonl", "timelog.jsonl", "ledger.jsonl", "STATE.md",
              "promises.jsonl", "formids.json"):
        (pdir / f).write_text("x\n")
    (tmp_path / a.PLACES / "rulings.jsonl").write_text("x\n")
    git("add", "."), git("commit", "-qm", "not drawn")
    assert a.committed_maps(tmp_path) == before
    for f in ("walk.jsonl", "spaces/s/refs.jsonl", "agent-edits/e.json"):
        (pdir / f).parent.mkdir(parents=True, exist_ok=True)
        (pdir / f).write_text("x\n")
        git("add", "."), git("commit", "-qm", f)
        assert a.committed_maps(tmp_path) != before
        before = a.committed_maps(tmp_path)


def test_the_worlds_rasters_and_worldspaces_make_the_atlas_behind(tmp_path: Path):
    """2026-12-11: the terrain and water rasters and the worldspaces plan were outside the hash, so the page could stay
    behind its world unseen."""
    before = a.sources_hash(tmp_path)
    for rel in ("out/newworld/raster/water.png", "out/newworld/plugin/worldspaces.json", "out/newworld/terrain/build.json"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"new " + rel.encode())
        assert a.sources_hash(tmp_path) != before
        before = a.sources_hash(tmp_path)


def test_mark_refuses_a_build_older_than_its_sources(tmp_path: Path, monkeypatch):
    """2026-12-11: mark-published could mark a stale build current: it checked only that the served files equal out/."""
    assert "no record" in (a.build_stale(tmp_path) or "")
    a.record_build(tmp_path)
    assert a.build_stale(tmp_path) is None
    p = tmp_path / "out/newworld/raster/foreign.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"moved")
    assert "build it again" in (a.build_stale(tmp_path) or "")
    monkeypatch.setattr(a, "build_stale", lambda root=a.ROOT: "the page in out/newworld/map was built from sources at x")
    assert a.main(["mark-published", "--served", str(tmp_path / "none.json")]) == 1


def test_how_each_people_builds_makes_the_atlas_behind(tmp_path: Path):
    """2026-12-27: the page of how each people builds is drawn from identities.json, which was outside the hash."""
    before = a.sources_hash(tmp_path)
    p = tmp_path / a.PEOPLES
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{}")
    assert a.sources_hash(tmp_path) != before
