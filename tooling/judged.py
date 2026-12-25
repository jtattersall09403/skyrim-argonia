#!/usr/bin/env python3
"""What the shared test last judged, by content: a commit that moves nothing a pass reads takes the verdict of the
commit before it, green or red, in seconds, with no pass (tooling/ready_build.sh).

    judged.py digest [COMMIT] [--world FILE]   the digest of every tracked file a pass can read at COMMIT (default
                                               HEAD), with the world file's size and time
    judged.py reads PATH...                    exit 0 when a pass reads any of the paths, 1 when none
    judged.py selects OLD NEW --keys DIR [--places] [--verdict FILE]
                                               the steps that read what changed from OLD to NEW, each with the files:
                                               exit 0 when no step does, 1 when one does, 2 when the records in DIR (the
                                               pass's step keys) cannot say. --places: the places asked too.
                                               --verdict: OLD's verdict; a record written after it is of another commit
                                               (a pass stopped half-way), and then the records cannot say
    judged.py stale PASSFILE COMMIT [--world FILE] [--keys DIR]
                                               exit 0 when the pass at work is not judging what COMMIT holds

A pass reads the game's sources and the data under them. It never reads the ledgers and documents (docs/), the
skills and agents (.claude/), prose (*.md), the tests (the unit tests are judged apart, by the paths a change
touched), or a place's walk rows, time log and state note. A tool's source is never content either: every step is
keyed by its declared output version (tools/output_versions.json), so a tool change that bumps no version remakes
nothing and takes the verdict before it; the bump moves the versions file, which is content. The lane check warns of
a tool change with no bump and the deploy check is red on one (tools/output_versions.py). The judge's own scripts
(JUDGE) stay in: a change to how main is judged is judged by a pass. Of data the digest errs wide: a file left in
that no step reads costs one pass whose steps are all kept; a file left out that a step reads would hide a change.

`selects` is the narrow question, asked only when the digest has moved: which steps read the files that changed. It is
answered from what the steps themselves recorded when they last ran (tooling/steps.py `parts`, deploy_keys.sh's
listings, each place check's reads), never from a list kept by hand. A changed world source or data source that no
step's record holds, and that leaves every place current, would start a pass in which every step is kept, so no pass
runs. Only the folders of NARROW are judged so: any other data path is a pass, as the digest says.
"""
from __future__ import annotations

import hashlib
import json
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


# where a changed file may be found to be read by no step: the world's and the data's sources and the tables made of them.
# Every other path stays a pass: a place's own files reach steps through digests that name no file (the faces' people,
# the form ids a seed looked up), and mods/, plugin/, papyrus/ and mcm/ go into the game files themselves
NARROW = re.compile(r"^newworld/(sources/|story/data/db/|places/sources(_mined)?\.jsonl$)")
# of those, what the made files' builds read (the banners, the signs, the Eye, the still copies): they run every pass
# and record nothing
UNRECORDED = re.compile(r"^newworld/sources/(art|own)/")
STEP_SCRIPTS = ("infra/gpu-box/places_deploy.sh", "tooling/ready_build.sh")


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


def changed(old: str, new: str, cwd: str | None = None) -> list[tuple[str, str]]:
    """(status, path) of every file a pass can read that differs between two commits; a rename is a file gone and one
    added."""
    out = subprocess.run(["git", "diff", "--no-renames", "--name-status", "-z", old, new], cwd=cwd, capture_output=True,
                         text=True, check=True).stdout.split("\0")
    return [(s, p) for s, p in zip(out[::2], out[1::2]) if reads(p)]


def steps_declared(tree: Path) -> tuple[set[str], set[str], set[str]]:
    """The steps the pass's own scripts name: those kept by steps.py, those marked by key_mark, and those of them whose
    Python reads are kept apart (`reads_of`). The machine steps of an update (`lay-...`) are no part of a pass."""
    text = "\n".join(ln for f in STEP_SCRIPTS if (tree / f).exists() for ln in (tree / f).read_text().splitlines()
                     if not ln.lstrip().startswith("#"))
    return (set(re.findall(r"(?:\bkeyed|steps\.py run) ([a-z][\w-]*) --", text)),
            set(re.findall(r"\bkey_mark ([a-z][\w-]*) ", text)), set(re.findall(r"\$\(reads_of ([a-z][\w-]*)\)", text)))


def records(keys: Path, tree: Path) -> dict[str, tuple[set[str], set[str]]] | None:
    """{step: (the files it read, the folders and file names it read)} as each step recorded them at its last green run
    in this tree. None when a declared step left no record: what it reads is not known."""
    kept, marked, seeds = steps_declared(tree)
    if not kept | marked:
        return None
    out: dict[str, tuple[set[str], set[str]]] = {}
    try:
        for n in kept:
            files, names = out[n] = set(), set()
            for k, v in json.loads((keys / f"{n}.step.json").read_text())["parts"].items():
                k = k.removeprefix("read ")
                if k.startswith("name "):
                    names.add(k[5:])
                else:
                    files.add(k)
                    if str(v).startswith("dir "):
                        names.add(k)
        for n in marked:
            files, names = out[n] = set(), set()
            files |= {ln.partition(" ")[2] for ln in (keys / f"{n}.inputs").read_text().splitlines()}
            if n in seeds:
                got = json.loads((keys / f"{n}.reads").read_text())
                files |= set(got)
                names |= set(got)
        root = os.path.realpath(tree) + os.sep
        for c in (tree / "out/places/shards").glob("*/check.json"):
            for check, r in (json.loads(c.read_text()).get("reads") or {}).items():
                files, names = out[f"check {c.parent.name} {check}"] = set(), set()
                for token in r.get("files", {}):
                    kind, _, f = token.partition(":")
                    f = f.split("*")[0].rstrip("/") if kind == "glob" else f   # a pattern: the folder it searches
                    if f.startswith(root):
                        (files if kind == "file" else names).add(f[len(root):])
                        if kind == "glob":
                            files.add(f[len(root):] + "/")
    except (OSError, ValueError, KeyError, AttributeError):
        return None
    return out


