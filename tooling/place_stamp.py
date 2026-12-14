#!/usr/bin/env python3
"""A change the lane check cannot judge (a place's door rows, units' positions, land or people rows) lands only when
the place's own built check, `tooling/check_my_place.sh <place>`, has passed on exactly these place files.

check_my_place.sh writes, on a green run, a stamp of the place's files as the build and its checks read them (by
content: build.checked_files); `make land` reads the stamp for each place the change touches in that way, and asks in
one line for the run when it is missing or of other files. Nothing is built or run at the landing: a stamp is read.
2026-12-08: three reds reached main because nothing held this (the door restores, the hearing chests' owners, the
raise's footing).

    place_stamp.py write <place>...      check_my_place.sh, on green
    place_stamp.py check BASE            the lane check: exit 1 with one line a place
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RISKY = re.compile(r"^newworld/places/([^/]+)/(spaces/[^/]+/refs\.jsonl|land\.jsonl|people\.jsonl|units\.jsonl)$")


def store() -> Path:
    return Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia" / "state") / "place-checked"


def canonical_row(line: str) -> str:
    """A row as the canonical form has it (tools/places/edits.py canonical): its keys in order and a land row's
    vertices sorted, so the lane check's own canonical rewrite of a place file is the same files to its stamp."""
    try:
        r = json.loads(line)
    except ValueError:
        return line.strip()
    if isinstance(r, dict) and isinstance(r.get("verts"), list):
        r = {**r, "verts": sorted(r["verts"], key=json.dumps)}
    return json.dumps(r, sort_keys=True, separators=(",", ":"))


def files_hash(place: str, root: Path = ROOT, by_bytes: bool = False, raw_rows: bool = False) -> str:
    """The place's checked files by content: a row file's rows in any order are the same files, so the lane check's
    putting them in canonical order (which moves no row) never voids a stamp. `by_bytes`: as stamps were first kept."""
    sys.path.insert(0, str(root))
    from tools.places import build as B
    pdir = root / "newworld" / "places" / place
    files = B.checked_files(pdir)
    if not by_bytes:
        for rel in files:
            if rel.endswith(".jsonl") and (pdir / rel).is_file():
                lines = [ln for ln in (pdir / rel).read_text(encoding="utf-8").splitlines() if ln.strip()]
                rows = sorted(ln.strip() if raw_rows else canonical_row(ln) for ln in lines)
                files[rel] = hashlib.sha256("\n".join(rows).encode()).hexdigest()
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:20]


def stamped(place: str, root: Path = ROOT) -> bool:
    # the canonical form first; then the stamps written before it (rows as written, or the files' bytes)
    return any((store() / f"{place}.{files_hash(place, root, **k)}").exists()
               for k in ({}, {"raw_rows": True}, {"by_bytes": True}))


def rows_of(place: str, root: Path = ROOT) -> dict[str, dict[str, str]]:
    """The checked files row by row, in canonical form: {file: {row id (or its own content): hash}}; a file that is
    not rows is one entry. What a stamp keeps, so a later refusal can say what changed since."""
    sys.path.insert(0, str(root))
    from tools.places import build as B
    pdir = root / "newworld" / "places" / place
    out: dict[str, dict[str, str]] = {}
    for rel, h in B.checked_files(pdir).items():
        f = pdir / rel
        if not (rel.endswith(".jsonl") and f.is_file()):
            out[rel] = {"": h}
            continue
        rows: dict[str, str] = {}
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                c = canonical_row(ln)
                try:
                    key = str(json.loads(ln).get("id") or "")
                except (ValueError, AttributeError):
                    key = ""
                rows[key or hashlib.sha256(c.encode()).hexdigest()[:12]] = hashlib.sha256(c.encode()).hexdigest()[:16]
        out[rel] = rows
    return out


