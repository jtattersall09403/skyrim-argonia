"""Two lanes' Atlas publishes merge at a rebase: the later publish wins (tooling/atlas_merge.py)."""
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _g(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True).stdout


def _rec(h, when):
    return json.dumps({"url": "u", "published_hash": h, "published": when}, indent=2) + "\n"


def test_a_rebase_over_another_lanes_publish_takes_the_later_record(tmp_path):
    r = tmp_path / "r"
    (r / "tools/newworld").mkdir(parents=True)
    _g(tmp_path, "init", "-q", "-b", "main", str(r))
    _g(r, "config", "user.email", "t@t"), _g(r, "config", "user.name", "t")
    (r / ".gitattributes").write_text("tools/newworld/atlas.json merge=atlas-record\n")
    rec = r / "tools/newworld/atlas.json"
    rec.write_text(_rec("a", "2026-12-01 00:00 UTC"))
    _g(r, "add", "-A"), _g(r, "commit", "-qm", "base")
    _g(r, "checkout", "-qb", "lane")
    rec.write_text(_rec("lane", "2026-12-02 00:00 UTC"))
    (r / "x").write_text("lane work")
    _g(r, "add", "-A"), _g(r, "commit", "-qm", "lane")
    _g(r, "checkout", "-q", "main")
    rec.write_text(_rec("main", "2026-12-03 00:00 UTC"))
    _g(r, "commit", "-qam", "other lane landed")
    _g(r, "checkout", "-q", "lane")
    driver = f"python3 {REPO / 'tooling/atlas_merge.py'} %O %A %B"
    _g(r, "-c", f"merge.atlas-record.driver={driver}", "rebase", "-q", "main")
    assert json.loads(rec.read_text())["published_hash"] == "main" and (r / "x").exists()


def test_records_of_different_pages_are_left_to_a_person(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_text(_rec("a", "1"))
    b.write_text(json.dumps({"url": "other", "published": "2"}))
    r = subprocess.run(["python3", str(REPO / "tooling/atlas_merge.py"), "o", str(a), str(b)])
    assert r.returncode == 1
