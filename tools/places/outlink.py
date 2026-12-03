"""Each tree's `out/` is its own; only the heavy caches that no tree's files change are shared with the main tree.

A lane's worktree builds and checks its places into its own `out/`: the built checks, the place plans (shards), the
places plugin, the maps, the draft checks, the place navmesh, the draft bundles, the look sessions, and every
output of out/ built from a tree's files (our plugin out/Argonia.esp, the story explorer, the story database). What it does
there never changes what the main tree's gate or the owner's studio reads. Shared, as links to the main tree's,
are only the outputs that are a function of the game and mod files or are kept under a key of their own inputs:

  out/<TOP_SHARED>                 the world's ground bundle and world file (out/newworld: built only in the main
                                   tree), the built tools (each kept by its tree where it matters), the compiled scripts (out/gpu)
  out/places/<SHARED>              converted models and shapes, the asset catalogue, the source cells, the search
                                   index, the source rooms and units (kept by their source's hash)
  out/places/cache/<kind>/         a tool's answers, each kept under the hash of what it read
  out/places/bundles/<not draft.>  the source, ground and study bundles (a draft bundle is of a tree's place files)

A place a lane has not built is judged by the main tree's built check (`place_out`): a check stands for a tree's
files by content, so main's check of a place the lane did not change is current in the lane, and one of a place the
lane changed is not. When a lane lands (tooling/lane_land.sh), `publish` moves its built place outputs into the
main tree's out/, which then holds the very files they were built from. Everything else of the lane's own goes with
its worktree.

`ensure(root)` lays this out in a worktree (and turns the old whole-`out` link into it); the main tree, and a tree
whose main tree has no `out`, are left alone. It runs on every import of tools.places, so links to shared entries
made since (a new source bundle) appear at the next run."""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

TOP_SHARED = ("newworld", "tools", "gpu")
SHARED = ("assets", "shapes", "catalogue", "srccells", "search", "rooms", "units")
SHARED_BUNDLE = ("src.", "ground.", "study.")
# a lane's built outputs of one place, moved into the main tree's out/ when the lane lands
PLACE_DIRS = ("shards/{pid}", "draft_check/{pid}", "navmesh/{pid}")
PLACE_FILES = ("maps/{pid}.json",)


def main_tree(root: Path) -> Path | None:
    """The main tree of the worktree at root, from its `.git` file (`gitdir: <main>/.git/worktrees/<name>`), or None
    when root is the main tree or no worktree."""
    g = root / ".git"
    if not g.is_file():
        return None
    try:
        line = g.read_text().strip()
    except OSError:
        return None
    if not line.startswith("gitdir:"):
        return None
    gitdir = Path(line.split(":", 1)[1].strip())
    parts = gitdir.parts
    if ".git" not in parts:
        return None
    return Path(*parts[:parts.index(".git")])


def _link(dst: Path, src: Path) -> None:
    if dst.exists() or dst.is_symlink():
        return
    try:
        dst.symlink_to(src)
    except FileExistsError:
        pass


def ensure(root: Path) -> Path:
    """Lay out root/out for a worktree: its own directories, links to the main tree's shared caches; return root/out."""
    out = root / "out"
    main = main_tree(root)
    if main is None or not (main / "out").is_dir():
        return out
    mout = main / "out"
    if out.is_symlink():   # the old layout linked the whole of out/ to main's: every build of the lane landed there
        if out.resolve() != mout.resolve():
            return out
        out.unlink()
    out.mkdir(exist_ok=True)
    for n in TOP_SHARED:   # everything else of out/ (the story explorer, our plugin, the story database) is per tree
        if (mout / n).is_dir():
            _link(out / n, mout / n)
    mp, op = mout / "places", out / "places"
    if not mp.is_dir():
        return out
    op.mkdir(exist_ok=True)
    for n in SHARED:
        if (mp / n).is_dir():
            _link(op / n, mp / n)
    for sub, keep in (("cache", lambda e: e.is_dir()), ("bundles", lambda e: e.name.startswith(SHARED_BUNDLE))):
        if not (mp / sub).is_dir():
            continue
        (op / sub).mkdir(exist_ok=True)
        for e in (mp / sub).iterdir():
            if keep(e):
                _link(op / sub / e.name, e)
    return out


def place_out(out: Path, pid: str) -> Path:
    """The out/ whose built check stands for this tree's place: this tree's own when it built the place, else the
    main tree's (a worktree's `out` is <tree>/out). Judged by content either way (handover.current_check)."""
    if (out / "places/shards" / pid / "check.json").exists():
        return out
    main = main_tree(out.parent)
    if main is not None and (main / "out/places/shards" / pid / "check.json").exists():
        return main / "out"
    return out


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
    Run by tooling/lane_land.sh after the push. Returns the places moved."""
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
    if moved and (plug / "build.json").exists() and not plug.is_symlink():
        _replace(plug, mout / "places/plugin")
    return moved


if __name__ == "__main__":   # python -m tools.places.outlink publish <worktree> [place ...]
    if len(sys.argv) < 3 or sys.argv[1] != "publish":
        sys.exit("usage: python -m tools.places.outlink publish <worktree> [place ...]")
    got = publish(Path(sys.argv[2]).resolve(), sys.argv[3:] or None)
    print("published to the main tree's out/: " + (", ".join(got) or "nothing (no current built check of the lane's own)"))
