#!/usr/bin/env python3
"""Repo paths named in the comments and docstrings of code and in the docs (*.md) that are not in the tree.

A path is a name under a top folder of the repo (docs/, tools/, tooling/, newworld/, ...) with a file extension or a
trailing slash (a one-capital-letter folder or file name, like P, is a placeholder). Code is read only in its comments and docstrings; docs whole. docs/archive/ and docs/research/ are history and story/
files are not read (their links have their own check); `tooling/dead_paths_allow.txt` lists paths and prefixes that
are named on purpose without being tracked (generated output, files a test makes); a line `file::path` allows the
path in that one file only.

    tooling/dead_paths.py            every tracked file (what `make guard` runs)
    tooling/dead_paths.py --changed  the files changed against HEAD
"""
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPS = ("docs", "tools", "tooling", "newworld", "plugin", "mods", "infra", "skse", "papyrus", "story", "tests")
PATH = re.compile(r"(?<![\w./~$-])((?:" + "|".join(TOPS) + r")/[A-Za-z0-9_./-]*[A-Za-z0-9_/])")
SKIP_READ = ("docs/archive/", "docs/research/", "docs/phases/research/", "story/", "plugin/", "newworld/places/", ".claude/worktrees/")
EXT = re.compile(r"\.(py|cs|sh|md|json|jsonl|js|toml|txt|yml|yaml|psc|csv)\Z")
CODE = {".py", ".cs", ".sh", ".toml"}


def allowed(root: Path = ROOT) -> list[str]:
    f = root / "tooling" / "dead_paths_allow.txt"
    if not f.exists():
        return []
    return [ln.strip() for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")]


def prose(path: Path, text: str) -> str:
    """The parts of a file whose words name paths: a doc whole, code's comments and docstrings."""
    if path.suffix == ".md":
        return text
    if path.suffix == ".py":
        out = []
        try:
            for t in tokenize.generate_tokens(io.StringIO(text).readline):
                if t.type == tokenize.COMMENT or (t.type == tokenize.STRING and t.string.lstrip("rbuRBU")[:3] in ('"""', "'''")):
                    out.append(t.string)
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
        return "\n".join(out)
    mark = "//" if path.suffix == ".cs" else "#"
    return "\n".join(ln[ln.index(mark):] for ln in text.splitlines() if mark in ln)


def dead(files: list[str], root: Path = ROOT) -> list[str]:
    every = allowed(root)
    out = []
    for rel in files:
        p = root / rel
        if rel.startswith(SKIP_READ) or not p.is_file() or p.suffix not in CODE | {".md"}:
            continue
        try:
            text = prose(p, p.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
        allow = [a.split("::", 1)[-1] for a in every if "::" not in a or a.split("::", 1)[0] == rel]
        for m in sorted(set(PATH.findall(text))):
            named = m.rstrip("/.")
            if "*" in named or re.search(r"/[A-Z]([./]|\Z)", named) or not (m.endswith("/") or EXT.search(named)) or any(named == a.rstrip("/") or named.startswith(a if a.endswith("/") else a + "/") for a in allow):
                continue
            if not (root / named).exists():
                out.append(f"{rel}: {m}")
    return out


def files_of(changed: bool, root: Path = ROOT) -> list[str]:
    cmd = ["git", "diff", "--name-only", "HEAD"] if changed else ["git", "ls-files"]
    return subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=True).stdout.split()


if __name__ == "__main__":
    bad = dead(files_of("--changed" in sys.argv))
    for b in bad:
        print("dead path " + b)
    sys.exit(1 if bad else 0)
