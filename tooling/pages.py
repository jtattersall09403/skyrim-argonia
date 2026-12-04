#!/usr/bin/env python3
"""The published pages (the Atlas and the story explorer): one publisher, the lead, on the levelled main tree.

A lane never publishes a page and its landing gate never checks one. After a landing pushes, it records which pages
the new main is behind on (`owe`); the lead then runs, in the main tree:

    python3 tooling/pages.py owed            # builds each owed page, prints the artifact and the changed files to publish
    (publish those files to the printed artifact with publish_files, then save its list_files answer)
    python3 tooling/pages.py mark atlas --served <list_files answer.json>
    python3 tooling/pages.py mark explorer

`mark` records the page as published and commits its record. `make check-all WHY=deploy` fails while a page is owed
(its atlas and storyexplorer stages).

    python3 tooling/pages.py owe [<tree>]    # record what <tree> (default this one) owes: run by tooling/lane_land.sh
    python3 tooling/pages.py status          # what is owed, exit 1 when anything is
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
OWED = STATE / "pages-owed.json"
BUILT = STATE / "pages-published-files.json"   # {page: {served path: sha256}} as last marked
PAGES = {
    "atlas": {"out": "out/newworld/map", "build": ["-m", "tools.newworld.map_page"]},
    "explorer": {"out": "out/story-explorer", "build": ["-m", "tools.newworld.story_explorer", "build"]},
}


def _py() -> str:
    v = Path.home() / ".argonia" / "venv" / "bin" / "python"
    return str(v) if v.exists() else sys.executable


def behind(tree: Path) -> dict[str, str]:
    """{page: the check's message} for each page the tree's sources are ahead of."""
    sys.path.insert(0, str(tree))
    from tools.newworld import atlas_state, story_explorer
    out = {}
    m = atlas_state.check(tree, tree / atlas_state.RECORD.relative_to(atlas_state.ROOT))
    if m:
        out["atlas"] = m
    m = story_explorer.check(tree, tree / story_explorer.RECORD.relative_to(story_explorer.ROOT))
    if m:
        out["explorer"] = m
    return out


def _load(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def _save(p: Path, d: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
    tmp.replace(p)


def owe(tree: Path) -> dict:
    """Record the pages the tree owes (the pages already owed and still behind stay; a current one is dropped)."""
    now = behind(tree)
    _save(OWED, {k: {"why": v[:200]} for k, v in now.items()})
    return now


def files(page: str, tree: Path = REPO) -> dict[str, str]:
    d = tree / PAGES[page]["out"]
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(d.rglob("*")) if p.is_file()}


def url(page: str) -> str:
    rec = REPO / ("tools/newworld/atlas.json" if page == "atlas" else "tools/newworld/story_explorer.json")
    return _load(rec).get("url", "no url recorded")


def cmd_owed() -> int:
    now = owe(REPO)
    if not now:
        print("pages: nothing owed")
        return 0
    for page in sorted(now):
        r = subprocess.run([_py(), *PAGES[page]["build"]], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            print(f"pages: building the {page} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
            return 1
        built, last = files(page), _load(BUILT).get(page, {})
        changed = [p for p in built if last.get(p) != built[p]]
        gone = sorted(set(last) - set(built))
        d = REPO / PAGES[page]["out"]
        print(f"{page}: publish to {url(page)} ({len(changed)} changed of {len(built)} files"
              + (f"; remove {', '.join(gone)}" if gone else "") + ")")
        print(json.dumps([{"as": p, "path": str(d / p)} for p in changed]))
        print(f"then: python3 tooling/pages.py mark {page}" + (" --served <list_files answer.json>" if page == "atlas" else ""))
    return 0


def cmd_mark(page: str, served: str | None) -> int:
    if page == "atlas":
        if not served:
            print("mark atlas needs --served FILE: the artifact's list_files answer")
            return 2
        args = ["-m", "tools.newworld.atlas_state", "mark-published", "--served", served]
        rec = "tools/newworld/atlas.json"
    else:
        args = ["-m", "tools.newworld.story_explorer", "mark-published"]
        rec = "tools/newworld/story_explorer.json"
    r = subprocess.run([_py(), *args], cwd=REPO)
    if r.returncode:
        return r.returncode
    b = _load(BUILT)
    b[page] = files(page)
    _save(BUILT, b)
    o = _load(OWED)
    o.pop(page, None)
    _save(OWED, o)
    if subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "--", rec]).returncode:
        return subprocess.run(["bash", str(REPO / "tooling" / "lane_commit.sh"), "-m",
                               f"The {page} page republished and marked", "--", rec], cwd=REPO).returncode
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "status"
    if cmd == "owe":
        now = owe(Path(argv[1]).resolve() if len(argv) > 1 else REPO)
        print("pages owed: " + (", ".join(sorted(now)) or "none"))
        return 0
    if cmd == "owed":
        return cmd_owed()
    if cmd == "mark" and len(argv) >= 2 and argv[1] in PAGES:
        served = argv[argv.index("--served") + 1] if "--served" in argv else None
        return cmd_mark(argv[1], served)
    if cmd == "status":
        o = _load(OWED)
        print("pages owed: " + (", ".join(sorted(o)) or "none"))
        return 1 if o else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
