#!/usr/bin/env python3
"""The no-assets guard (decision 0003): refuse game or mod files and decompiled code in the repo.

    no_assets.py --staged       files in the git index (pre-commit hook)
    no_assets.py --since BASE   what a branch adds to BASE: every file each of its commits wrote (one deleted by a later
                                commit too, since history keeps it), and every changed or untracked file not ignored (the
                                landing). The whole tree instead where BASE is not known here, or the guard or its
                                allowlist is among what changed
    no_assets.py --tree         every tracked file (the deploy check)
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
RULES = ("tooling/guards/no_assets.py", "tooling/guards/allowlist.txt")   # a change of these judges every file again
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


def _names(out):
    return [n for n in out.decode("utf-8", "surrogateescape").split("\0") if n]


def written(base, root=None):
    """(path, blob) of every file each commit of base..HEAD wrote, against each of its parents."""
    out = _names(git("log", "-m", "--format=", "--raw", "-z", "--no-abbrev", "--no-renames", "--diff-filter=d", f"{base}..HEAD", root=root))
    # with -z: ":<modes> <old blob> <new blob> <status>", then the path; a submodule's row (160000) names no file
    return sorted({(path, row.split()[3]) for row, path in zip(out[::2], out[1::2]) if row.split()[1] != "160000"})


def scan_since(base, root=None):
    """The refusals of what a branch adds to `base`, committed or not."""
    top = Path(git("rev-parse", "--show-toplevel", root=root).decode().strip())
    try:
        git("rev-parse", "-q", "--verify", f"{base}^{{commit}}", root=top)
    except subprocess.CalledProcessError:
        return scan("tree", top)
    rows = written(base, top)
    loose = _names(git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=d", "HEAD", root=top)) \
        + _names(git("ls-files", "-z", "-o", "--exclude-standard", root=top))
    whole = scan("tree", top) if any(p in RULES for p in [*(p for p, _ in rows), *loose]) else []
    return sorted({*whole, *_judge_blobs(rows, top), *scan("staged", top), *_judge_files(loose, top)})


def _judge_blobs(rows, root):
    if not rows:
        return []
    allow, bad = allowed(), []
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        for rel, blob in rows:
            p.stdin.write(blob.encode() + b"\n")
            p.stdin.flush()
            head = p.stdout.readline().split()
            if len(head) != 3:
                bad.append(f"{rel}: its content ({blob}) could not be read, so it is not known to be ours")
                continue
            data = p.stdout.read(int(head[2]))
            p.stdout.read(1)
            bad += [f"{rel}: {w}" for w in check_file(rel, data, allow)]
        p.stdin.close()
    return bad


def _judge_files(names, root):
    allow, bad = allowed(), []
    for rel in names:
        try:
            data = (Path(root) / rel).read_bytes()
        except OSError:
            continue
        bad += [f"{rel}: {w}" for w in check_file(rel, data, allow)]
    return bad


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
    if len(argv) == 3 and argv[1] == "--since":
        bad = scan_since(argv[2])
    elif len(argv) == 2 and argv[1] in ("--staged", "--tree"):
        bad = scan(argv[1][2:])
    else:
        print(__doc__)
        return 2
    for line in bad:
        print("no-assets REFUSED " + line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
