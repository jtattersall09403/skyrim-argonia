#!/usr/bin/env python3
"""Whether our SKSE plugins on the play machine are made from main's source, and what the game loaded.

    skse_source.py key [<commit>]          the source key of the packed plugins at a commit (default HEAD)
    skse_source.py stale <commit>          exit 0 "current ..." when the pack <commit> records was built from that
                                           commit's source, else exit 1 with why ("stale: ...")
    skse_source.py from <pack sha256>      the source key the pack was built from, as its build wrote it
    skse_source.py loaded < start-output   each packed plugin's version as the game's SKSE log reports it; exit 1 when
                                           one of them did not load

The game gets our plugins from the argonia-skse pack mods/dependencies.json records (built on the play machine by
skse_build.sh build, packed by skse_build.sh pack). A pack is made from the source of its plugins and the shared build
files (PACKED, SHARED under skse/); the build writes that source's key on the machine (skse.source) and the pack copies
it beside the tar (~/.argonia/mods/built-argonia-skse-<sha12>.from). Neither is ever written by hand. The update of
the play machine (tooling/update_play_machine.sh) compiles and packs again whenever the recorded pack was made from
other source than the version it copies.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MODS = Path(os.environ.get("ARGONIA_MODS", Path.home() / ".argonia" / "mods"))
PACKED = ("ArgoniaDodgeBuffer", "ArgoniaDoorNames", "ArgoniaSignNames", "ArgoniaNaming", "ArgoniaLocalMap", "ArgoniaCatchUp")   # skse_build.sh pack's DLLs
SHARED = ("cmake", "CMakeLists.txt", "CMakePresets.json", "vcpkg.json")


def git(*a: str, repo: Path = REPO) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout


def key(commit: str = "HEAD", repo: Path = REPO) -> str:
    """The packed plugins' source at a commit, as one hash: the blob ids of every file they and the shared build files
    hold (a change to the hand plugin or the recorder, which no pack holds, leaves it as it is)."""
    paths = [f"skse/{p}" for p in (*PACKED, *SHARED)]
    tree = git("ls-tree", "-r", commit, "--", *paths, repo=repo)
    return hashlib.sha256("".join(sorted(tree.splitlines(keepends=True))).encode()).hexdigest()[:16]


def recorded_pack(commit: str, repo: Path = REPO) -> str | None:
    """The argonia-skse pack's sha256 the commit's mods/dependencies.json records."""
    doc = json.loads(git("show", f"{commit}:mods/dependencies.json", repo=repo))
    return next((m.get("sha256") for m in doc["mods"] if m["id"] == "argonia-skse"), None)


def pack_from(sha: str | None, mods: Path = MODS) -> str | None:
    """The source key the pack's build wrote beside it; None for a pack made before keys were written."""
    f = mods / f"built-argonia-skse-{(sha or '')[:12]}.from"
    return f.read_text().strip() or None if sha and f.exists() else None


def stale(commit: str, repo: Path = REPO, mods: Path = MODS) -> str | None:
    """Why the recorded pack is not of this commit's source; None when it is."""
    want, sha = key(commit, repo), recorded_pack(commit, repo)
    have = pack_from(sha, mods)
    if have == want:
        return None
    if have is None:
        return f"the recorded pack {(sha or 'none')[:12]} says nothing of the source it was built from; main has {want}"
    return f"the recorded pack {sha[:12]} was built from source {have}; main at {commit[:9]} has {want}"


LINE = re.compile(r"^plugin (\w+)\.dll \(([0-9A-Fa-f]{8}) (\S+) ([0-9A-Fa-f]{8})\) (.*)$")


def loaded(out: str) -> tuple[dict[str, str], list[str]]:
    """({plugin: its version as SKSE reports it, a.b.c.d}, [each packed plugin that did not load correctly])."""
    got = {}
    for ln in out.splitlines():
        m = LINE.match(ln.strip())
        if m and m.group(1) in PACKED and "loaded correctly" in m.group(5):
            v = int(m.group(4), 16)
            got[m.group(1)] = f"{v >> 24 & 255}.{v >> 16 & 255}.{v >> 8 & 255}.{v & 255}"
    return got, [p for p in PACKED if p not in got]


def main(argv: list[str]) -> int:
    verb = argv[0] if argv else ""
    if verb == "key":
        print(key(argv[1] if len(argv) > 1 else "HEAD"))
    elif verb == "stale" and len(argv) == 2:
        why = stale(argv[1])
        print(f"stale: {why}" if why else f"current: the recorded pack was built from main at {argv[1][:9]}'s source")
        return 1 if why else 0
    elif verb == "from" and len(argv) == 2:
        print(pack_from(argv[1]) or "")
    elif verb == "loaded":
        got, missing = loaded(sys.stdin.read())
        print("our SKSE plugins loaded: " + (", ".join(f"{p} {v}" for p, v in got.items()) or "none"))
        if missing:
            print("our SKSE plugins NOT loaded: " + ", ".join(missing))
            return 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
