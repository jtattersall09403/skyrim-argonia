#!/usr/bin/env python3
"""A landing never undoes another lane's work unseen: a file it brings back to a version main left in the last two days, or
deletes though main changed it in those days, is refused until a commit message of the lane says so.

    python3 tooling/guards/undoes.py [base]        base: origin/main

A tree saved from an older main and committed over a newer one looks like the lane's own change to every other check
(a6ccda761, 2026-12-24: 27 files of two lanes gone back or deleted under a commit on place records). What is undone on purpose
is said by a line `Undoes: <path, or folder/> - <why>` in a commit message of the lane. Files a tool writes again are not read.
"""
from __future__ import annotations

import collections
import re
import subprocess
import sys

DAYS = 2      # of 2,400 commits of 11 to 25 December, 67 bring back or delete within this, a6ccda761 among them
WRITTEN = re.compile(r"^newworld/places/(formid_blocks\.json|copyids\.json|[^/]+/(formids(\.\d+)?\.json|timelog\.jsonl))$"
                     r"|^newworld/story/(data/db/|(quests|scenes)/formids\.json$)|^story/design/world/")


def git(*a: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=off", *a], capture_output=True, text=True, check=True).stdout


def rows(raw: str):
    """(old blob, new blob, status, path) of each change in git's raw listing."""
    for line in raw.splitlines():
        if line.startswith(":"):
            head, path = line.split("\t", 1)
            _, _, old, new, status = head.split()
            yield old, new, status[0], path


def said(messages: str, path: str) -> bool:
    words = {w.strip("`'\",;:()") for w in messages.split()}
    return path in words or any(w.endswith("/") and path.startswith(w) for w in words)


def undone(base: str = "origin/main", head: str = "HEAD") -> list[tuple[str, str]]:
    """(path, what was undone) for each file the lane takes back that its messages do not speak of."""
    fork = git("merge-base", base, head).strip()
    mine = [(new, st, p) for _, new, st, p in rows(git("diff", "--raw", "--no-abbrev", "--no-renames", fork, head)) if not WRITTEN.search(p)]
    if not mine:
        return []
    since = int(git("log", "-1", "--format=%ct", base)) - DAYS * 86400
    was, last, commit = collections.defaultdict(dict), {}, ""
    for line in git("log", "--raw", "--no-abbrev", "--no-renames", f"--since={since}", "--format=@%H %s", base).splitlines():
        if line.startswith("@"):
            commit = line[1:10] + line[41:110]
        for old, _, _, p in rows(line):
            was[p].setdefault(old, commit)
            last.setdefault(p, commit)
    out, messages = [], git("log", "--format=%B", f"{base}..{head}")
    for new, st, p in mine:
        why = f"deleted, though main changed it in {last[p]}" if st == "D" and p in last else \
            f"back to its version before {was[p][new]}" if st != "D" and new in was.get(p, ()) else ""
        if why and not said(messages, p):
            out.append((p, why))
    return out


def main(argv: list[str]) -> int:
    bad = undone(*argv[:1])
    if bad:
        print("this lane undoes work of the last two days on main:")
        print("\n".join(f"  {p}: {why}" for p, why in bad))
        print("write main's version of each back (git show origin/main:<path> > <path>) and commit it by path; where it is meant, a line "
              "`Undoes: <path, or folder/> - <why>` in a commit message of the lane")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
