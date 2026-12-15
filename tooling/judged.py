#!/usr/bin/env python3
"""What the shared test last judged, by content: a commit that moves nothing a pass reads takes the verdict of the
commit before it, green or red, in seconds, with no pass (tooling/ready_build.sh).

    judged.py digest [COMMIT] [--world FILE]   the digest of every tracked file a pass can read at COMMIT (default
                                               HEAD), with the world file's size and time
    judged.py reads PATH...                    exit 0 when a pass reads any of the paths, 1 when none

A pass reads the game's sources and the data under them. It never reads the ledgers and documents (docs/), the
skills and agents (.claude/), prose (*.md), the tests (the unit tests are judged apart, by the paths a change
touched), or a place's walk rows, time log and state note. A tool's source is never content either: every step is
keyed by its declared output version (tools/output_versions.json), so a tool change that bumps no version remakes
nothing and takes the verdict before it; the bump moves the versions file, which is content. The lane check warns of
a tool change with no bump and the deploy check is red on one (tools/output_versions.py). The judge's own scripts
(JUDGE) stay in: a change to how main is judged is judged by a pass. Of data the digest errs wide: a file left in
that no step reads costs one pass whose steps are all kept; a file left out that a step reads would hide a change.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

UNREAD = re.compile(
    r"^docs/|^\.claude/|\.md$|(^|/)tests/|(^|/)test_[^/]*\.py$|(^|/)conftest\.py$"
    r"|^newworld/places/[^/]+/(walk-faults\.jsonl|walk-trials-[^/]*|timelog\.jsonl|STATE\.md)$"
    r"|^\.gitattributes$|^\.gitignore$")


# a tool's source: what the step keys leave out too (infra/gpu-box/deploy_keys.sh KEY_CODE, tooling/steps.py CODE)
CODE = re.compile(r"^(tools|tooling|infra)/.*\.(py|cs|sh|csproj)$")
# the judge itself: the scripts that decide what a pass runs and how its verdict is kept
JUDGE = {"tooling/ready_build.sh", "tooling/judged.py", "tooling/steps.py", "tooling/sums.py", "tooling/seal_whole.py",
         "tooling/ready_table.py", "infra/gpu-box/places_deploy.sh", "infra/gpu-box/deploy_keys.sh",
         "tools/ArgoniaPlugin/plugin.sh", "tools/output_versions.py"}


def reads(path: str) -> bool:
    if path in JUDGE:
        return True
    return not UNREAD.search(path) and not CODE.search(path)


def digest(commit: str = "HEAD", world: str | None = None, cwd: str | None = None) -> str:
    out = subprocess.run(["git", "ls-tree", "-r", commit], cwd=cwd, capture_output=True, text=True, check=True).stdout
    h = hashlib.sha256()
    for ln in out.splitlines():
        meta, _, path = ln.partition("\t")
        if reads(path):
            h.update(f"{meta.split()[2]} {path}\n".encode())
    if world:
        try:
            st = os.stat(world)
            h.update(f"world {st.st_size} {st.st_mtime_ns}\n".encode())
        except OSError:
            h.update(b"world missing\n")
    return h.hexdigest()[:16]


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["reads"]:
        return 0 if any(reads(p) for p in argv[1:]) else 1
    if argv[:1] == ["digest"]:
        world = None
        if "--world" in argv:
            i = argv.index("--world")
            world = argv[i + 1]
            del argv[i:i + 2]
        print(digest(argv[1] if len(argv) > 1 else "HEAD", world, cwd=str(Path.cwd())))
        return 0
    if argv[:1] == ["stale"]:
        # stale PASSFILE COMMIT [--world FILE]: exit 0 when the pass at work (its digest in PASSFILE) is not judging
        # what COMMIT holds: the file absent (a judge older than this rule) or a digest that has moved
        world = None
        if "--world" in argv:
            i = argv.index("--world")
            world = argv[i + 1]
            del argv[i:i + 2]
        f = Path(argv[1])
        was = f.read_text().split()[:1] if f.exists() else []
        return 0 if was != [digest(argv[2], world, cwd=str(Path.cwd()))] else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