def newer(keys: Path, tree: Path, verdict: Path) -> bool:
    """Whether a step or a place's check left its record after the verdict was written: it ran in a pass that reached
    none, so what it read then says nothing of the commit judged."""
    at = verdict.stat().st_mtime_ns
    files = [f for g in ("*.step.json", "*.inputs", "*.reads") for f in keys.glob(g)]
    return any(f.stat().st_mtime_ns > at for f in [*files, *(tree / "out/places/shards").glob("*/check.json")])


def _holds(path: str, files: set[str], names: set[str], folder: str | None) -> bool:
    """Whether a step's record holds a changed file. `folder` is given for one added or gone: the deepest folder that
    was there before. It is read when the step listed that folder or read anything under it, since a declared folder is
    recorded by the files it held."""
    if path in files or any(f.endswith("/") and path.startswith(f) for f in files):
        return True
    return folder is not None and any(n == folder or n.startswith(folder + "/") for n in files | names)


def selects(old: str, new: str, keys: Path, tree: Path) -> dict[str, list[str]] | None:
    """{step: [the changed files it reads]} between two commits; {} when no step reads any; None when it is not known.
    A changed file outside NARROW that no record holds is given to the pass itself, or to its place."""
    recs = records(keys, tree)
    if recs is None:
        return None
    moved = changed(old, new, str(tree))
    had = set(subprocess.run(["git", "ls-tree", "-r", "-d", "--name-only", old], cwd=tree, capture_output=True, text=True,
                             check=True).stdout.splitlines()) if any(s != "M" for s, _ in moved) else set()
    out: dict[str, list[str]] = {}
    for status, path in moved:
        folder = None if status == "M" else next((str(d) for d in Path(path).parents if str(d) in had), ".")
        hit = [n for n, (files, names) in recs.items() if _holds(path, files, names, folder)]
        if m := re.match(r"newworld/places/([^/]+)/", path):
            hit.append(f"place {m[1]}")
        elif not hit and (not NARROW.search(path) or UNRECORDED.search(path)):
            hit.append("the pass")
        for n in hit:
            out.setdefault(n, []).append(path)
    return dict(sorted(out.items()))


def places_stale(tree: Path) -> list[str] | None:
    """The places the pass would make or check again, by its own question (`refresh --dry-run`): a place's plan reads
    part of a shared source (its people's names, its stock's rows), so its key and no file list says whether a change
    reaches it. None when the question fails."""
    r = subprocess.run([sys.executable, "-m", "tools.places", "refresh", "--dry-run"], cwd=tree, capture_output=True, text=True)
    said = r.stdout.splitlines()
    if r.returncode or not any(": current" in ln or ": to refresh" in ln for ln in said):
        return None
    return [ln.split(":")[0] for ln in said if ": to refresh" in ln]


def _opt(argv: list[str], name: str) -> str | None:
    if name not in argv:
        return None
    i = argv.index(name)
    v = argv[i + 1]
    del argv[i:i + 2]
    return v


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["reads"]:
        return 0 if any(reads(p) for p in argv[1:]) else 1
    world, keys, verdict, here = _opt(argv, "--world"), _opt(argv, "--keys"), _opt(argv, "--verdict"), Path.cwd()
    if argv[:1] == ["digest"]:
        print(digest(argv[1] if len(argv) > 1 else "HEAD", world, cwd=str(here)))
        return 0
    if argv[:1] == ["selects"] and keys and len(argv) >= 3:
        try:
            old = bool(verdict) and newer(Path(keys), here, Path(verdict))
            got = None if old else selects(argv[1], argv[2], Path(keys), here)
        except (subprocess.CalledProcessError, OSError):
            got = None
        if got is None:
            print("selects: a step's record of what it reads is missing or newer than the verdict: a pass")
            return 2
        if not got and "--places" in argv:
            stale = places_stale(here)
            if stale is None:
                print("selects: the places could not be asked: a pass")
                return 2
            got = {f"place {p}": ["what its plan or a check reads of a shared source"] for p in stale}
        for step, paths in got.items():
            print(f"selects: {step}: {' '.join(paths[:4])}{f' (and {len(paths) - 4} more)' if len(paths) > 4 else ''}")
        return 1 if got else 0
    if argv[:1] == ["stale"]:
        # the file absent (a judge older than this rule), or what it says it judges is not what COMMIT holds; with
        # --keys, a difference that no step reads leaves the pass at work alone
        f = Path(argv[1])
        was = f.read_text().split() if f.exists() else []
        if was[:1] == [digest(argv[2], world, cwd=str(here))]:
            return 1
        try:   # the same digest at its own commit: neither the world file nor the judge has moved, only the commits' files
            same = bool(keys) and len(was) > 1 and was[0] == digest(was[1], world, cwd=str(here))
            tree = Path(keys).parents[1] if keys else here
            return 1 if same and selects(was[1], argv[2], Path(keys), tree) == {} else 0
        except (subprocess.CalledProcessError, IndexError):
            return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
