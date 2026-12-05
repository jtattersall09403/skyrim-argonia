"""look's mesh.find: a fresh draft-check build of the place files as they stand wins over an older shared build,
even when the draft check took its plan unchanged (its plan file keeps the old time)."""
import os
from pathlib import Path

from tools.places import build as B
from tools.places import navexport
from tools.places.look import mesh


def _build(o: Path, place: str, plan_t: float, build_t: float) -> Path:
    (o / "shards" / place).mkdir(parents=True)
    (o / "plugin").mkdir(parents=True)
    (o / "nav").mkdir()
    for f, t in ((o / "shards" / place / "plan.json", plan_t), (o / "plugin" / "build.json", build_t),
                 (o / "nav" / f"{place}.json", build_t)):
        f.write_text("{}")
        os.utime(f, (t, t))
    return o / "nav" / f"{place}.json"


def test_the_fresh_draft_check_build_wins(tmp_path, monkeypatch):
    out = tmp_path / "out"
    shared = _build(out, "p", 2000, 2000)                                # the shared build: plan and plugin at 2000
    fresh = _build(out / "draft_check" / "p", "p", 1000, 3000)          # the draft check: an old plan, a new plugin
    monkeypatch.setattr(navexport, "current", lambda place, o: o / "nav" / f"{place}.json")
    monkeypatch.setattr(B, "plan_stale", lambda pdir, shard: [])
    assert mesh.find("p", out)[0] == fresh
    # a build of other place files than these loses to one of these, whatever its time
    monkeypatch.setattr(B, "plan_stale", lambda pdir, shard: ["people.jsonl"] if "/draft_check/p/" in str(shard) else [])
    assert mesh.find("p", out)[0] == shared
