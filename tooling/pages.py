#!/usr/bin/env python3
"""The published pages (the Atlas and the story explorer): published by the tick clerk or the lead alone, on the levelled
main tree (the skill owner-pages).

A lane never publishes a page and its landing gate never checks one. After a landing pushes, it records which pages
the new main is behind on (`owe`); the publisher then runs, in the main tree:

    python3 tooling/pages.py owed --out DIR            # builds each owed page once; prints what to publish and how. DIR: a
                                                       # folder of the session's scratchpad, from which publish_files sends
    (publish_files with the slug, base_version, files and remove it prints)
    python3 tooling/pages.py mark atlas --version <the version the publish answered>
    python3 tooling/pages.py mark explorer --version <...>

`owed` freezes what it built: the changed files are copied to DIR/<page>/ (~/.argonia/scratch/pages/ without --out), and the build's record
holds every file's sha256 and the hash of the sources it was built from. A publish over the base_version it prints is
accepted by the server only when nobody published in between, so its answer proves the page is the last one marked with
these files over it: nothing served has to be listed. `mark` records that build. Where main moved meanwhile the mark
stands for what was built, and the page is owed again for what is newer.

`mark` records the page as published and commits its record. `make check-all WHY=deploy` fails while a page is owed
(its atlas and storyexplorer stages).

    python3 tooling/pages.py owe [<tree>]    # record what <tree> (default this one) owes: run by tooling/land.sh
    python3 tooling/pages.py status          # what is owed, exit 1 when anything is
    python3 tooling/pages.py version atlas V # part of the page was published by hand as version V: the next whole publish goes over it, and the page stays owed
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
OWED = STATE / "pages-owed.json"
BUILDS = STATE / "pages-build.json"   # {page: what `owed` last built and froze}, until it is marked
STAMPED = re.compile(rb'"version":"[0-9a-f]{16}","generated":"[^"]*"')
STAGE = Path.home() / ".argonia" / "scratch" / "pages"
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


def content(p: Path) -> str:
    """A file's hash without the build's own stamp: a page that differs only by when it was built is not sent again."""
    return hashlib.sha256(STAMPED.sub(b"", p.read_bytes())).hexdigest()


def files(page: str) -> dict[str, str]:
    d = REPO / PAGES[page]["out"]
    return {p.relative_to(d).as_posix(): content(p)
            for p in sorted(d.rglob("*")) if p.is_file()}


def record_path(page: str) -> Path:
    return REPO / ("tools/newworld/atlas.json" if page == "atlas" else "tools/newworld/story_explorer.json")


def sources_hash(page: str) -> str:
    sys.path.insert(0, str(REPO))
    from tools.newworld import atlas_state, story_explorer
    return (atlas_state if page == "atlas" else story_explorer).sources_hash()


def cmd_owed(out: Path | None = None) -> int:
    now = owe(REPO)
    if not now:
        print("pages: nothing owed")
        return 0
    for page in sorted(now):
        was = sources_hash(page)      # taken before the build: a source that moves during it leaves the page owed
        r = subprocess.run([_py(), *PAGES[page]["build"]], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            print(f"pages: building the {page} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
            return 1
        built, last = files(page), _load(BUILT).get(page, {})
        changed = [p for p in built if last.get(p) != built[p]]
        gone = sorted(set(last) - set(built))
        d, stage = REPO / PAGES[page]["out"], (out or STAGE).resolve() / page
        shutil.rmtree(stage, ignore_errors=True)
        for p in changed:             # frozen: a later build of the same folder never changes what is published
            (stage / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(d / p, stage / p)
            built[p] = content(stage / p)
        rec = _load(record_path(page))
        b = _load(BUILDS)
        b[page] = {"hash": was, "files": built, "base": rec.get("version"), "stage": str(stage)}
        _save(BUILDS, b)
        if not changed and not gone:
            print(f"{page}: the page is the published one (its build stamp apart); marked with nothing to publish")
            if cmd_mark(page, rec.get("version")):
                return 1
            continue
        base = rec.get("version") or "(none recorded yet: get_artifact gives it)"
        print(f"{page}: publish to {rec.get('url', 'no url recorded')} over base_version {base} "
              f"({len(changed)} changed of {len(built)} files" + (f"; remove {json.dumps(gone)}" if gone else "") + ")")
        print(json.dumps([{"as": p, "path": str(stage / p)} for p in changed]))
        print(f"then: python3 tooling/pages.py mark {page} --version <the version the publish answered>")
    return 0


def cmd_mark(page: str, version: str | None) -> int:
    made = _load(BUILDS).get(page)
    if not made:
        print(f"not marked: no build of the {page} waits to be marked; python3 tooling/pages.py owed")
        return 1
    same = made["files"] == _load(BUILT).get(page)
    if not same and (not version or version == made["base"]):
        print(f"not marked: mark {page} needs --version, the version the publish answered"
              + (f" ({version} is the one before it)" if version else ""))
        return 2
    path = record_path(page)
    rec = _load(path)
    rec.pop("owed", None)
    rec.update(published_hash=made["hash"], published=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    if version:
        rec["version"] = version
    path.write_text(json.dumps(rec, indent=2) + "\n")
    b = _load(BUILT)
    b[page] = made["files"]
    _save(BUILT, b)
    left = _load(BUILDS)
    left.pop(page)
    _save(BUILDS, left)
    shutil.rmtree(made.get("stage") or STAGE / page, ignore_errors=True)
    again = page in owe(REPO)
    print(f"{page}: marked as built from {made['hash']}" + ("; main has moved since, so it is owed again" if again else ""))
    rel = path.relative_to(REPO).as_posix()
    if subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "--", rel]).returncode:
        return subprocess.run(["bash", str(REPO / "tooling" / "lane_commit.sh"), "-m",
                               f"The {page} page republished and marked", "--", rel], cwd=REPO).returncode
    return 0


def cmd_version(page: str, version: str) -> int:
    """A publish of some of a page's files, from a machine that can't build the whole: what it was made from isn't touched, so the page stays owed."""
    path = record_path(page)
    path.write_text(json.dumps({**_load(path), "version": version}, indent=2) + "\n")
    rel = path.relative_to(REPO).as_posix()
    return subprocess.run(["bash", str(REPO / "tooling" / "lane_commit.sh"), "-m", f"The {page} page's live version", "--", rel], cwd=REPO).returncode


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "status"
    if cmd == "owe":
        now = owe(Path(argv[1]).resolve() if len(argv) > 1 else REPO)
        print("pages owed: " + (", ".join(sorted(now)) or "none"))
        return 0
    if cmd == "owed":
        return cmd_owed(Path(argv[argv.index("--out") + 1]) if "--out" in argv[:-1] else None)
    if cmd == "mark" and len(argv) >= 2 and argv[1] in PAGES:
        return cmd_mark(argv[1], argv[argv.index("--version") + 1] if "--version" in argv[:-1] else None)
    if cmd == "version" and len(argv) == 3 and argv[1] in PAGES:
        return cmd_version(argv[1], argv[2])
    if cmd == "status":
        o = _load(OWED)
        print("pages owed: " + (", ".join(sorted(o)) or "none"))
        return 1 if o else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
