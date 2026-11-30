"""A lane's worktree shares the main tree's `out/` through a link (place-system, Where place work is done).

Anything that writes under `<tree>/out` (the look daemon's session, the converted-asset cache) calls `ensure(root)`
first: in a worktree with no `out` yet it links `out` to the main tree's, so the worktree reads the warm asset cache
and the shared bundles instead of growing a cold `out/` of its own, whose meshes are still converting when a capture
is taken (the scene then draws the world's plants and ground but none of the place's pieces). The main tree, a tree
whose `out` already exists (a link or a directory) and a worktree whose main tree has no `out` are left alone."""
from __future__ import annotations

from pathlib import Path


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


def ensure(root: Path) -> Path:
    """Link root/out to the main tree's out when root is a worktree with no out of its own; return root/out."""
    out = root / "out"
    if out.exists() or out.is_symlink():
        return out
    main = main_tree(root)
    if main is None or not (main / "out").is_dir():
        return out
    try:
        out.symlink_to(main / "out")
    except FileExistsError:
        pass
    return out
