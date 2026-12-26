"""Whose tree am I acting on: the one check every tool that deletes, copies over or restores a tree's files runs
first (the world copy of tools/newworld/worldfile.py, the worktree removal of tooling/tidy.py)."""
import subprocess
from pathlib import Path


def main_tree(start: Path) -> Path | None:
    """The main working tree of the repository `start` is in, also from a lane's worktree; None outside a repository."""
    r = subprocess.run(["git", "-C", str(start), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                       capture_output=True, text=True)
    common = r.stdout.strip()
    return Path(common).parent.resolve() if r.returncode == 0 and common else None


def is_main_tree(path: Path) -> bool:
    """`path` is the top of the main working tree: not a lane's worktree, not a test's tmp folder."""
    m = main_tree(path)
    return m is not None and Path(path).resolve() == m
