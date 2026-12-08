"""Accept a built check's finding after looking, as one row of the place's `draft.accepted_checks` (place.json).

    python -m tools.places accept <place> --check <check> --ids <ref id> [<ref id>...] --why "<what was seen>" [--still FILE]

A check that judges from a still (check.WITH_STILL: footing) takes the still that was looked at: it is copied into
~/.argonia/state/accepted-stills/<place>/ under its content's hash and that absolute path is written, so the entry
holds wherever the place is checked (a lane's worktree, the shared test's tree, main). `faults(place_dir)` is the same
rule read statically: the lane check runs it on every changed place in seconds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

STILLS = Path(os.environ.get("ARGONIA_ACCEPTED_STILLS", Path.home() / ".argonia" / "state" / "accepted-stills"))


def keep_still(place: str, src: Path) -> Path:
    """The still copied under its hash into the shared folder (written whole, then moved into place)."""
    data = src.read_bytes()
    dst = STILLS / place / f"{hashlib.sha256(data).hexdigest()[:16]}{src.suffix.lower()}"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + ".part")
        tmp.write_bytes(data)
        os.replace(tmp, dst)
    return dst


def still_fault(row: dict) -> str:
    """Why an accepted row's still does not hold everywhere, or ''."""
    from tools.places.check import WITH_STILL
    if row.get("check") not in WITH_STILL:
        return ""
    s = str(row.get("still") or "")
    p = Path(s).expanduser()
    if not s:
        return "it names no still"
    if not p.is_absolute() or STILLS.resolve() not in p.resolve().parents:
        return f"its still {s} is not under {STILLS} (python -m tools.places accept copies it there)"
    if not p.is_file():
        return f"its still {s} is missing"
    return ""


def faults(place_dir: Path) -> list[str]:
    try:
        place = json.loads((place_dir / "place.json").read_text())
    except (OSError, ValueError):
        return []
    out = []
    for r in (place.get("draft") or {}).get("accepted_checks") or []:
        if why := still_fault(r):
            out.append(f"{place_dir.name}: accepted entry {r.get('check')} {r.get('ids')}: {why}")
    return out


def main(argv: list[str]) -> int:
    from tools.places import build as B
    from tools.places.check import ACCEPTABLE, WHY_WORDS, WITH_STILL
    ap = argparse.ArgumentParser(prog="python -m tools.places accept")
    ap.add_argument("place")
    ap.add_argument("--check", required=True, choices=ACCEPTABLE)
    ap.add_argument("--ids", nargs="+", required=True)
    ap.add_argument("--why", required=True)
    ap.add_argument("--still")
    a = ap.parse_args(argv)
    if len(a.why.split()) < WHY_WORDS:
        raise SystemExit(f"accept: the reason is a sentence of at least {WHY_WORDS} words saying what was seen")
    row = {"check": a.check, "ids": a.ids, "why": a.why}
    if a.check in WITH_STILL:
        if not a.still or not Path(a.still).is_file():
            raise SystemExit(f"accept: a {a.check} finding is accepted from the still that was looked at (--still FILE)")
        row["still"] = str(keep_still(a.place, Path(a.still)))
    pj = Path(B.PLACES) / a.place / "place.json"
    place = json.loads(pj.read_text())
    rows = place.setdefault("draft", {}).setdefault("accepted_checks", [])
    rows[:] = [r for r in rows if not (r.get("check") == a.check and sorted(map(str, r.get("ids") or [])) == sorted(a.ids))]
    rows.append(row)
    tmp = pj.with_name(pj.name + ".tmp")
    tmp.write_text(json.dumps(place, indent=1, ensure_ascii=False) + "\n")
    os.replace(tmp, pj)
    print(json.dumps(row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
