#!/usr/bin/env python3
"""A change to an input every place's built check stands on (the build's code, the stock tables and scale, the
travel, the checks' code) lands only with the proving places (PROVING: one large, one small) checked again in the lane, or with the input kept out of the
stamp (a check-only table in a file the build never reads). Otherwise every place's check on main stops standing for
its inputs and the shared test goes red on all of them at once.

    python3 tooling/every_place_stamp.py check [path ...]   exit 1 naming each place the change makes stale

Each place's check is judged by content (tools/places/handover.current_check): the lane's own built check where the
lane built the place, else the shared test's (READY_TREE, ~/.argonia/wt/ready). Only a staleness from code or the
plan's key counts (a place's own file changes are its own lane's draft check), and only when this change touches
code or a shared source, so a place already stale on main never blocks an unrelated lane.

A code staleness is judged against the lane's own change, never main's movement: the lane's own diff of the shared
code and sources against its merge-base (its `git patch-id`, unchanged by a rebase) is recorded beside each place's
check when check_my_place passes it (`record`). A rebase that brings only other lanes' landed code leaves that id as
it was, so the check stands (their code was judged by their own lane check and is judged again by the shared test);
an edit of the lane's own to shared code changes the id, and the places it can reach are owed once more.

    python3 tooling/every_place_stamp.py record <place> ...   after a green check_my_place
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# a change to the build's or the checks' own code is proved in the lane on one large place and one small, the places
# tooling/place_set.py hands check_my_place; the shared test, after the landing, builds and checks every place (the
# lane is never made to wait an hour for all seven)
PROVING = ("helstrom", "outpost-m6-m66")
CHECK_CODE = ("tools/places/check.py", "tools/places/footing.py", "tools/places/footing_calibration.json")
SHARED = ("tools/places/", "newworld/sources/stock/", "newworld/sources/travel/", "newworld/sources/people/lookups.json",
          "newworld/sources/ground_textures.json", "tools/newworld/world/", "newworld/story/data/db/")


def touches_shared(paths: list[str], root: Path = REPO, base: str = "origin/main") -> bool:
    """Whether the change touches what another place's build or check reads: a place tool's module only when a
    proving place's build or checks loaded it (`reached_modules`; a kit intake or a look-room module never loads there); a
    world table only when a row it changed belongs to a place the change does not own (a place's own rows in
    `place_note.jsonl` reach no other place's verdict); any other shared source always."""
    own = {p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.count("/") >= 3}
    reached = None
    for p in paths:
        if not p.startswith(SHARED) or "/tests/" in p:
            continue
        if p.startswith("tools/places/") and p.endswith(".py"):
            reached = reached if reached is not None else (reached_modules(root) or {p})
            if p in reached:
                return True
            continue
        if p.startswith("newworld/story/data/db/") and p.endswith(".jsonl"):
            if table_places(p, root, base) - own:
                return True
            continue
        return True
    return False


def reached_modules(root: Path = REPO) -> set[str] | None:
    """Every tools/places module a green build, check, refresh or draft check of each proving place loaded
    (`tools/places/__main__.note_modules`, in the state folder; a verb loads the same code for every place but the
    kit-built ones), or None when nothing is recorded yet."""
    import json
    f = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "place-modules.json"
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError):
        return None
    verbs = {v for p in PROVING for v in (d.get(p) or {})}
    if not {"build", "check"} <= verbs or not all(d.get(p) for p in PROVING):
        return None     # no build and check recorded among the proving places: every module counts
    return {m for p in PROVING for mods in d[p].values() for m in mods}


def table_places(path: str, root: Path = REPO, base: str = "origin/main") -> set[str]:
    """The places whose rows a change to a world table added, removed or rewrote ({"?"} when a row names none)."""
    import json
    old = subprocess.run(["git", "-C", str(root), "show", f"{base}:{path}"], capture_output=True, text=True).stdout
    f = root / path
    new = f.read_text() if f.exists() else ""
    a, b = set(old.splitlines()), set(new.splitlines())
    out = set()
    for ln in a ^ b:
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        out.add(str(r.get("place_id") or (r.get("id") if path.endswith("/place.jsonl") else None) or "?"))
    return out


def changes_check_code(paths: list[str]) -> bool:
    """Whether the change edits the checks' own code (a stale check from it is this change's to make current)."""
    return any(p in CHECK_CODE or p.startswith("tools/places/footing") for p in paths)


# a place folder's notes: the walk's ledgers and trials, the time log, the owner's saves, prose; no build or check reads
# them, so a change to them owes no place's check (their data is parsed by the lane check all the same)
NOTES = re.compile(r"^(edits/|timelog|walk-faults\.jsonl$|walks\.jsonl$|walk-trials-|STATE|ledger\.jsonl$)|\.md$")


