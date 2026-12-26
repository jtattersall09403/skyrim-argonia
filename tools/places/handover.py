"""Whether a place is ready to hand over as built: its built check is current against its files, by the consistency
stage's own rule (built_check_current here, by content, which tools/newworld/consistency reads). Run it as the last step before
returning: a change to any file the build or the checks read after the final build and check makes the check stale, and the landing is refused.

    python -m tools.places.handover --keep-tree     # this tree's green checks that stand for its files, kept for every tree
    python -m tools.places handover <place_id>      # exit 1 when the built check is stale (names the file),
                                                    # or `stock reach` flags a stock row (material reach,
                                                    # region, trade kit), or a blocker owed in a road or walk
                                                    # (newworld/places/ways_owed.jsonl) has no reason,
                                                    # or a submitted note is still open past its answer time
"""
from __future__ import annotations

import argparse
from pathlib import Path

from tools.places import build as B


def out_root(repo: Path = B.ROOT) -> Path:
    """This tree's own out/ (untracked). A lane's worktree has its own, with the main tree's shared caches linked in
    and a place it has not built judged by the main tree's check (tools/places/outlink.py)."""
    from tools.places import outlink
    return outlink.ensure(repo)


def _committed_at(root: Path, d: Path) -> float:
    """For a check made before content stamps only: when the files the build or the checks read were last
    committed (uncommitted changes: now); the time log, `edits/` and prose never count."""
    import subprocess
    import time
    rel = str(d.relative_to(root))
    only = [rel, f":(exclude){rel}/edits", f":(exclude){rel}/timelog*.jsonl", f":(exclude){rel}/*.md"]
    try:
        ct = float(subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%ct", "--", *only],
                                  capture_output=True, text=True, timeout=30).stdout.strip() or 0)
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", *only],
                               capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        return time.time()
    return time.time() if dirty or not ct else ct


KEPT_CHECKS = 12


def keep_by_content(shard: Path, report: dict) -> None:
    """A current check is kept under checks/<key of the content it was built from>.json (written once, when the
    check reads itself current at its end, and whenever a tree finds it current): each tree is then judged by the
    check of its own content, so a build from another tree with other place files never makes this tree's check
    stale, and one from identical files counts. The newest KEPT_CHECKS are kept."""
    import hashlib
    import json
    key = hashlib.sha256(json.dumps(report.get("stamp"), sort_keys=True).encode()).hexdigest()[:20]
    d = shard / "checks"
    p = d / f"{key}.json"
    try:
        if not p.exists():
            d.mkdir(parents=True, exist_ok=True)
            tmp = p.with_name(f".{p.name}.tmp")
            tmp.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
            tmp.replace(p)
        for old in sorted(d.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True)[KEPT_CHECKS:]:
            old.unlink(missing_ok=True)
    except OSError:
        pass   # a read-only out/: the check itself still stands



KEPT_FILES = ("plan.json", "world.json", "problems.json", "files.json", "code.json", "keyparts.json", "formids.sha", "key.txt", "check.json")
KEPT_A_PLACE = 2      # the newest content of each place whose checks are kept for every tree (its plan is about 10 MB)


def store() -> Path:
    """Where a place's built check, with the plan it read, is kept for every tree, by the content it was made of. A lane's
    out/ goes with its worktree: on 26 December 2026 five places read 27 of 27 in lanes that had landed, and main knew
    nothing of it."""
    import os
    state = Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia/state")
    return Path(os.environ.get("ARGONIA_BUILT_CHECKS") or state / "built-checks")


def kept_shards(pid: str) -> list[Path]:
    """The kept shards of a place, the newest first (<store>/<key>/places/shards/<place>, laid out as an out/)."""
    return sorted((p.parent for p in store().glob(f"*/places/shards/{pid}/check.json")),
                  key=lambda d: (d / "check.json").stat().st_mtime, reverse=True)


