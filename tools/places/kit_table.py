"""The table of every kit piece the game has as a base of ours: {`ArgoniaOwn.esp:<6 hex>`: {edid, model, bounds, sig, kit,
namespace}}, one file a place under newworld/sources/own/kit_statics/ (`<namespace>.json`), read as one table by every
tool. `write` puts each row in its own place's file and touches no other place's.

    python -m tools.places.kit_table            each place's file: its pieces and its size
    python -m tools.places.kit_table split      a branch that has the one old file (kit_statics.json) after a rebase:
                                                its rows put into the places' files, the old file taken away
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "own" / "kit_statics"


def files(path: Path = FOLDER) -> list[Path]:
    """The table's files: the folder's, or the one file a test gives."""
    return sorted(path.glob("*.json")) if path.is_dir() else [path] if path.is_file() else []


def read(path: Path = FOLDER) -> dict:
    """The whole table. A key two places both took (two branches that drew from one block) is refused."""
    out: dict = {}
    for f in files(path):
        rows = json.loads(f.read_text(encoding="utf-8"))
        if twice := sorted(rows.keys() & out.keys()):
            raise SystemExit(f"kit_statics: {f.stem} and {out[twice[0]].get('namespace')} both have {len(twice)} keys, "
                             f"{twice[0]} the first: the later place gets a block of its own (kit_intake.OWN_BLOCK) and its "
                             f"pieces are taken in again")
        out.update(rows)
    return dict(sorted(out.items()))


def used(place: Path, path: Path = FOLDER) -> dict:
    """The rows of the kit pieces one place's own refs stand on: its part in the table, never another place's."""
    keys = {k.decode() for f in (place / "spaces").rglob("refs.jsonl")
            for k in re.findall(rb"ArgoniaOwn\.esp:0[EF][0-9A-F]{4}", f.read_bytes())}
    rows = read(path) if keys else {}
    return {k: rows[k] for k in sorted(keys) if k in rows}


def dumped(rows: dict) -> str:
    """A file's text: one kit piece a line, so two lanes' new pieces merge as lines."""
    return "{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(v, separators=(',', ':'))}" for k, v in sorted(rows.items())) + "\n}\n"


def write(rows: dict, path: Path = FOLDER) -> None:
    """The table written back, each row to its place's file; a path that ends in .json is one file (a test's)."""
    if path.suffix == ".json":
        path.write_text(dumped(rows))
        return
    path.mkdir(parents=True, exist_ok=True)
    by: dict[str, dict] = {f.stem: {} for f in files(path)}
    for k, v in rows.items():
        by.setdefault(v["namespace"], {})[k] = v
    for name, own in by.items():
        f, text = path / f"{name}.json", dumped(own)
        if not own:
            f.unlink()
        elif not f.exists() or f.read_text(encoding="utf-8") != text:
            f.write_text(text)


def digest(path: Path = FOLDER) -> str | None:
    """One short name for the table as it stands, for a stamp."""
    fs = files(path)
    return hashlib.sha256(b"".join(f.name.encode() + f.read_bytes() for f in fs)).hexdigest()[:16] if fs else None


def split(old: Path, path: Path = FOLDER) -> int:
    """The rows of the one old file put into the places' files, over what stands there, and the old file gone."""
    rows = json.loads(old.read_text(encoding="utf-8"))
    write({**read(path), **rows}, path)
    old.unlink()
    return len(rows)


def main(argv: list[str]) -> int:
    if argv[:1] == ["split"]:
        old = FOLDER.with_suffix(".json")
        print(f"{split(old)} pieces put into {FOLDER.name}/" if old.exists() else "no old file: nothing to split")
    for f in files():
        print(f"{f.name}: {len(json.loads(f.read_text()))} pieces, {f.stat().st_size:,} bytes")
    read()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
