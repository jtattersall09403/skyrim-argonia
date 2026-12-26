#!/usr/bin/env python3
"""Bring the main tree (the tree the studio serves) level with origin/main, clearing only provably stale leftovers.

    tooling/level_main.sh [--tree DIR] [--report | --check | --line] [--auto] [--json] [--quiet]

  (no mode)  fetch, clear the stale leftovers, fast-forward to origin/main
  --report   fetch and say what a level would do; changes nothing
  --check    no fetch, no change: exit 1 when the tree holds stale leftovers a level would clear (the gate's check)
  --line     one line: whether the served tree is level (the session-start output)
  --auto     an automatic caller (land.sh, lane_commit, job end, the studio): a running job from the main tree
             defers the level to that job's end (job_guard runs it); a level that cannot be done tells an agent
             (a notice in state/notices.jsonl, read by the tick)
  --json     a last line of JSON: {code, head, origin, behind, places_behind, stale, cleared, real, deferred}

A dirty file is a stale leftover, cleared, only when it is provably a copy of committed work: its content equals the
committed version at HEAD, at origin/main or any earlier committed version of that path (a tracked file: put back to
HEAD), or it is an untracked file (or a deletion) identical to what is landing. Anything else is real unlanded work:
never overwritten, named with when and by whom it was last written. Never touched: every place's `edits/` folder (the
owner's saves and notes), `.claude/settings*.json`, ignored files (out/, where the owner's autosave lives) and
anything outside the repository.

With LANE_ALLOW_REVERT set in the environment (a deliberate revert, committed by lane_commit.sh) no file is judged
stale or cleared: the revert's files are older committed copies by design, and stay in the tree as work.

Exit: 0 level and clean; 3 level, real unlanded work left in the tree (named); 1 behind and could not level (real work
collides with what landed, or the tree has commits of its own); 4 deferred to a running job's end; 5 a passing git
lock (another command in the tree), tried again by the next caller.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path(os.environ.get("HOME", str(Path.home())))
STATE = HOME / ".argonia" / "state"
JOBS = Path(os.environ.get("JOBS_DIR", HOME / ".argonia/jobs"))
PENDING = "level-pending"          # in the job spool: the main tree to level when the job running from it ends
NEVER = (re.compile(r"^newworld/places/[^/]+/edits/"), re.compile(r"^\.claude/settings[^/]*\.json$"),
         re.compile(r"^\.claude/worktrees/"))




def ready_hold(tree: Path) -> str:
    """The background run that holds the main tree at a commit while it judges it (tooling/ready_build.sh), or ""."""
    if tree.resolve() != Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia")).resolve():
        return ""
    f = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "ready-build.hold"
    try:
        pid, head = f.read_text().split()[:2]
        os.kill(int(pid), 0)
    except (OSError, ValueError):
        return ""
    return f"ready-build (it judges main at {head[:9]})"

def git(tree: Path, *args: str, check: bool = True, binary: bool = False):
    r = subprocess.run(["git", "-C", str(tree), *args], capture_output=True, text=not binary)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])}: {(r.stderr if not binary else r.stderr.decode()).strip()}")
    return r


def out(tree: Path, *args: str) -> str:
    return git(tree, *args).stdout.strip()


def main_tree(start: Path) -> Path:
    common = Path(out(start, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common.parent


def never(path: str) -> bool:
    return any(p.search(path) for p in NEVER)


def blob_at(tree: Path, ref: str, path: str) -> str | None:
    r = git(tree, "rev-parse", "-q", "--verify", f"{ref}:{path}", check=False)
    return r.stdout.strip() or None


def history_blobs(tree: Path, path: str, refs: list[str]) -> set[str]:
    """Every blob the path has had in the commits reachable from refs."""
    commits = git(tree, "rev-list", *refs, "--", path, check=False).stdout.split()
    if not commits:
        return set()
    r = subprocess.run(["git", "-C", str(tree), "cat-file", "--batch-check=%(objectname) %(objecttype)"],
                       input="".join(f"{c}:{path}\n" for c in commits), capture_output=True, text=True)
    return {ln.split()[0] for ln in r.stdout.splitlines() if ln.endswith(" blob")}


def status(tree: Path) -> list[tuple[str, str]]:
    """(xy, path) of every changed or untracked file, ignored ones left out."""
    raw = git(tree, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames").stdout
    items = raw.split("\0")
    return [(e[:2], e[3:]) for e in items if len(e) > 3]


def who_wrote(tree: Path, path: str) -> str:
    """When the file was last written and what was running from the main tree then (a job, or an agent's session)."""
    try:
        mt = (tree / path).stat().st_mtime
    except OSError:
        mt = None
    when = datetime.fromtimestamp(mt, timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if mt else "deleted"
    by = []
    if mt:
        for cwd in JOBS.glob("*.cwd"):
            try:
                c = Path(cwd.read_text().strip())
            except OSError:
                continue
            if not (c == tree or tree in c.parents) or (tree / ".claude/worktrees") in [c, *c.parents]:
                continue
            n = cwd.name[:-4]
            start = (JOBS / f"{n}.cmd").stat().st_mtime if (JOBS / f"{n}.cmd").exists() else 0
            rc = JOBS / f"{n}.rc"
            end = rc.stat().st_mtime if rc.exists() else time.time()
            if start - 5 <= mt <= end + 5:
                by.append(f"job {n}")
    return f"last written {when} by {', '.join(by) if by else 'an agent session working in the main tree (no job)'}"


GRACE_S = float(os.environ.get("LEVEL_MAIN_GRACE_S", 300))   # a commit in flight (a lane_commit's gate, a finalise's commit) finishes well inside this


def in_flight(tree: Path, path: str, now: float | None = None) -> bool:
    """Whether the file is being committed right now: written by a job from the main tree that is still running or
    ended under GRACE_S ago, or written under GRACE_S ago at all (a lane_commit runs its gate between writing and
    committing). Such a collision clears itself; the next level (the job's end, the commit's own level) judges it."""
    now = time.time() if now is None else now
    try:
        mt = (tree / path).stat().st_mtime
    except OSError:
        return False
    if now - mt < GRACE_S:
        return True
    for cwd in JOBS.glob("*.cwd"):
        try:
            c = Path(cwd.read_text().strip())
        except OSError:
            continue
        if not (c == tree or tree in c.parents) or (tree / ".claude/worktrees") in [c, *c.parents]:
            continue
        n = cwd.name[:-4]
        start = (JOBS / f"{n}.cmd").stat().st_mtime if (JOBS / f"{n}.cmd").exists() else 0
        rc = JOBS / f"{n}.rc"
        end = rc.stat().st_mtime if rc.exists() else now
        if start - 5 <= mt <= end + 5 and now - end < GRACE_S:
            return True
    return False


def running_jobs(tree: Path) -> list[str]:
    sys.path.insert(0, str(HERE))
    sys.dont_write_bytecode = True
    import tidy
    tidy.JOBS = JOBS
    wts = tree / ".claude" / "worktrees"
    lanes = [w["path"] for w in tidy.worktrees(tree)] if (tree / ".git").is_dir() else []
    out = []
    for n, c in tidy.job_cwds(JOBS, waits=False):
        if not tidy._inside(c, tree) or tidy._inside(c, wts):
            continue
        try:
            cmd = (JOBS / f"{n}.cmd").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            cmd = ""
        if lane_job(cmd, lanes):
            continue
        out.append(n)
    return out


def held() -> int:
    """The pid of a run that stands on the main tree's commit from its start to its last read of the tree, waiting for memory or
    not (state/hold-main/<pid>: an update of the play machine makes its file, and any job that pins a commit may), else 0.
    The run's own steps are not held off by it; a dead run's file counts for nothing."""
    d = Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia/state") / "hold-main"
    above, p = set(), os.getpid()
    while p > 1 and p not in above:
        above.add(p)
        try:
            p = int(Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    for f in sorted(d.glob("[0-9]*")) if d.is_dir() else []:
        if int(f.name) not in above and Path(f"/proc/{f.name}").exists():
            return int(f.name)
    return 0


LANDINGS = ("land.sh",)


def lane_job(cmd: str, lanes: list[Path]) -> bool:
    """A job started from the main tree's folder that works on a lane, not on the main tree's files: a landing
    (it fetches, rebases and pushes in the lane's worktree) or a command that names a lane's worktree, by its path
    or its folder name."""
    import re
    if any(k in cmd for k in LANDINGS):
        return True
    return any(str(w) in cmd or re.search(rf"(?<![\w.-]){re.escape(w.name)}(?![\w.-])", cmd) for w in lanes)



def is_ledger(tree: Path, p: str, by: tuple = ("merge=union", "merge=jsonl-id")) -> bool:
    """An append-only ledger: a file .gitattributes merges by its lines (merge=union) or rows (merge=jsonl-id)."""
    import fnmatch
    attrs = []
    try:
        attrs = (tree / ".gitattributes").read_text().splitlines()
    except OSError:
        pass
    attrs += git(tree, "show", "origin/main:.gitattributes", check=False).stdout.splitlines()
    return any(fnmatch.fnmatch(p, ln.split()[0]) for ln in attrs
               if len(ln.split()) > 1 and ln.split()[1] in by)


def lines_held(tree: Path, p: str, refs: list[str]) -> bool:
    """Every line of the tree's copy is in a committed copy (HEAD or what lands): the same rows in another order (a
    mark pushed through a scratch worktree after others' rows) are a stale copy, not work."""
    have: set[str] = set()
    for ref in refs:
        have |= set(git(tree, "show", f"{ref}:{p}", check=False).stdout.splitlines())
    try:
        mine = [ln for ln in (tree / p).read_text().splitlines() if ln.strip()]
    except OSError:
        return False
    return all(ln in have for ln in mine)

def classify(tree: Path, target: str) -> tuple[list[dict], list[dict]]:
    """(stale, real): each dirty path judged against the committed versions."""
    stale, real = [], []
    refs = ["HEAD", target]
    for xy, p in status(tree):
        if never(p):
            continue
        f = tree / p
        landing = blob_at(tree, target, p)
        head = blob_at(tree, "HEAD", p)
        row = {"path": p, "xy": xy}
        if xy == "??":
            ok = f.is_file() and landing is not None and out(tree, "hash-object", "--", p) == landing
            row["fix"] = "delete"   # the fast-forward writes the landing copy, identical
        elif not f.exists() and not f.is_symlink():
            ok = landing is None    # a deletion is stale when what lands deletes it too
            row["fix"] = "head"
        elif f.is_dir():
            ok = False
        else:
            blob = out(tree, "hash-object", "--", p)
            ok = blob in {head, landing} - {None} or blob in history_blobs(tree, p, refs) \
                or (is_ledger(tree, p) and lines_held(tree, p, refs))
            row["fix"] = "head" if head else "unstage"
        (stale if ok else real).append(row)
    return stale, real


def clear(tree: Path, rows: list[dict]) -> None:
    for r in rows:
        p, f = r["path"], tree / r["path"]
        if r["xy"][0] not in " ?":   # staged: the index entry back to HEAD's (or out of the index)
            git(tree, "reset", "-q", "--", p, check=False)
        if r["fix"] == "delete" or r["fix"] == "unstage":
            if f.is_file() or f.is_symlink():
                f.unlink()
            continue
        mode = out(tree, "ls-tree", "HEAD", "--", p).split()[0]
        data = git(tree, "cat-file", "blob", f"HEAD:{p}", binary=True).stdout
        if f.is_symlink() or mode == "120000":
            if f.exists() or f.is_symlink():
                f.unlink()
            if mode == "120000":
                os.symlink(data.decode(), f)
                continue
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f".{f.name}.level.tmp")
        tmp.write_bytes(data)
        os.chmod(tmp, 0o755 if mode == "100755" else 0o644)
        os.replace(tmp, f)
        git(tree, "update-index", "-q", "--refresh", check=False)


# append-only logs that jobs run from the main tree add rows to (a place's time log): never in the way of a level;
# their unlanded rows are kept aside, the file levelled, and the rows appended again (de-duplicated)
APPEND_ONLY = ("timelog.jsonl", "place-progress-history.jsonl")   # the second: a row a place at every tick


def appended(tree: Path, rows: list[dict]) -> dict[str, list[str]]:
    """The rows of each append-only file in the tree that neither HEAD nor origin/main holds."""
    keep = {}
    for r in rows:
        p = r["path"]
        if not p.endswith(APPEND_ONLY) or not (tree / p).is_file():
            continue
        have = set()
        for ref in ("HEAD", "origin/main"):
            have |= set(git(tree, "show", f"{ref}:{p}", check=False).stdout.splitlines())
        keep[p] = [ln for ln in (tree / p).read_text().splitlines() if ln.strip() and ln not in have]
    return keep


def refold(tree: Path, keep: dict[str, list[str]]) -> None:
    for p, lines in keep.items():
        f = tree / p
        cur = f.read_text() if f.exists() else ""
        have = set(cur.splitlines())
        add = [ln for ln in dict.fromkeys(lines) if ln not in have]
        if add:
            f.write_text(cur + ("" if not cur or cur.endswith("\n") else "\n") + "\n".join(add) + "\n")


def merged(tree: Path, rows: list[dict], target: str) -> dict[str, str]:
    """Each colliding ledger whose rows .gitattributes merges by their key (merge=jsonl-id), with this tree's unlanded rows
    joined to those that landed as a commit's rebase joins them (jsonl_id_merge.py): a row marked in the main tree and not
    committed yet stays in the file and is never in a level's way (docs/red-lessons.jsonl held the tree at 02:23Z and 02:35Z
    of 26 December 2026)."""
    import tempfile
    got = {}
    for r in rows:
        p = r["path"]
        if not (tree / p).is_file() or not is_ledger(tree, p, ("merge=jsonl-id",)):
            continue
        with tempfile.TemporaryDirectory() as d:
            for n, ref in (("o", "HEAD"), ("b", target)):
                (Path(d) / n).write_bytes(git(tree, "show", f"{ref}:{p}", check=False, binary=True).stdout)
            (Path(d) / "a").write_bytes((tree / p).read_bytes())
            m = subprocess.run([sys.executable, str(HERE / "jsonl_id_merge.py"), *(str(Path(d) / n) for n in "oab"), p], capture_output=True)
            if m.returncode == 0:
                got[p] = (Path(d) / "a").read_text()
    return got


def places_of(paths: list[str]) -> list[str]:
    return sorted({p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.count("/") >= 3})


def commit_in_flight(tree: Path, origin: str, now: float | None = None) -> bool:
    """True where the tree's newest commit is not on origin/main and was made under GRACE_S ago: lane_commit.sh commits,
    then pushes, and between the two the tree is ahead of origin/main by its own commit."""
    now = time.time() if now is None else now
    try:
        ahead = int(out(tree, "rev-list", "--count", f"{origin or 'origin/main'}..HEAD"))
        made = float(out(tree, "log", "-1", "--format=%ct", "HEAD"))
    except (ValueError, RuntimeError, OSError):
        return False
    return ahead > 0 and now - made < GRACE_S


def notify(tree: Path, res: dict, real_lines: list[str]) -> None:
    """Tell an agent (a notice in state/notices.jsonl, read by the tick), once only per state. It is the agents' matter to clear: the owner is never
    posted an issue for it, and the studio's start sheet already marks a place that is behind."""
    STATE.mkdir(parents=True, exist_ok=True)
    mark = STATE / "level-main-issue.json"
    try:
        held = json.loads(mark.read_text())
    except (OSError, ValueError):
        held = {}
    key = "|".join(sorted(r["path"] for r in res["collide"])) + f"@{res['origin'][:12]}"
    if held.get("key") == key:
        return
    if res["collide"] and all(in_flight(tree, r["path"]) for r in res["collide"]):
        return   # a commit in flight owns every colliding file: no wake, and the state is not marked as told
    if commit_in_flight(tree, res.get("origin", "")):
        return   # a lane_commit has committed and is pushing: the tree is ahead for a second, not behind
    places, mine = res["places_behind"], {r["path"] for r in res["collide"]}
    with open(STATE / "notices.jsonl", "a") as w:   # read by the tick (tooling/tick_jobs.py); it wakes no one
        w.write(json.dumps({"at": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "by": "level_main",
                            "what": f"the studio's tree {tree} is behind origin/main ({', '.join(places) or 'no place'}): "
                                    f"unlanded files collide ({'; '.join([ln for ln in real_lines if ln.split(' (')[0] in mine][:4]) or '; '.join(real_lines[:2])}); "
                                    "land or delete them, then tooling/level_main.sh"}) + "\n")
    mark.write_text(json.dumps({"key": key}))


def resolved(tree: Path) -> None:
    """The tree is level: forget the state told (and close an issue an older version of this tool posted)."""
    mark = STATE / "level-main-issue.json"
    try:
        held = json.loads(mark.read_text())
    except (OSError, ValueError):
        return
    if held.get("number"):
        inbox = os.environ.get("LEVEL_MAIN_INBOX") or f"{sys.executable} {HERE / 'owner_inbox.py'}"
        r = subprocess.run(inbox.split() + ["--close", str(held["number"]), "--commit", out(tree, "rev-parse", "HEAD")],
                           capture_output=True, text=True)
        if r.returncode:
            return
    mark.unlink(missing_ok=True)




def _held_by(tree: Path, commit: str, target: str) -> bool:
    """Every line the commit adds is in origin's copy of its file, and every line it removes is not: an append to a
    ledger landed elsewhere at another place in the file (git cherry sees another patch)."""
    for f in out(tree, "diff-tree", "--no-commit-id", "--name-only", "-r", commit).splitlines():
        theirs = git(tree, "show", f"{target}:{f}", check=False).stdout
        have = set(theirs.splitlines())
        diff = out(tree, "show", "--format=", "-U0", commit, "--", f).splitlines()
        added = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
        gone = [ln[1:] for ln in diff if ln.startswith("-") and not ln.startswith("---")]
        if any(a not in have for a in added) or any(g in have for g in gone if g.strip()):
            return False
    return True


# the files a game-files check writes for itself (infra/gpu-box/deploy_keys.sh SEAL_GENERATED), which a stopped check
# leaves: a place's and the quests' ids, given again from what is committed. The world file's registry
# (newworld/sources/world_formids.json) is not one: the writing of the world file in this tree is its writer, and an id it gave stands
# in the world file it wrote, so it is a record, never set back (three runs' ids were lost so: 7127e2c10, 1b091eb82,
# 99f7bffbc)
GENERATED = re.compile(r"^(newworld/places/[^/]+/formids[^/]*\.json|newworld/story/(quests|scenes)/formids\.json)$")

PART = re.compile(r"^(newworld/places/[^/]+/)formids\.\d+\.json$")


def ids_back(tree: Path, files: list[str]) -> list[str]:
    """Each form id file a run gave and did not commit, as HEAD has it; a further part of a place's ids HEAD does not
    have (formids.1.json, when the map grew past one file) is taken away, or its keys stand twice beside the first part
    set back, and nothing reads the place again (Gideon, 2026-12-24)."""
    done = []
    for f in files:
        in_head = git(tree, "rev-parse", f"HEAD:{f}", check=False).returncode == 0
        if in_head:
            (tree / f).write_bytes(git(tree, "show", f"HEAD:{f}", binary=True).stdout)
        elif (m := PART.match(f)) and git(tree, "rev-parse", f"HEAD:{m.group(1)}formids.json", check=False).returncode == 0:
            (tree / f).unlink(missing_ok=True)
        else:
            continue
        git(tree, "reset", "-q", "--", f, check=False)
        done.append(f"set back {f} (form ids a game-files check gave and did not commit)")
    return done


def drop_landed(tree: Path, target: str) -> list[str]:
    """Local commits whose change is already on origin (git cherry marks each "-": lane_commit.sh landed it through a
    scratch worktree) are dropped: the branch moves back past them, the files stay as they are (copies of origin's,
    cleared as stale by the fast-forward). A staged file identical to origin's is unstaged. Returns what was done."""
    done = []
    cherry = out(tree, "cherry", target, "HEAD").splitlines()
    if cherry and all(ln.startswith("- ") or _held_by(tree, ln.split()[1], target) for ln in cherry):
        base, old = out(tree, "merge-base", target, "HEAD"), out(tree, "rev-parse", "HEAD")
        files = out(tree, "diff", "--name-only", base, old).splitlines()
        git(tree, "update-ref", "refs/heads/main", base, old)
        for f in files:   # a file still as the dropped commits left it takes origin's copy, which holds their change
            p = tree / f
            mine = git(tree, "rev-parse", f"{old}:{f}", check=False).stdout.strip()
            now = git(tree, "hash-object", str(p), check=False).stdout.strip() if p.exists() else ""
            theirs = git(tree, "show", f"{target}:{f}", check=False, binary=True)
            if mine and now == mine and theirs.returncode == 0:
                p.write_bytes(theirs.stdout)
                git(tree, "reset", "-q", "--", f)
        done.append(f"dropped {len(cherry)} local commit(s) already on origin")
    # form ids a game-files check gave and never committed (its run failed or stopped): the next run gives them again
    # from what is committed, so they never stand in the way of what landed. While a job runs from the tree they are
    # that job's, about to be committed: an update of the play machine lost the ids of the plugin it had just written
    # to a level made between its build and its commit (2026-12-23)
    if not running_jobs(tree):
        given = out(tree, "diff", "--name-only", "HEAD").splitlines() + \
            out(tree, "ls-files", "--others", "--exclude-standard", "--", "newworld/places/*/formids.*.json").splitlines()
        done += ids_back(tree, [f for f in given if GENERATED.match(f)])
    for p in out(tree, "diff", "--cached", "--name-only").splitlines():
        idx = git(tree, "rev-parse", f":{p}", check=False).stdout.strip()
        org = git(tree, "rev-parse", f"{target}:{p}", check=False).stdout.strip()
        if idx and idx == org:
            git(tree, "reset", "-q", "--", p)
            done.append(f"unstaged {p} (identical to origin's)")
    return done

def level(tree: Path, mode: str, auto: bool) -> dict:
    res = {"code": 0, "tree": str(tree), "stale": [], "cleared": [], "real": [], "collide": [], "deferred": "",
           "places_behind": [], "behind": 0}
    branch = git(tree, "symbolic-ref", "-q", "--short", "HEAD", check=False).stdout.strip()
    no_origin = git(tree, "rev-parse", "-q", "--verify", "origin/main", check=False).returncode
    if mode == "check" and (branch != "main" or no_origin):
        return res   # nothing to judge stale against: not the studio's tree
    if branch != "main":
        res.update(code=1, why=f"the main tree is not on main ({branch or 'detached'})")
        return res
    if mode not in ("check", "line-nofetch"):
        if git(tree, "fetch", "-q", "origin", check=False).returncode:
            res["fetch_failed"] = True
    target = "origin/main"
    head, origin = out(tree, "rev-parse", "HEAD"), out(tree, "rev-parse", target)
    res.update(head=head, origin=origin)
    if mode not in ("report", "check", "line", "line-nofetch"):
        res["dropped"] = drop_landed(tree, target)
        head = out(tree, "rev-parse", "HEAD")
        res["head"] = head
    res["behind"] = int(out(tree, "rev-list", "--count", f"HEAD..{target}"))
    ahead = int(out(tree, "rev-list", "--count", f"{target}..HEAD"))
    incoming = set(out(tree, "diff", "--name-only", "--no-renames", "HEAD", target).splitlines()) if res["behind"] else set()
    res["places_behind"] = places_of(sorted(incoming))
    stale, real = classify(tree, target)
    if os.environ.get("LANE_ALLOW_REVERT"):
        # a deliberate revert is being committed (lane_commit.sh): its files are copies of older committed work by
        # design, so none is stale and none is cleared; they stay named as work in the tree
        stale, real = [], real + stale
    res["stale"] = [r["path"] for r in stale]
    res["real"] = [r["path"] for r in real]
    res["collide"] = [r for r in real if r["path"] in incoming]
    res["real_lines"] = [f"{r['path']} ({who_wrote(tree, r['path'])})" for r in real]
    if ahead:
        res.update(code=1, why=f"the main tree has {ahead} commit(s) not on origin/main")
        return res
    if mode in ("report", "check", "line", "line-nofetch"):
        res["code"] = (1 if res["behind"] or stale else 3 if real else 0) if mode != "check" else (1 if stale else 0)
        return res
    jobs = [f"pid {pid} (it stands on this commit until its last read of the tree)"] if (pid := held()) else running_jobs(tree) if auto else []
    if jobs and (res["behind"] or stale):
        JOBS.mkdir(parents=True, exist_ok=True)
        (JOBS / PENDING).write_text(str(tree) + "\n")
        res.update(code=4, deferred=", ".join(jobs))
        return res
    keep = appended(tree, real)
    if keep:   # set aside, levelled with the rest, appended again after the fast-forward
        logs = [r for r in real if r["path"] in keep]
        for r in logs:
            r["fix"] = "head" if blob_at(tree, "HEAD", r["path"]) else "unstage"
        stale = stale + logs
        res["collide"] = [r for r in res["collide"] if r["path"] not in keep]
        real = [r for r in real if r["path"] not in keep]   # job rows, kept in the tree: never work in the way
        res["real"] = [r["path"] for r in real]
        res["real_lines"] = [ln for ln in res["real_lines"] if ln.split(" (")[0] not in keep]
    joined = merged(tree, res["collide"], target)
    if joined:
        aside = [dict(r, fix="head" if blob_at(tree, "HEAD", r["path"]) else "unstage") for r in res["collide"] if r["path"] in joined]
        was = {r["path"]: (tree / r["path"]).read_bytes() for r in aside}
        res["collide"] = [r for r in res["collide"] if r["path"] not in joined]
        if not res["collide"]:
            clear(tree, aside)
    clear(tree, stale)
    res["cleared"] = res["stale"]
    hook = os.environ.get("LEVEL_MAIN_TEST_HOOK")   # the tests write the owner's autosave here, mid-level
    if hook:
        subprocess.run(hook, shell=True, check=False)
    if res["behind"]:
        if res["collide"]:
            res.update(code=1, why="real unlanded work collides with what landed")
            return res
        m = git(tree, "merge", "-q", "--ff-only", target, check=False)
        refold(tree, keep)
        for p, text in joined.items():
            if m.returncode:
                (tree / p).write_bytes(was[p])
            else:
                (tree / p).write_text(text)
        if m.returncode:
            busy = "index.lock" in m.stderr or "Unable to create" in m.stderr
            res.update(code=5 if busy else 1, why=m.stderr.strip()[-400:])
            return res
    refold(tree, keep)
    res["code"] = 3 if real else 0
    res["head"] = out(tree, "rev-parse", "HEAD")
    if (JOBS / PENDING).exists() and (JOBS / PENDING).read_text().strip() == str(tree):
        (JOBS / PENDING).unlink(missing_ok=True)
    return res


def say(res: dict, mode: str, quiet: bool) -> None:
    short = res.get("head", "")[:9]
    if mode in ("line", "line-nofetch"):
        if res["code"] == 1 and res.get("why"):
            print(f"served tree: NOT level: {res['why']}")
        elif res["behind"] or res["stale"]:
            print(f"served tree: NOT level: {res['behind']} commit(s) behind origin/main, {len(res['stale'])} stale "
                  f"leftover(s); tooling/level_main.sh levels it")
        else:
            print(f"served tree: level with origin/main ({short})"
                  + (f"; {len(res['real'])} unlanded file(s) in it" if res["real"] else ""))
        return
    lines = []
    if mode == "check":
        if res["stale"]:
            lines.append(f"level_main: the main tree holds {len(res['stale'])} stale leftover(s), copies of committed "
                         f"work: run tooling/level_main.sh to clear them (it overwrites nothing else)")
            lines += [f"  stale: {p}" for p in res["stale"][:20]]
        print("\n".join(lines) if lines else "level_main: no stale leftovers in the main tree")
        return
    verb = "would clear" if mode == "report" else "cleared"
    if res["stale"]:
        lines.append(f"{verb} {len(res['stale'])} stale leftover(s): " + ", ".join(res["stale"][:12])
                     + (" ..." if len(res["stale"]) > 12 else ""))
    for ln in res.get("real_lines", []):
        lines.append(f"left (real unlanded work): {ln}")
    c = res["code"]
    if mode == "report":
        if res.get("why"):
            lines.append(f"main tree NOT level: {res['why']}")
        elif res["behind"] or res["stale"]:
            lines.append(f"main tree is {res['behind']} commit(s) behind origin/main"
                         + (f" (places {', '.join(res['places_behind'])})" if res["places_behind"] else "")
                         + ("; real work in the way: " + ", ".join(r["path"] for r in res["collide"]) if res["collide"]
                            else "; a level would fast-forward it"))
        else:
            lines.append("main tree is level with origin/main")
        lines.append("report only: nothing changed")
    elif c == 4:
        lines.append(f"main tree left as is: job {res['deferred']} runs from it; it is levelled when that job ends")
    elif c == 1:
        lines.append(f"main tree NOT level: {res.get('why', '')}; behind origin/main by {res['behind']}"
                     + (f" (places {', '.join(res['places_behind'])})" if res["places_behind"] else ""))
        lines += [f"  in the way: {r['path']}" for r in res["collide"]]
    elif c == 5:
        lines.append("main tree not moved this time: another git command holds its lock; the next caller levels it")
    else:
        lines.append(f"main tree is level with origin/main at {short}")
    if not quiet or c not in (0,):
        print("\n".join(lines))


def run(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--report", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--line", action="store_true")
    g.add_argument("--ids-back", nargs="+", metavar="FILE", help="a stopped run's form id files, as HEAD has them (fast_places.sh)")
    g.add_argument("--pending", action="store_true", help="job_guard at a job's end: level only if a level waits")
    g.add_argument("--held", action="store_true", help="prints the run that stands on the main tree's commit, else exit 1")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    if a.held:
        pid = held()
        print(pid or "")
        return 0 if pid else 1
    if a.pending:
        pf = JOBS / PENDING
        if not pf.exists():
            return 0
        tree = Path(pf.read_text().strip())
        a.auto = True
    else:
        tree = main_tree(Path(a.tree).resolve() if a.tree else HERE)
    if a.ids_back:
        print("\n".join(ids_back(tree, a.ids_back)))
        return 0
    mode = "report" if a.report else "check" if a.check else ("line-nofetch" if a.no_fetch else "line") if a.line else "level"
    if a.check and os.environ.get("STUDIO_OWNER_SAVE") == "1":
        return 0   # the owner's save never waits on an agent's leftovers
    lock = (tree / ".git" / "argonia-level.lock")
    with open(lock, "a+") as lf:
        if mode == "level":
            fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            res = level(tree, mode, a.auto)
        except RuntimeError as e:
            res = {"code": 0 if mode == "check" else 1, "why": str(e), "stale": [], "real": [], "collide": [], "behind": 0, "places_behind": []}
    say(res, mode, a.quiet)
    if mode == "level" and a.auto:
        if res["code"] == 1:
            notify(tree, res, res.get("real_lines") or [res.get("why", "")])
        elif res["code"] in (0, 3):
            resolved(tree)
    if a.json:
        print(json.dumps({k: res.get(k) for k in ("code", "head", "origin", "behind", "places_behind", "stale",
                                                  "cleared", "real", "deferred", "why")}))
    return res["code"]


if __name__ == "__main__":
    sys.exit(run())