def keep_for_all(shard: Path, report: dict) -> None:
    """A green check that stands for its tree's files, copied with its plan into the store; a red one is never kept."""
    import hashlib
    import json
    import os
    import shutil
    if not report.get("results") or any(not (v or {}).get("ok", True) for v in report["results"].values()):
        return
    if not all((shard / f).exists() for f in ("plan.json", "world.json", "problems.json", "files.json", "key.txt")):
        return
    if (shard / "key.txt").read_text() != (report.get("stamp") or {}).get("plan_key"):
        return                                           # the plan on the disk is not the one the check read
    key = hashlib.sha256((shard.name + json.dumps(report["stamp"], sort_keys=True)).encode()).hexdigest()[:20]
    home, pid = store() / key, shard.name
    try:
        if not home.exists():
            tmp = store() / f".{key}.{os.getpid()}"
            (d := tmp / "places/shards" / pid).mkdir(parents=True)
            for f in KEPT_FILES[:-1]:
                if (shard / f).exists():
                    shutil.copyfile(shard / f, d / f)
            (d / "check.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
            tmp.rename(home)
        for old in kept_shards(pid)[KEPT_A_PLACE:]:
            shutil.rmtree(old.parents[2], ignore_errors=True)
    except OSError:
        pass   # a full or read-only disk: the tree's own check still stands


def keep_tree(root: Path) -> list[str]:
    """Every green check of the tree's own out/ that stands for its files as they are now, kept for every tree: the
    landing's last look at a lane before its worktree goes (tooling/land.sh)."""
    out = root / "out"
    return [f.parent.name for f in sorted((out / "places/shards").glob("*/check.json"))
            if (root / "newworld/places" / f.parent.name).is_dir() and current_check(root, out, f.parent.name)[1]]


def red_under_old_code(report: dict, stamp: dict) -> bool:
    """A stored red is judged again whenever any of check.py changed: a red may come from a path of the checks no
    single check's own key covers (a partial recheck judging accepted rows of checks it had not run), and a red is
    rare enough that judging it again costs little. A green check keeps its per-check keys."""
    from tools.places import check as C
    red = any(not (v or {}).get("ok", True) for v in (report.get("results") or {}).values())
    return red and stamp.get("check_code") != C.check_code_key()

def current_check(root: Path, out: Path, pid: str) -> tuple[dict | None, bool, str]:
    """(the built check that stands for the place as this tree has it, current, a line saying so): by content, every
    file the build and the checks read unchanged, and the code and records the plan stands on (check.stamp_stale);
    file times never count, and files no build or check reads (the time log, `edits/`) never make it stale. The
    shard's check.json is the newest build's; a check kept by content (checks/<key>.json) of another tree's build
    with the same place files stands as well, so a build from a tree with other files never makes this one stale.
    The line names what changed."""
    import json
    from tools.places import check as C, outlink
    own = outlink.place_out(out, pid) == out
    shard = outlink.place_out(out, pid) / "places/shards" / pid
    chk = shard / "check.json"
    pdir = root / "newworld/places" / pid

    def of_another() -> dict | None:
        """A check another tree made of these same files, from the store."""
        for d in kept_shards(pid):
            try:
                k = json.loads((d / "check.json").read_text())
            except (OSError, ValueError):
                continue
            if k.get("stamp") and not C.stamp_stale(k["stamp"], pdir, d) and not red_under_old_code(k, k["stamp"]):
                return k
        return None
    another = "built check current: a check another tree made of these same files (by content) stands"
    if not chk.exists():
        if k := of_another():
            return k, True, another
        return None, False, f"built check NOT CURRENT: {pid} has no built check; build and check it after the last edit"
    report = json.loads(chk.read_text())
    stamp = report.get("stamp")
    if stamp is None:   # a check made before content stamps: no rebuild for that alone; its next check stamps it
        ok = chk.stat().st_mtime >= _committed_at(root, root / "newworld/places" / pid)
        return report, ok, (f"built check {'current' if ok else 'NOT CURRENT'}: made before content stamps, so judged "
                            f"by the place files' last commit until its next check stamps it by content")
    why = C.stamp_stale(stamp, pdir, shard)
    if not why and red_under_old_code(report, stamp):
        why = ["a check is red and the check code changed since: judged again"]
    if not why:
        if own:   # never write into another tree's out/
            keep_by_content(shard, report)
            keep_for_all(shard, report)
        return report, True, "built check current: every file the build and the checks read is as it was checked (by content)"
    for kept in sorted((shard / "checks").glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True):
        try:
            k = json.loads(kept.read_text())
        except (OSError, ValueError):
            continue
        if k.get("stamp") and not C.stamp_stale(k["stamp"], pdir, shard) and not red_under_old_code(k, k["stamp"]):
            return k, True, ("built check current: a check built from these same files (by content) stands, though "
                             "another tree built the place since")
    if k := of_another():
        return k, True, another
    return report, False, (f"built check NOT CURRENT: {'; '.join(why[:8])}{f' (and {len(why) - 8} more)' if len(why) > 8 else ''}: "
                           f"build and check again (`python -m tools.places refresh {pid}`)")


def code_only_stale(report: dict | None, root: Path, out: Path, pid: str) -> bool:
    """True when the built check is stale only because code or shared records changed (check.CODE_ONLY): every file of
    the place itself is as it was checked. Such a check is owed a refresh (`python -m tools.places refresh`), not
    failed; the deploy still refuses any check that did not read the exact plugin it sends."""
    from tools.places import check as C, outlink
    stamp = (report or {}).get("stamp")
    if not stamp:
        return False
    why = C.stamp_stale(stamp, root / "newworld/places" / pid, outlink.place_out(out, pid) / "places/shards" / pid)
    return bool(why) and all(w.startswith(C.CODE_ONLY) for w in why)


def main_owes(root: Path, out: Path, pid: str, base: str = "origin/main") -> bool:
    """True in a lane's worktree that has not built the place and has not changed its files since it forked from `base`: the main
    tree's check of it is stale because main moved (a place landing whose built check has not reached main's out/
    yet), not because of this lane. The check is owed by main, never this lane's failure; main's own gate judges it."""
    import subprocess
    from tools.places import outlink
    if outlink.main_tree(root) is None or outlink.place_out(out, pid) == out:
        return False
    rel = f"newworld/places/{pid}"
    git = ["git", "-C", str(root)]
    fork = subprocess.run([*git, "merge-base", base, "HEAD"], capture_output=True, text=True).stdout.strip()
    # the lane's own commits leave the place as it was where the lane forked (main may have moved on since)
    same = bool(fork) and subprocess.run([*git, "diff", "--quiet", fork, "HEAD", "--", rel], capture_output=True).returncode == 0
    clean = not subprocess.run([*git, "status", "--porcelain", "--", rel], capture_output=True, text=True).stdout.strip()
    return same and clean


def built_check_current(root: Path, out: Path, pid: str) -> tuple[bool, str]:
    """(current, a line saying so): current_check without the check itself."""
    _, ok, line = current_check(root, out, pid)
    return ok, line


def main(argv: list[str]) -> int:
    if argv == ["--keep-tree"]:
        print(f"built checks kept for every tree: {', '.join(keep_tree(B.ROOT)) or 'none'}")
        return 0
    ap = argparse.ArgumentParser(prog="python -m tools.places handover", description=__doc__.split("\n\n")[0])
    ap.add_argument("place_id")
    ap.add_argument("--places-dir", default=str(B.PLACES))
    a = ap.parse_args(argv)
    root = Path(a.places_dir).resolve().parents[1]
    ok, line = built_check_current(root, out_root(root), a.place_id)
    print(line)
    reach_ok, reach_line = stock_reach(a.place_id)
    print(reach_line)
    log_ok, log_line = timelog_marked(Path(a.places_dir) / a.place_id)
    print(log_line)
    from tools.places import ways
    ways_ok, ways_line = ways.handover_line(a.place_id, Path(a.places_dir))
    print(ways_line)
    notes_ok, notes_line = notes_answered(a.place_id, Path(a.places_dir))
    print(notes_line)
    return 0 if ok and reach_ok and log_ok and ways_ok and notes_ok else 1


def notes_answered(pid: str, places: Path) -> tuple[bool, str]:
    """(passes, a line saying so): no note the owner submitted has stayed unanswered past notes.ANSWER_HOURS; each
    late one is named, so a hold on his work cannot sit unseen."""
    from tools.places import notes
    late = notes.overdue(pid, places)
    if not late:
        return True, "notes: every submitted note answered in time"
    return False, ("notes FAILS: " + "; ".join(f"{n['id']} (submitted {n.get('sent_at') or n.get('at')}): "
                                                f"\"{str(n.get('text', ''))[:80]}\"" for n in late)
                   + f" not answered within {notes.ANSWER_HOURS:g} hours: land the change on main now, over his open "
                   "session, and close it with `notes done`")


def timelog_marked(d: Path) -> tuple[bool, str]:
    """(passes, a line saying so): a place whose time log has commands (tools/places/timelog.py) has phase markers too,
    one for each step of the order of work the draft did. A place with no log passes (drafted before the log)."""
    from tools.places import timelog
    rows = timelog.load_dir(d)
    if not rows:
        return True, "time log: none (drafted before the log)"
    phases = {r["name"] for r in rows if r.get("t") == "phase"}
    if any(r.get("t") == "cmd" for r in rows) and not phases:
        return False, "time log FAILS: commands logged but no phase marked; `python -m tools.places timelog <place> phase \"<step>\"` at each step (place-system)"
    op = [r for r in rows if r.get("t") == "pass"][-1:]
    if op and op[0].get("edge") == "start":
        return True, (f"time log: pass {op[0].get('what')!r} is still open; end it (`timelog <place> pass end`) and put "
                      f"`timelog <place> report --md` in the hand-back")
    return True, f"time log: {len(rows)} rows, {len(phases)} phases marked"


def stock_reach(pid: str) -> tuple[bool, str]:
    """(passes, a line saying so): every stock row's material is one the place reaches (tools/places/stock/reach.py;
    docs/design/items.md). A place with no stock source passes."""
    from tools.argonia_world import db
    from tools.newworld import frame
    from tools.places.stock import reach
    doc = reach.load_source(pid)
    if not doc:
        return True, "stock reach: no stock source yet"
    bad = reach.flagged(db.open(frame.ROOT), pid, doc)
    if not bad:
        return True, "stock reach: every stock row fits the place's reach, its region and its holder's trade kit"
    return False, (f"stock reach FAILS: {len(bad)} stock row(s) flagged by the material reach, region or trade kit "
                   f"rules (`python -m tools.places stock reach {pid}` lists them with their rules)")


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