def place_reads(path: str) -> bool:
    """Whether a file under newworld/places/<place>/ is read by the place's build or its checks (not one of its notes)."""
    parts = path.split("/")
    return len(parts) > 3 and not NOTES.search("/".join(parts[3:]))


def owed_places(paths: list[str], root: Path = REPO) -> list[str]:
    """The places a change's own check builds and checks, and the only ones the lane check asks to stand: every place
    whose files changed, plus the proving places when the change touches what every place's build or check reads
    (tooling/check_my_place.sh takes its places from here through place_set.py)."""
    own = {p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.count("/") >= 3 and place_reads(p)}
    own = {p for p in own if (root / "newworld/places" / p).is_dir()}
    if touches_shared(paths, root):
        own |= set(PROVING)
    return sorted(own)


LANE_CODE = "lane-code.txt"   # beside a place's check in the lane's own out/: the lane's shared-code patch id


def lane_code_id(root: Path = REPO, base: str | None = None) -> str:
    """The lane's own change to the shared code and sources, as a stable patch id of its diff (the work tree
    included) against its merge-base with main; "" when the lane changes none of it. A rebase onto commits of other
    lanes leaves it as it was."""
    base = base or os.environ.get("GATE_BASE", "origin/main")
    git = ["git", "-C", str(root)]
    mb = subprocess.run([*git, "merge-base", base, "HEAD"], capture_output=True, text=True).stdout.strip()
    if not mb:
        return "?"
    diff = subprocess.run([*git, "diff", mb, "--", *SHARED, ":(exclude)*/tests/*"], capture_output=True).stdout
    if not diff.strip():
        return ""
    pid = subprocess.run(["git", "patch-id", "--stable"], input=diff, capture_output=True).stdout.split()
    return pid[0].decode() if pid else "?"


def record(places: list[str], root: Path = REPO) -> None:
    lid = lane_code_id(root)
    for p in places:
        sh = root / "out/places/shards" / p
        if sh.is_dir():
            (sh / LANE_CODE).write_text(lid + "\n")


def lanes_code_as_checked(root: Path, pid: str, lid: str) -> bool:
    """Whether the lane's own shared code is as it was when this place's check was made: nothing of its own, or the
    patch id recorded at the check is the lane's now."""
    if lid == "":
        return True
    f = root / "out/places/shards" / pid / LANE_CODE
    return f.exists() and f.read_text().strip() == lid


def stale(root: Path = REPO, ready: Path | None = None, paths: list[str] | None = None) -> list[str]:
    from tools.places import check as C, handover
    ready = ready or Path(os.environ.get("READY_TREE", Path.home() / ".argonia/wt/ready"))
    shards = ready / "out/places/shards"
    if not shards.is_dir():
        return []
    bad = []
    owed = set(owed_places(paths, root)) if paths is not None else set(PROVING)   # the set check_my_place checks
    lid = None
    for sh in sorted(p for p in shards.iterdir() if (p / "check.json").exists() and "@" not in p.name):
        pid = sh.name
        if not (root / "newworld/places" / pid).is_dir() or pid not in owed:
            continue
        out = root / "out" if (root / "out/places/shards" / pid / "check.json").exists() else ready / "out"
        _, ok, line = handover.current_check(root, out, pid)
        if not ok and out == ready / "out" and root != ready and not handover.current_check(ready, ready / "out", pid)[1]:
            # not current on main itself either (the world file changed under every place, main's code moved): main's
            # to make current (the shared test runs it again), never a block on this lane
            continue
        if not ok and out == root / "out" and any(c in line for c in C.CODE_ONLY):
            # the lane's own check, stale only by code: stale by the lane's own edit, or only by others' landings?
            lid = lane_code_id(root) if lid is None else lid
            if lid != "?" and lanes_code_as_checked(root, pid, lid):
                print(f"every place's check: {pid}: the code moved only by other lanes' landings since this lane's "
                      "check (its own shared-code change is as checked): stands")
                continue
        if not ok and C.PLAN_CODE_CHANGED in line:
            bad.append(f"{pid}: {line}")
        elif not ok and C.CHECK_CODE_CHANGED in line and (paths is None or changes_check_code(paths)):
            # a check's code changed on main before this change (the shared test is checking every place again):
            # main's to make current, never a block on a lane that does not touch the checks
            bad.append(f"{pid}: {line}")
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"]:
        record(argv[1:])
        return 0
    if argv[:1] != ["check"]:
        print(__doc__)
        return 2
    paths = argv[1:]
    if paths and not touches_shared(paths):
        return 0
    bad = stale(paths=paths or None)
    for b in bad:
        print(f"every place's check: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.path.insert(0, str(REPO))
    sys.exit(main(sys.argv[1:]))
