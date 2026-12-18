"""Directions reworded for the relief (owner #128 item 73), the old wording kept beside the new so one command puts
the old ones back.

The store (story/data/directions_relief.json) is a list of rows {file, key, old, new}: `file` a repo path; `key` a
talk TSV row number (1-based, text in the last column), a quest-lines `topic#info#line`, or a quest record
`stage:<id>:journalText`.

  python3 -m tools.questform.directions_store undo [--root DIR]   the old wording back in every row's file
  python3 -m tools.questform.directions_store redo [--root DIR]   the relief wording back
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STORE = "story/data/directions_relief.json"


def _swap(root: Path, row: dict, want: str, have: str) -> bool:
    """Put `want` where `have` stands; True when the file then holds `want`."""
    p = root / row["file"]
    text = p.read_text(encoding="utf-8")
    key = row["key"]
    if p.suffix == ".tsv":
        lines = text.split("\n")
        i = int(key) - 1
        cols = lines[i].split("\t")
        if cols[-1] == want:
            return True
        if cols[-1] != have:
            return False
        cols[-1] = want
        lines[i] = "\t".join(cols)
        p.write_text("\n".join(lines), encoding="utf-8")
        return True
    if p.suffix == ".json":
        d = json.loads(text)
        topic, info, line = key.split("#")
        ls = d[topic]["infos"][int(info)]["lines"]
        if ls[int(line)] == want:
            return True
        if ls[int(line)] != have:
            return False
        ls[int(line)] = want
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return True
    # a quest record (yaml): the text replaced in place, so the file's layout is kept
    if want in text and have not in text:
        return True
    if text.count(have) != 1:
        return False
    p.write_text(text.replace(have, want), encoding="utf-8")
    return True


def run(root: Path, undo: bool) -> int:
    rows = json.loads((root / STORE).read_text(encoding="utf-8"))
    bad = [r for r in rows if not (_swap(root, r, r["old"], r["new"]) if undo else _swap(root, r, r["new"], r["old"]))]
    for r in bad:
        print(f"not as stored: {r['file']} {r['key']}", file=sys.stderr)
    print(f"{'undone' if undo else 'redone'} {len(rows) - len(bad)} of {len(rows)}")
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["undo", "redo"])
    ap.add_argument("--root", default=str(REPO))
    a = ap.parse_args(argv)
    return run(Path(a.root), a.cmd == "undo")


if __name__ == "__main__":
    sys.exit(main())