def write(places: list[str], root: Path = ROOT) -> None:
    store().mkdir(parents=True, exist_ok=True)
    for p in places:
        (store() / f"{p}.{files_hash(p, root)}").write_text(json.dumps(
            {"place": p, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": rows_of(p, root)}))


def changed_since(place: str, root: Path = ROOT) -> str:
    """What changed since the newest check that passed for the place here: each file and the rows changed, added or
    gone; or that no check of it has passed here at all."""
    kept = sorted(store().glob(f"{place}.*"), key=lambda f: f.stat().st_mtime) if store().exists() else []
    if not kept:
        return "no check of this place has passed here (a check red for the change's own faults stamps nothing)"
    was = None
    for f in reversed(kept):
        try:
            was = json.loads(f.read_text()).get("rows")
        except (OSError, ValueError):
            continue
        if was:
            break
    if not was:
        return "the last check that passed kept no rows to compare"
    now = rows_of(place, root)
    said = []
    for rel in sorted(set(was) | set(now)):
        a, b = was.get(rel, {}), now.get(rel, {})
        if a == b:
            continue
        ch = sorted(k for k in set(a) & set(b) if a[k] != b[k])
        add, gone = sorted(set(b) - set(a)), sorted(set(a) - set(b))
        bits = [f"{n} {', '.join(x[:3])}{' ...' if len(x) > 3 else ''}" for n, x in
                (("changed", ch), ("added", add), ("gone", gone)) if x]
        said.append(f"{rel}: {'; '.join(bits) or 'changed'}")
    return "since the last check that passed: " + (" | ".join(said[:4]) or "nothing the check reads")


def failures(shards: Path, place: str) -> dict[str, set[str]]:
    """{check: its finding lines} of a place's last built check (check_failures/<check>.txt)."""
    d = shards / place / "check_failures"
    return {f.stem: {ln.strip() for ln in f.read_text().splitlines() if ln.strip()} for f in sorted(d.glob("*.txt"))} if d.is_dir() else {}


def new_reds(place: str, root: Path = ROOT, main_out: Path | None = None) -> tuple[list[str], list[str]]:
    """(reds this lane's check shows that main's own last check of the place does not, reds main shows too): a red
    already on main is another lane's to cure and never stops this one (2026-12-08: a helper's batch could not land
    for two Helstrom reds already on main and owned by another lane)."""
    main_out = main_out or Path(os.environ.get("READY_TREE") or Path.home() / ".argonia" / "wt" / "ready") / "out" / "places" / "shards"
    mine, main = failures(root / "out" / "places" / "shards", place), failures(main_out, place)
    new, old = [], []
    for check, lines in mine.items():
        for ln in sorted(lines):
            (old if ln in main.get(check, set()) else new).append(f"{check}: {ln}")
    return new, old


def write_if_only_main_reds(places: list[str], root: Path = ROOT, main_out: Path | None = None) -> int:
    """A red run whose every red is already on main stamps these files as a green one would, saying what it let
    through; a red of its own refuses."""
    own = 0
    for p in places:
        new, old = new_reds(p, root, main_out)
        for o in old:
            print(f"  already on main, owned by the lane of its card: {p}: {o[:180]}")
        for n in new:
            print(f"  NEW red of this change: {p}: {n[:180]}")
        own += len(new)
    if own:
        return 1
    write(places, root)
    return 0


def service_as_built(s: dict) -> dict:
    """A person's service as the build reads it (tools/places/people.py): never its words; a trainer's level and skill
    (taken from its words where the row has none, as the build takes them: trainer_of)."""
    s = dict(s)
    words = s.pop("detail", None)
    if s.get("kind") == "trainer" and words and not s.get("skill"):
        sys.path.insert(0, str(ROOT))
        from tools.places.people import trainer_of
        level, skill = trainer_of(words)
        s.setdefault("level", level)
        if skill:
            s["skill"] = skill
    return s


def as_built(rel: str, text: str) -> list[str]:
    """A risky file's rows as the build reads them, in canonical order: for people.jsonl each service without its words
    (a change of words alone is judged by the draft check and the services match in the lane check, never by a build)."""
    rows = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        if rel.endswith("people.jsonl"):
            try:
                r = json.loads(ln)
                r["services"] = [service_as_built(x) for x in r.get("services") or []]
                ln = json.dumps(r)
            except (ValueError, AttributeError, TypeError):
                pass
        rows.append(canonical_row(ln))
    return sorted(rows)


def _show(root: Path, rev: str, path: str) -> str | None:
    r = subprocess.run(["git", "-C", str(root), "show", f"{rev}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def risky(base: str, root: Path = ROOT) -> list[str]:
    """The places whose risky files changed against `base` in what the build reads (as_built, by content): a reworded
    service, or rows only reordered, owe no built check; a moved ref, a land row or a person's day still do."""
    out = subprocess.run(["git", "-C", str(root), "diff", "--name-only", f"{base}...HEAD"], capture_output=True, text=True).stdout
    mb = subprocess.run(["git", "-C", str(root), "merge-base", base, "HEAD"], capture_output=True, text=True).stdout.strip() or base
    places = set()
    for f in out.split():
        m = RISKY.match(f)
        if not m or m.group(1) in places:
            continue
        was, now = _show(root, mb, f), _show(root, "HEAD", f)
        if was is None or now is None or as_built(f, was) != as_built(f, now):
            places.add(m.group(1))
    return sorted(places)


def check(base: str, root: Path = ROOT) -> list[str]:
    return [f"{p}: this change touches its doors, units, land or people, and its own check has not passed on these "
            f"files ({changed_since(p, root)}): run `tooling/job_guard.sh run chk-{p} -- "
            f"tooling/check_my_place.sh {p}` on these files, then make land again"
            for p in risky(base, root) if not stamped(p, root)]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) >= 2 and argv[0] == "write":
        write(argv[1:])
        return 0
    if len(argv) >= 2 and argv[0] == "write-if-only-main-reds":
        return write_if_only_main_reds(argv[1:])
    if len(argv) == 2 and argv[0] == "check":
        bad = check(argv[1])
        for b in bad:
            print(f"place check owed: {b}")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
