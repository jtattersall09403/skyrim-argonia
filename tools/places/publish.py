"""Landing a lane moves its own built places into the main tree's out/ (tools/places/outlink.py).

    python -m tools.places.publish <worktree> [place ...]     run by tooling/lane_land.sh after the push

Each place whose built check in the lane's own out/ is current for the lane's files (and so for main's, once the
lane's commit is main's) has its check, plan, draft check, map and navmesh moved over the main tree's, keeping the
checks main kept by content; the lane's places plugin goes with them when any moved."""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

from tools.places.outlink import main_tree

PLACE_DIRS = ("shards/{pid}", "draft_check/{pid}", "navmesh/{pid}")
PLACE_FILES = ("maps/{pid}.json",)


def _replace(src: Path, dst: Path) -> None:
    """Move src over dst on one file system: a directory whole, keeping dst's `checks/` (checks kept by content)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        kept = dst / "checks"
        if kept.is_dir():
            (src / "checks").mkdir(exist_ok=True)
            for k in kept.iterdir():
                if not (src / "checks" / k.name).exists():
                    os.replace(k, src / "checks" / k.name)
        old = dst.with_name(f"{dst.name}.old{os.getpid()}")
        if dst.exists():
            os.replace(dst, old)
        os.replace(src, dst)
        shutil.rmtree(old, ignore_errors=True)
    else:
        os.replace(src, dst)


def publish(wt: Path, pids: list[str] | None = None) -> list[str]:
    """Move the lane's own built outputs of each place whose built check is current for the lane's files (and so for
    main's, once the lane's commit is main's) into the main tree's out/, with the lane's places plugin when one moved.
    Returns the places moved."""
    from tools.places import handover, variant
    main = main_tree(wt)
    if main is None:
        return []
    out, mout = wt / "out", main / "out"
    shards = out / "places/shards"
    if not shards.is_dir() or shards.is_symlink():
        return []
    game = set(variant.game_places(wt / "newworld/places"))
    moved = []
    for d in sorted(shards.iterdir()):
        pid = d.name
        if (pids and pid not in pids) or pid not in game or not (d / "check.json").exists():
            continue
        if not handover.current_check(wt, out, pid)[1]:
            continue
        for pat in PLACE_DIRS + PLACE_FILES:
            src = out / "places" / pat.format(pid=pid)
            if src.exists() and not src.is_symlink():
                _replace(src, mout / "places" / pat.format(pid=pid))
        moved.append(pid)
    plug = out / "places/plugin"
    if moved and (plug / "build.json").exists() and not plug.is_symlink() and holds_all(plug, mout / "places/plugin"):
        _replace(plug, mout / "places/plugin")
    return moved


def _held(plug: Path) -> set[str] | None:
    try:
        b = json.loads((plug / "build.json").read_text())
    except (OSError, ValueError):
        return None
    return set(b.get("held") or b.get("places") or [])


def holds_all(lane: Path, main: Path) -> bool:
    """Whether the lane's places plugin holds every place the main tree's holds: a lane's build of its own place
    alone never replaces the full plugin (a deploy lays it, and the walks' stills prove it); with no plugin in main,
    any may go."""
    have = _held(main)
    if have is None:
        return True
    got = _held(lane)
    return got is not None and have <= got


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python -m tools.places.publish <worktree> [place ...]")
    got = publish(Path(sys.argv[1]).resolve(), sys.argv[2:] or None)
    print("published to the main tree's out/: " + (", ".join(got) or "nothing (no current built check of the lane's own)"))
