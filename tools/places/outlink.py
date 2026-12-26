"""Each tree's `out/` is its own; only the heavy caches that no tree's files change are shared with the main tree.

A lane's worktree builds and checks its places into its own `out/`: the built checks, the place plans (shards), the
places plugin, the maps, the draft checks, the place navmesh, the draft bundles, the look sessions, and every
output of out/ built from a tree's files (our plugin out/Argonia.esp, the story explorer, the story database). What it does
there never changes what the main tree's gate or the owner's studio reads. Shared, as links to the main tree's,
are only the outputs that are a function of the game and mod files or are kept under a key of their own inputs:

  out/newworld/<all but NEWWORLD_OWN>  the world's ground bundle and world file (built only in the main tree); the
                                   Atlas page build and the other folders a lane writes are its own
  out/<TOP_SHARED>                 the built tools (each kept by its tree where it matters), the compiled scripts (out/gpu)
  out/places/<SHARED>              converted models and shapes, the asset catalogue, the source cells, the search
                                   index, the source rooms and units (kept by their source's hash)
  out/places/cache/<kind>/         a tool's answers, each kept under the hash of what it read
  out/places/bundles/<not draft.>  the source, ground and study bundles (a draft bundle is of a tree's place files)

A place a lane has not built is judged by the main tree's built check (`place_out`): a check stands for a tree's
files by content, so main's check of a place the lane did not change is current in the lane, and one of a place the
lane changed is not. When a lane lands (tooling/land.sh), nothing of its out/ moves into the main tree's: main's
built outputs are made where they are needed (the deploy's preflight, the studio). The lane's own go with its
worktree.

`ensure(root)` lays this out in a worktree (and turns the old whole-`out` link into it); the main tree, and a tree
whose main tree has no `out`, are left alone. It runs on every import of tools.places, so links to shared entries
made since (a new source bundle) appear at the next run."""
from __future__ import annotations

import os
import shutil
from pathlib import Path

TOP_SHARED = ("tools", "gpu")
# out/newworld is the world's build, read by a lane entry by entry; the folders a lane's own tools write are its own:
# the Atlas page build (tools/newworld/map_page.py), the look-loop renders (place/render.py), the roads check overlays
NEWWORLD_OWN = ("map", "place_renders", "roads_check")
SHARED = ("assets", "shapes", "catalogue", "srccells", "search", "rooms", "units")
SHARED_BUNDLE = ("src.", "ground.", "study.")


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


def update_tree() -> bool:
    """Whether this process makes the game files of a given commit (the update's build, the shared test's pass:
    tooling/ready_build.sh). Such a tree reads one source of a place's ground, the main tree's, and writes no place row."""
    return os.environ.get("READY_IN_TREE") == "1"


def refuse_in_update(what: str) -> None:
    if update_tree():
        raise SystemExit(f"{what} is refused in the update's build: it builds main's committed rows on main's own ground; "
                         "a place behind the world is brought level in the main tree, and committed, first")


def ensure(root: Path) -> Path:
    """Lay out root/out for a worktree: its own directories, links to the main tree's shared caches; return root/out.
    The update's tree keeps no ground bundle of its own: a real folder there is removed and main's linked (2026-12-26:
    seven old copies made the update move things a second time and build them so)."""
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
    mw, ow = mout / "newworld", out / "newworld"
    if mw.is_dir():
        if ow.is_symlink() and ow.resolve() == mw.resolve():   # the earlier layout linked out/newworld whole
            ow.unlink()
        ow.mkdir(exist_ok=True)
        for e in mw.iterdir():
            if e.name not in NEWWORLD_OWN and not e.name.startswith("."):
                _link(ow / e.name, e)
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
        if sub == "bundles" and update_tree():
            for own in list((op / sub).glob("ground.*")):
                if not own.is_symlink() or own.resolve() != (mp / sub / own.name).resolve():
                    own.unlink() if own.is_symlink() else shutil.rmtree(own)
        for e in (mp / sub).iterdir():
            if keep(e):
                _link(op / sub / e.name, e)
    return out


def own_plugin(root: Path, name: str = "Argonia.esp") -> None:
    """A worktree that has not built our own plugin takes a copy of the main tree's before the places are written: the
    write masters it when a plan holds a record of it (Thorn's court mage), and six lanes had linked it by hand
    (2026-12-25: Ysan's draft check wrote Thorn beside it and crashed). A copy, since the lane's own build writes there."""
    main, f = main_tree(root), root / "out" / name
    if main is None or f.exists() or f.is_symlink() or not (main / "out" / name).exists():
        return
    f.parent.mkdir(exist_ok=True)
    half = f.with_name(f".{name}.{os.getpid()}")
    shutil.copy2(main / "out" / name, half)
    half.replace(f)


def place_out(out: Path, pid: str) -> Path:
    """The out/ whose built check stands for this tree's place: this tree's own when it built the place, else the
    main tree's (a worktree's `out` is <tree>/out). Judged by content either way (handover.current_check)."""
    if (out / "places/shards" / pid / "check.json").exists():
        return out
    main = main_tree(out.parent)
    if main is not None and (main / "out/places/shards" / pid / "check.json").exists():
        return main / "out"
    return out


def plugin_out(root: Path) -> Path:
    """The out/places whose places plugin a reader of the built layer takes: this tree's when it built one, else the
    main tree's (a lane that built no place reads the landed build)."""
    own = root / "out" / "places"
    main = main_tree(root)
    if (own / "plugin" / "build.json").exists() or main is None:
        return own
    return main / "out" / "places"
