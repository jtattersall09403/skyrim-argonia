#!/usr/bin/env python3
"""The no-assets guard (decision 0003): refuse game or mod files and decompiled code in the repo.

    no_assets.py --staged   files in the git index (pre-commit hook)
    no_assets.py --tree     every tracked file (the gate)
Exit 0 clean, 1 with one line per refused file.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANNED_EXT = set("esm esp esl bsa ba2 nif dds hkx tri fuz xwm wav fsb swf gfx pex seq npy lip btr bto".split())
MAGIC = [(b"Gamebryo File Format", "NIF"), (b"BSA\0", "BSA"), (b"DDS ", "DDS"),
         (b"\x57\xe0\xe0\x57", "HKX packfile"), (b"FSB5", "FSB5"), (b"TES4", "plugin record header"),
         (b"BND4", "FromSoftware BND4"), (b"DCX\0", "FromSoftware DCX")]
DECOMPILED = re.compile(r"undefined8|__thiscall|FUN_[0-9a-f]{6,}|DAT_[0-9a-f]{6,}|Ghidra [Dd]ecompiler|IDA Pro")
MAX_BYTES = 1_000_000   # over this a file is ours only by its allowlist line, or, for our own row files, by its content
# Our own row files, which grow with a place: a file name under newworld/places, and what each of its rows carries as
# text. Such a file is judged by its rows at any size over MAX_BYTES (row_faults); a model or a texture written into
# one, encoded or as its points, shows as a long row, a long unbroken word or many numbers.
ROWS = {"refs.jsonl": ("id",), "ledger.jsonl": ("src", "space", "status")}
ROW_BYTES, ROW_WORD, ROW_NUMBERS = 4096, 128, 64   # the most of 30,824 rows on 2026-12-23: 1,075 bytes, a word of 52, 21 numbers


def magic_of(head):
    """Name of the game format a file's first bytes show, else ''."""
    if head[:4] == b"RIFF" and head[8:12] == b"XWMA":
        return "XWM"
    return next((name for sig, name in MAGIC if head.startswith(sig)), "")


def allowed():
    out = set()
    for line in (HERE / "allowlist.txt").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.add(line)
    return out


def _measure(v):
    """(the longest unbroken word, how many numbers) in one parsed value."""
    if isinstance(v, str):
        return max(map(len, v.split()), default=0), 0
    if isinstance(v, dict):
        v = [*v, *v.values()]
    if isinstance(v, list):
        got = [_measure(x) for x in v]
        return max((w for w, _ in got), default=0), sum(n for _, n in got)
    return 0, int(isinstance(v, (int, float)) and not isinstance(v, bool))


def row_faults(rel, data):
    """What says a row file of ours over 1 MB is not rows of ours: its first faulty line and why; None where the file is
    of no such class, empty when every row is one."""
    must = ROWS.get(rel.rsplit("/", 1)[-1]) if rel.startswith("newworld/places/") else None
    if must is None:
        return None
    for n, line in enumerate(data.split(b"\n"), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line.decode("utf-8"))
        except ValueError:
            return [f"line {n} is no JSON row"]
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in must):
            return [f"line {n} is no row of ours (each carries {', '.join(must)} as text)"]
        word, numbers = _measure(row)
        for what, got, most in (("bytes", len(line), ROW_BYTES), ("letters in one unbroken word", word, ROW_WORD),
                                ("numbers", numbers, ROW_NUMBERS)):
            if got > most:
                return [f"line {n} holds {got} {what}, over the {most} a row of ours may hold"]
    return []


def check_file(rel, data, allow):
    """Reasons to refuse one file (its path and bytes), empty when fine."""
    why = []
    ext = rel.rsplit(".", 1)[-1].lower() if "." in rel.rsplit("/", 1)[-1] else ""
    if ext in BANNED_EXT:
        why.append(f"banned extension .{ext}")
    m = magic_of(data[:32])
    if m:
        why.append(f"{m} magic bytes")
    if len(data) > MAX_BYTES and rel not in allow:
        rows = row_faults(rel, data)
        if rows is None:
            why.append(f"over 1 MB ({len(data)} bytes) and not in allowlist.txt")
        elif rows:
            why.append(f"over 1 MB ({len(data)} bytes) and {rows[0]}")
    text = data.decode("utf-8", "ignore") if b"\0" not in data[:4096] else ""
    if ext == "md":  # prose may name the signatures in inline code; pasted code blocks still count
        text = re.sub(r"(?<!`)`[^`\n]+`(?!`)", "", text)
    # the guard and its test name the signatures on purpose; nothing else may
    if DECOMPILED.search(text) and not rel.startswith("tooling/guards/") and rel != "tooling/tests/test_no_assets.py":
        why.append("decompiler signature in text")
    return why


def git(*args, root=None):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def scan(mode, root=None):
    """List of 'path: reason' lines for the staged files or the tracked tree."""
    if mode == "staged":
        names = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z", root=root)
    else:
        names = git("ls-files", "-z", root=root)
    allow, bad = allowed(), []
    for rel in filter(None, names.decode().split("\0")):
        try:
            data = git("show", f":{rel}", root=root) if mode == "staged" else (Path(root or ".") / rel).read_bytes()
        except (subprocess.CalledProcessError, OSError):
            continue
        bad += [f"{rel}: {w}" for w in check_file(rel, data, allow)]
    return bad


def main(argv):
    if len(argv) != 2 or argv[1] not in ("--staged", "--tree"):
        print(__doc__)
        return 2
    bad = scan(argv[1][2:])
    for line in bad:
        print("no-assets REFUSED " + line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
