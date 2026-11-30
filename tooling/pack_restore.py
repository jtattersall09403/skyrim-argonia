#!/usr/bin/env python3
"""Lay back the reached files a cut removed from staged rows (tooling/pack_cut.py --missing names them).

Each row is staged again into a scratch folder (stack.py stage --only ROW --into DIR: the row's own install rules),
the missing files alone are copied into the row's staged folder, and the scratch is deleted. The staged record is
not touched: the files are the ones it already lists. A row is done when none of its listed files is missing, so a
stopped run carries on where it stopped.

    pack_restore.py LIST.json [--rows ROW ...] [--skip ROW ...]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
STACK = HOME / ".argonia" / "stack"
REPO = Path(__file__).resolve().parents[1]


def index(root: Path) -> dict[str, Path]:
    """Every file under a mod folder by its data path, lower case with backslashes."""
    return {str(p.relative_to(root)).replace("/", "\\").lower(): p for p in root.rglob("*") if p.is_file()}


def restore(row: str, keys: list[str], scratch: Path, reserve: int) -> tuple[int, list[str]]:
    mod = STACK / "MO2" / "mods" / row
    have = index(mod)
    want = [k for k in keys if k.lower() not in have]
    if not want:
        return 0, []
    shutil.rmtree(scratch, ignore_errors=True)
    r = subprocess.run([sys.executable, str(REPO / "infra/gpu-box/stack.py"), "stage", "--only", row, "--into", str(scratch),
                        "--reserve-gb", str(reserve)], capture_output=True, text=True)
    src = scratch / "MO2" / "mods" / row
    if not src.is_dir() or f"staged {row}" not in r.stdout + r.stderr:   # the steps after the row (aliases) need the whole stack
        shutil.rmtree(scratch, ignore_errors=True)
        return 0, [f"{row}: stage failed: {(r.stdout + r.stderr).strip().splitlines()[-1:]}"]
    got, n, bad = index(src), 0, []
    for k in want:
        p = got.get(k.lower())
        if p is None:
            bad.append(f"{row}: {k} is not in the row as staged")
            continue
        dst = mod / p.relative_to(src)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
        n += 1
    shutil.rmtree(scratch, ignore_errors=True)
    return n, bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("listing")
    ap.add_argument("--rows", nargs="*")
    ap.add_argument("--skip", nargs="*", default=[])
    ap.add_argument("--reserve-gb", type=int, default=6)
    a = ap.parse_args(argv)
    gone = json.loads(Path(a.listing).read_text())
    bad, total = [], 0
    for row, keys in gone.items():
        if (a.rows and row not in a.rows) or row in a.skip:
            continue
        n, b = restore(row, keys, HOME / ".argonia" / "scratch" / f"restore-{row}", a.reserve_gb)
        total += n
        bad += b
        print(f"{row}: {n} laid back of {len(keys)} listed" + (f"; {len(b)} not found" if b else ""), flush=True)
    for b in bad[:40]:
        print("  " + b)
    print(f"{total} files laid back; {len(bad)} faults")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
