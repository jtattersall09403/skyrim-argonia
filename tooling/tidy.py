#!/usr/bin/env python3
"""The one tidy of the build machine's disk and the private bucket (docs/machine-moves.md, "Tidying is automatic").

Run through tooling/disk.sh:  tidy [--dry-run] [--disk-only] [--bucket] [--quiet] [--only STEP,...]   |   landed <worktree>

Deletes, never archives. Safe to interrupt and to run twice: every step re-reads the state it acts on, and a
thing is removed only when a named rule proves nothing needs it. A lane worktree goes only when nothing works in
it, nothing in it changed for IDLE_H hours and every file it would still change on main is already there.
"""
from __future__ import annotations

import calendar
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent  # the tree this file is in; main_tree() finds the main one
HOME = Path(os.environ.get("HOME", "/home/ubuntu"))
BUCKET = os.environ.get("ARGONIA_BUCKET", "argonia-private-050977237313")
REF = os.environ.get("TIDY_REF", "origin/main")
IDLE_H = float(os.environ.get("IDLE_H", "3"))          # a worktree untouched this long is idle
ENDED_H = float(os.environ.get("TIDY_ENDED_H", "0.5"))  # the same for a named lane whose agent has ended (lanes_worked)
LOUD_H = float(os.environ.get("TIDY_LOUD_H", "24"))    # a kept worktree older than this is shouted at session start
JOB_DAYS = float(os.environ.get("TIDY_JOB_DAYS", "2"))  # job logs and scratch older than this go
LOCK_IDLE_H = float(os.environ.get("TIDY_LOCK_IDLE_H", "6"))  # a locked worktree untouched this long, with no process or
# job in it and everything on main, is done whatever its session: a lead's session lives for days after its lanes end
TEMP_MIN = float(os.environ.get("TIDY_TEMP_MIN", "90"))  # a tool's own temp folder in /tmp untouched this many minutes, with
# no process standing in it or holding a file of it, is a leftover (set by the lead's order 2026-12-16 while jobs of
# hours run: a folder a live run holds is spared by the handle check, the age only spares one just made)
SESSION_DAYS = float(os.environ.get("TIDY_SESSION_DAYS", "3"))  # a session whose transcript is this old has ended
SUB_DAYS = float(os.environ.get("TIDY_SUBAGENT_DAYS", "7"))  # a subagent transcript this old is no longer read
PIP_MB = float(os.environ.get("TIDY_PIP_MB", "200"))  # the pip cache goes once it holds this much
EVICT_GB = float(os.environ.get("TIDY_EVICT_GB", "1"))  # cached mod archives go once they hold this much
FLOOR_GB = float(os.environ.get("DISK_FLOOR_GB") or round(shutil.disk_usage("/").total / 2**30 * 0.10))  # a tenth of the
# disk (19 GB of 193), over three times the worst growth measured between two tidies (6 GB in two hours on
# 2026-12-05, nine lanes building navmeshes): job_guard.sh run tidies the disk first under this
BUCKET_EVERY_H = float(os.environ.get("TIDY_BUCKET_EVERY_H", "24"))
AGAIN_MIN = float(os.environ.get("TIDY_AGAIN_MIN", "20"))  # under the floor a job's start runs a pass at most this often: a
# pass walks every worktree and cache (24,500 of the disk's 38,600 file reads in 90 s, 25 Dec) and most free nothing
AGAIN_GB = float(os.environ.get("TIDY_AGAIN_GB", "1.5"))   # sooner once the disk has lost this much since the last pass
LOW_GB = float(os.environ.get("TIDY_LOW_GB", "5"))         # and always under this
STATE = Path(os.environ.get("TIDY_STATE", HOME / ".argonia/state"))
JOBS = Path(os.environ.get("JOBS_DIR", HOME / ".argonia/jobs"))

LANES = "argonia-wt"         # the folder the named lanes' worktrees stand in
TIDIED = ".tidied-"          # a proved worktree's folder while it is deleted; one a cut pass left goes in the next
LANE_CALLS = 10              # a lane is a warm agent's own from this many of its tool calls (owners made 27 and more, 25 Dec)
LANE_BRANCH = "worktree-"  # the Agent tool names a lane's branch worktree-<its worktree>

# Trees a tool writes whole from its sources (record YAML whose file names carry form ids, the read-back list, the
# story database). A lane's copy counts as landed when main changed the tree after the lane last wrote in it: main's
# tree then comes from a later run of the same generator. Place files are not here: they are edited by hand.
GENERATED = ("plugin/Argonia", "docs/research/skyrim/argonia-esp-records.md", "newworld/story/data/db")


os.environ.setdefault("GIT_OPTIONAL_LOCKS", "0")  # reading a worktree must not rewrite its index


# The time budget. A tidy is called where something waits on it (session start, a walk's session, agent_stop.sh, a
# job under the floor), so it never runs past BUDGET_S: every walk of a tree and every per-file check of a lane ticks.
# The pass is a list of steps (tidy_steps), each with its own share of the budget (run_steps): the ones that free the most
# go first in every pass, a step past its share stops with what it found already deleted and the next step runs, and
# what a pass did not finish goes before the rest in the next one.
BUDGET_S = float(os.environ.get("TIDY_BUDGET_S", "90"))
_deadline = float("inf")


class OverBudget(Exception):
    pass


def tick() -> None:
    if time.monotonic() > _deadline:
        raise OverBudget


def _left() -> float | None:
    """The seconds a child process may run before the budget cuts it (None: no budget)."""
    left = _deadline - time.monotonic()
    return max(0.01, left) if left < 1e9 else None


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    tick()
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=_left())
    except subprocess.TimeoutExpired:
        raise OverBudget from None


def _ticking(items):
    for x in items:
        tick()
        yield x


def git(cwd, *args, check=True, env=None, text=True, input=None):
    tick()
    try:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=text, env=env, input=input,
                           timeout=_left())
    except subprocess.TimeoutExpired:
        raise OverBudget from None
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip() if text else r.stderr!r}")
    return r


# ---------------------------------------------------------------------------------------------- worktrees

def snapshot(wt: Path) -> str:
    """A commit of the worktree exactly as it stands (commits, edits, untracked files), made through a
    scratch index: the worktree, its index and its branch are not touched."""
    idx = git(wt, "rev-parse", "--git-path", "index").stdout.strip()
    idx = Path(idx) if os.path.isabs(idx) else wt / idx
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "index"
        if idx.exists():
            shutil.copy(idx, scratch)
        env = {**os.environ, "GIT_INDEX_FILE": str(scratch)}
        git(wt, "add", "-A", env=env)
        tree = git(wt, "write-tree", env=env).stdout.strip()
    env = {**os.environ, "GIT_AUTHOR_NAME": "tidy", "GIT_AUTHOR_EMAIL": "tidy@local",
           "GIT_COMMITTER_NAME": "tidy", "GIT_COMMITTER_EMAIL": "tidy@local"}
    return git(wt, "commit-tree", tree, "-p", "HEAD", "-m", "tidy snapshot", env=env).stdout.strip()


def _blob(repo, rev, path):
    r = git(repo, "rev-parse", "-q", "--verify", f"{rev}:{path}", check=False)
    return r.stdout.strip() if r.returncode == 0 else None


def _merge_keeps(repo, ours, base, theirs, tmp) -> bool:
    """True when merging the lane's change (base -> theirs) into `ours` leaves `ours` as it is."""
    names = []
    for i, b in enumerate((ours, base, theirs)):
        p = Path(tmp) / f"m{i}"
        p.write_bytes(git(repo, "cat-file", "blob", b, text=False).stdout if b else b"")
        names.append(str(p))
    r = subprocess.run(["git", "merge-file", "-p", *names], capture_output=True)
    return r.returncode == 0 and r.stdout == Path(names[0]).read_bytes()


def _generated(path):
    return next((g for g in GENERATED if path == g or path.startswith(g + "/")), None)


def _text(repo, blob):
    """A blob's text lower-cased, every run of white space one space: a re-wrapped paragraph compares equal."""
    return b" ".join(git(repo, "cat-file", "blob", blob, text=False).stdout.lower().split()) if blob else b""


def _added_phrases(repo, base, theirs, ctx=4):
    """The runs of words the lane added to a file (base -> theirs), lower-cased, one per clause. A run
    shorter than `ctx` words is given as two phrases, padded with the words before it and with the words after
    it: either may stand on main."""
    empty = git(repo, "hash-object", "-w", "-t", "blob", "--stdin", input="").stdout.strip()
    raw = git(repo, "diff", "--word-diff=porcelain", base or empty, theirs, text=False).stdout
    out, words = [], []  # words: (word, added) of one hunk

    def flush():
        i = 0
        while i < len(words):
            if not words[i][1]:
                i += 1
                continue
            j = i
            while j < len(words) and words[j][1]:
                j += 1
                if words[j - 1][0][-1:] in b".;:":
                    break  # a run ends with its clause: main may have landed the clauses apart
            run, need = [w for w, _ in words[i:j]], max(0, ctx - (j - i))
            before = [w for w, _ in words[max(0, i - need):i]] + run
            after = run + [w for w, _ in words[j:j + need]]
            out.append({b" ".join(before), b" ".join(after)} if need else {b" ".join(run)})
            i = j
        words.clear()

    body = False
    for ln in raw.split(b"\n"):
        if ln.startswith(b"@@"):
            body = True
            flush()
        elif body and ln[:1] in (b" ", b"+"):
            words.extend((w, ln[:1] == b"+") for w in ln[1:].lower().split())
    flush()
    return out


def unlanded(main: Path, wt: Path, ref: str = REF) -> list[tuple[str, str]]:
    """The files of a worktree whose content is not on `ref`, each with the reason. Empty: all landed.

    By content, never by commit id: the worktree as it stands (commits, edits, untracked files) is merged into
    `ref`, and a file the merge would not change is landed. A file it would change is still landed when
    - `ref`'s history since the fork held the lane's version, or took the lane's change, and then moved on;
    - every run of words the lane added stood in the file on `ref` at some point since the fork (the change
      landed among other edits, or was re-wrapped);
    - it lies in a generated tree that `ref` regenerated after the lane last wrote in it."""
    if git(main, "merge-base", "--is-ancestor", git(wt, "rev-parse", "HEAD").stdout.strip(), ref, check=False).returncode == 0 \
            and not git(wt, "status", "--porcelain", "-uall").stdout.strip():
        return []   # its commit is on main and nothing was changed since: no snapshot, no merge
    return unlanded_commit(main, snapshot(wt), ref, wt)


def unlanded_commit(main: Path, snap: str, ref: str = REF, wt: Path | None = None) -> list[tuple[str, str]]:
    """unlanded() for one commit: a worktree's snapshot, or the tip of a lane branch that has no worktree."""
    base = git(main, "merge-base", ref, snap).stdout.strip()
    mt = git(main, "merge-tree", "--write-tree", "--no-messages", "--name-only", ref, snap, check=False)
    if mt.returncode not in (0, 1):
        raise RuntimeError(f"merge-tree: {mt.stderr.strip()}")
    tree = mt.stdout.split("\n", 1)[0].strip()
    diff = git(main, "diff", "--name-only", "--no-renames", "-z", ref, tree).stdout
    files = [x for x in diff.split("\0") if x]
    # generated trees first, one decision per tree
    stale = {}
    for g in {_generated(f) for f in files} - {None}:
        t_main = git(main, "log", "-1", "--format=%ct", f"{base}..{ref}", "--", g).stdout.strip()
        t_lane = git(main, "log", "-1", "--format=%ct", f"{base}..{snap}^" if wt else f"{base}..{snap}", "--", g).stdout.strip()
        dirty = git(wt, "status", "--porcelain", "-z", "--no-renames", "-uall", "--", g).stdout if wt else ""
        mtimes = [(wt / e[3:]).lstat().st_mtime for e in dirty.split("\0") if e and (wt / e[3:]).exists()]
        stale[g] = bool(t_main) and int(t_main) > max([float(t_lane or 0), *mtimes])
    # kept by the tree and the fork: a snapshot is a new commit each pass, so a key by its id was never met again and an
    # abandoned worktree was worked out whole every time (2026-12-24: 180 s of a pass)
    out, sha = [], f"{git(main, 'rev-parse', snap + '^{tree}').stdout.strip()}:{base}"
    cache = _verdicts()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                tick()
                if stale.get(_generated(f)):
                    continue
                key, now, on_main = f"{sha}:{f}", time.time(), _blob(main, ref, f) or ""
                hit = cache.get(key)
                if hit and (not hit[0] or (now - hit[1] < VERDICT_H * 3600 and hit[2:] == [on_main])):
                    why = hit[0]
                else:
                    why = _file_unlanded(main, ref, base, snap, f, tmp)
                    cache[key] = [why or "", now, on_main]
                if why:
                    out.append((f, why))
    finally:
        _verdicts(cache)
    return out


# One file's verdict at one lane commit, kept between tidies so a long check is paid once, across budgets: "on main"
# stays true (main's history only grows); "not on main" is asked again once main's copy of the file changes, or after
# VERDICT_H hours.
VERDICT_H = float(os.environ.get("TIDY_VERDICT_H", "24"))


def _verdicts(save: dict | None = None) -> dict:
    p = STATE / "tidy-verdicts.json"
    if save is None:
        try:
            return json.loads(p.read_text())
        except (OSError, ValueError):
            return {}
    week = time.time() - 7 * DAY
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({k: v for k, v in save.items() if v[1] > week}))
    return save


def _file_unlanded(main, ref, base, snap, f, tmp):
    v, b = _blob(main, snap, f), _blob(main, base, f)
    # every version the file had on main since the fork, newest first
    hist = git(main, "log", "--format=%H", "-n", "200", f"{base}..{ref}", "--", f).stdout.split()
    blobs = [_blob(main, c, f) for c in hist]
    for h in blobs:
        if h == v:
            return None  # main held exactly this version (or this deletion), then moved on
        if h and v and _merge_keeps(main, h, b, v, tmp):
            return None  # main took this change, then moved on
    if v is None:
        return "deleted here, still on main"
    texts = [_text(main, h) for h in dict.fromkeys([*blobs, b]) if h]  # the fork's version stood on main too
    added = _added_phrases(main, b, v)
    missing = [ph for ph in added if not any(p in t for p in ph for t in texts)]
    if added and not missing:
        return None  # every run of words the lane added stood on main, then was reworded round it
    n = len(missing)
    if _blob(main, ref, f) is None:
        return f"not on main ({n} passages main never held)"
    return f"{n} added passages main never held"


def main_tree(start: Path = MAIN) -> Path:
    """The main working tree, also when this file runs from a lane's worktree."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import whose_tree
    return whose_tree.main_tree(start)


def worktrees(main: Path) -> list[dict]:
    """Every lane worktree: {path, branch, lock}. The main tree and lane_commit's scratch trees are not lanes."""
    out, cur = [], {}
    for ln in git(main, "worktree", "list", "--porcelain").stdout.split("\n") + [""]:
        if ln.startswith("worktree "):
            cur = {"path": Path(ln[9:]), "branch": None, "lock": None}
        elif ln.startswith("branch "):
            cur["branch"] = ln[7:].removeprefix("refs/heads/")
        elif ln.startswith("locked"):
            cur["lock"] = ln[7:] or "locked"
        elif not ln and cur:
            if cur["path"] != main and not cur["path"].parent.name.startswith(("lane_commit.", "lane_cs.", "lane_land.")):
                out.append(cur)
            cur = {}
    return out


def _alive(pid: int, start: str | None = None) -> bool:
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return False
    return start is None or stat.rsplit(")", 1)[1].split()[19] == start


def lock_live(lock: str | None) -> bool:
    """A worktree's lock holds while the session that took it lives ("... (pid N start T)"); a lock whose
    process is gone is a dead session's. A lock that names no process is someone's deliberate hold."""
    if not lock:
        return False
    import re
    m = re.search(r"\(pid (\d+)(?: start (\d+))?\)", lock)
    return _alive(int(m[1]), m[2]) if m else True


def job_waits(jobs: Path, name: str) -> bool:
    """A job whose whole command is a sleep only waits (the lead's idle hold): it reads and writes no file."""
    try:
        argv = [a for a in (jobs / f"{name}.cmd").read_bytes().split(b"\0") if a]
    except OSError:
        return False
    return bool(argv) and os.path.basename(argv[0]) == b"sleep"


def job_cwds(jobs: Path = None, waits: bool = True) -> list[tuple[str, Path]]:
    """(name, cwd) of every job_guard job that is queued or running; waits=False leaves out a job that only
    waits (job_waits): it holds its folder in place and blocks no change to the files there."""
    jobs = jobs or JOBS
    out = []
    for st in jobs.glob("*.state"):
        name = st.name[:-6]
        try:
            if st.read_text().strip() not in ("queued", "running"):
                continue
            pid = int((jobs / f"{name}.pid").read_text().strip() or 0)
            if not _alive(pid):   # a dead job (killed, or its machine stopped) holds nothing, whatever its state file says
                continue
            if not waits and job_waits(jobs, name):
                continue
            out.append((name, Path((jobs / f"{name}.cwd").read_text().strip())))
        except (OSError, ValueError):
            continue
    return out


def _inside(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def _own_line() -> set[int]:
    """This process and those it was started by: a landing's own commands name the worktree they remove."""
    pid, out = os.getpid(), set()
    while pid > 1 and pid not in out:
        out.add(pid)
        try:
            pid = int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError):
            break
    return out


def _names(proc: Path, wt: Path) -> bool:
    """Whether a process's command line names the folder or anything in it."""
    try:
        cmd = (proc / "cmdline").read_bytes()
    except OSError:
        return False
    return re.search(re.escape(str(wt).encode()) + rb"(?![\w.+-])", cmd) is not None


def busy(wt: Path, lock: str | None = None) -> str | None:
    """Why a worktree is in use: a process standing in it, a job started from it, or its session's lock (which
    tidy_worktrees overrides once the worktree has been idle LOCK_IDLE_H with everything in it on main)."""
    own = _own_line()
    for p in Path("/proc").glob("[0-9]*"):
        try:
            if _inside(Path(os.readlink(p / "cwd")), wt):
                return f"process {p.name} works in it"
        except OSError:
            continue
        if int(p.name) not in own and _names(p, wt):
            return f"process {p.name} was given it"
    for name, cwd in job_cwds():
        if _inside(cwd, wt):
            return f"job {name} runs from it"
    if lock_live(lock):
        return "its lane's session is live"
    warm = agent_warm(wt)
    if warm:
        return warm
    return None


AGENTS = Path(os.environ.get("ARGONIA_AGENT_TRANSCRIPTS") or Path.home() / ".claude" / "projects")


def agent_warm(wt: Path, root: Path | None = None, now: float | None = None) -> str | None:
    """An agent's worktree (agent-<id>) is its agent's while the agent's stored context is warm: its transcript
    written within agent_idle.EXPIRY_MIN minutes, in any session. Between two tool calls no process stands in it and a
    resumed lead's lock names a dead pid, so a landing's tidy had removed live agents' worktrees (2026-12-18, twice)."""
    if not wt.name.startswith("agent-"):
        return None
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from agent_idle import EXPIRY_MIN
    now = time.time() if now is None else now
    for t in (root or AGENTS).glob(f"*/*/subagents/{wt.name}.jsonl"):
        try:
            age = (now - t.stat().st_mtime) / 60
        except OSError:
            continue
        if age <= EXPIRY_MIN:
            return f"its agent is warm (written {age:.0f} min ago)"
    return None


def _age_h(p: Path) -> float:
    try:
        return (time.time() - p.stat().st_mtime) / 3600
    except OSError:
        return 0.0


LANE_NAMED = re.compile(rb"/(?:argonia-wt|kit-lanes|wt|worktrees)/([\w.+-]+)")


def lanes_worked(root: Path | None = None, now: float | None = None) -> set[str]:
    """The names of the lane folders LANE_CALLS or more of one warm agent's tool calls name (warm: its transcript written within
    agent_idle.EXPIRY_MIN minutes). A transcript only grows, so what was read of one is kept (tidy-lane-calls.json) and
    the next pass reads on from there."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from agent_idle import EXPIRY_MIN
    now, kept_at = time.time() if now is None else now, STATE / "tidy-lane-calls.json"
    try:
        kept = json.loads(kept_at.read_text())
    except (OSError, ValueError):
        kept = {}
    out = set()
    try:
        for t in (root or AGENTS).glob("*/*/subagents/agent-*.jsonl"):
            if now - t.stat().st_mtime > EXPIRY_MIN * 60:
                kept.pop(str(t), None)
                continue
            row = kept.setdefault(str(t), [0, {}])
            if not isinstance(row[1], dict):
                row[:] = [0, {}]
            with open(t, "rb") as f:
                f.seek(row[0])
                for ln in f:
                    tick()
                    if not ln.endswith(b"\n"):   # still being written: the next pass reads it whole
                        break
                    row[0] += len(ln)
                    if b'"tool_use"' in ln:
                        for n in {n.decode() for n in LANE_NAMED.findall(ln)}:
                            row[1][n] = row[1].get(n, 0) + 1
            out.update(n for n, k in row[1].items() if k >= LANE_CALLS)
    finally:
        STATE.mkdir(parents=True, exist_ok=True)
        kept_at.write_text(json.dumps(kept))
    return out


def idle_hours(wt: Path, enough: float = 0) -> float:
    """Hours since anything in the worktree last changed: its files, its HEAD, its last commit. Never the
    index or the reflog: reading a status rewrites the one, a fetch's housekeeping the other. The walk ends at the
    first thing changed under `enough` hours ago: the tree is in work, whatever else is in it."""
    newest = float(git(wt, "log", "-1", "--format=%ct", "HEAD", check=False).stdout.strip() or 0)
    gd = git(wt, "rev-parse", "--path-format=absolute", "--git-dir", check=False).stdout.strip()
    try:
        newest = max(newest, (Path(gd) / "HEAD").stat().st_mtime)
    except OSError:
        pass
    now = time.time()
    for root, dirs, files in os.walk(wt):
        tick()
        if now - newest < enough * 3600:
            break
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".pytest_cache", ".ruff_cache")]
        for n in (*files, *dirs):
            try:
                newest = max(newest, os.lstat(os.path.join(root, n)).st_mtime)
            except OSError:
                pass
    return (time.time() - newest) / 3600


def remove_worktree(main: Path, w: dict, log) -> None:
    """Remove a worktree whose content is proved landed, with its branch (local and on origin). The proof is
    marked first, so an interrupted removal finishes on the next run instead of reading as deleted files."""
    wt, br = w["path"], w["branch"]
    gd = git(wt, "rev-parse", "--path-format=absolute", "--git-dir", check=False).stdout.strip()
    if gd:
        (Path(gd) / "tidy-landed").write_text(time.strftime("%FT%TZ", time.gmtime()))
    if w["lock"]:
        git(main, "worktree", "unlock", str(wt), check=False)
    gone = wt.with_name(TIDIED + wt.name)   # out of the way in one step: a removal cut half way left a folder no rule knew
    if wt.exists():
        shutil.rmtree(gone, ignore_errors=True)
        wt.rename(gone)
    git(main, "worktree", "prune")
    shutil.rmtree(gone, ignore_errors=True)
    if br and br not in ("main", "master"):
        git(main, "branch", "-D", br, check=False)
        if git(main, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{br}", check=False).returncode == 0:
            git(main, "push", "-q", "origin", "--delete", br, check=False)
    log(f"removed worktree {wt.name} and its branch: everything in it is on main")


def tidy_worktrees(main: Path, dry: bool, quiet: bool, log, ref: str = REF) -> list[str]:
    """Returns the lines worth a reader's attention (removed, or kept with unlanded work)."""
    said = []

    def say(s, always=True):
        if always or not quiet:
            log(s)
        if always:
            said.append(s)

    if not dry:
        for d in {w["path"].parent for w in worktrees(main)}:
            for left in d.glob(TIDIED + "*"):
                shutil.rmtree(left, ignore_errors=True)
                say(f"deleted {left}: a removal cut half way")
    lanes, at = worktrees(main), STATE / "tidy-worktree-at"   # the last one judged: a pass cut short is taken up after it
    last = at.read_text().strip() if at.is_file() else ""
    names = [str(w["path"]) for w in lanes]
    worked = lanes_worked()
    k = names.index(last) + 1 if last in names else 0
    for w in lanes[k:] + lanes[:k]:
        tick()
        wt = w["path"]
        if not dry:
            at.parent.mkdir(parents=True, exist_ok=True)
            at.write_text(str(wt))
        if wt.name == "ready" and wt.parent.name == "wt":   # the shared test's own tree (tooling/ready_build.sh)
            continue
        if not wt.is_dir():
            continue
        gd = git(wt, "rev-parse", "--path-format=absolute", "--git-dir", check=False).stdout.strip()
        if gd and (Path(gd) / "tidy-landed").exists() and not lock_live(w["lock"]):
            say(f"would finish removing {wt.name}" if dry else f"finishing the removal of {wt.name}")
            if not dry:
                remove_worktree(main, w, lambda s: None)
            continue
        why = busy(wt, w["lock"])
        idle = idle_hours(wt, IDLE_H) if why == "its lane's session is live" else None
        if why and not (idle is not None and idle >= LOCK_IDLE_H):
            say(f"keep {wt.name}: in use ({why})", always=False)
            continue
        # a named lane no warm agent works in has ended: an agent gone cold is never woken again. A young one may be an
        # agent's of few calls yet, so it waits as any other
        ended = wt.parent.name == LANES and wt.name not in worked and gd and _age_h(Path(gd) / "gitdir") >= IDLE_H
        need = min(ENDED_H, IDLE_H) if ended else IDLE_H
        if idle is None:
            idle = idle_hours(wt, need)
        if idle < need:
            say(f"keep {wt.name}: changed {idle:.1f} h ago (idle after {need:g} h)", always=False)
            continue
        try:
            left = unlanded(main, wt, ref)
        except RuntimeError as e:
            say(f"keep {wt.name}: could not be read ({e})")
            continue
        if left and why:   # a live session's worktree with work not on main: its lock holds, quietly
            say(f"keep {wt.name}: in use ({why}; {len(left)} files not on main)", always=False)
            continue
        if left:
            age = f"{idle / 24:.1f} days" if idle >= 48 else f"{idle:.0f} h"
            head = "; ".join(f"{f} ({why})" for f, why in left[:3]) + (f"; and {len(left) - 3} more" if len(left) > 3 else "")
            loud = f"ABANDONED WORK, idle {age}: decide it (land it with tooling/land.sh, or delete it). " if idle >= LOUD_H else ""
            say(f"{loud}keep {wt.name} (idle {age}): {len(left)} files not on main: {head}")
        elif dry:
            say(f"would remove worktree {wt.name} and branch {w['branch']} (idle {idle:.0f} h, everything in it is on main)")
        else:
            remove_worktree(main, w, say)
    if not dry:
        git(main, "worktree", "prune", check=False)
    # lane branches whose worktree is gone already: the same rule on the branch's tip
    held = {w["branch"] for w in worktrees(main)}
    refs = git(main, "for-each-ref", "--format=%(refname:short) %(committerdate:unix)", "refs/heads/").stdout.split("\n")
    for br, t in (ln.split() for ln in refs if ln.strip()):
        tick()
        idle = (time.time() - int(t)) / 3600
        if not br.startswith(LANE_BRANCH) or br in held or idle < IDLE_H:
            continue
        left = unlanded_commit(main, br, ref)
        if left:
            age = f"{idle / 24:.1f} days" if idle >= 48 else f"{idle:.0f} h"
            head = "; ".join(f"{f} ({why})" for f, why in left[:3]) + (f"; and {len(left) - 3} more" if len(left) > 3 else "")
            loud = "ABANDONED WORK: decide it (land it, or delete the branch). " if idle >= LOUD_H else ""
            say(f"{loud}keep branch {br} (no worktree, last commit {age} ago): {len(left)} files not on main: {head}")
        elif dry:
            say(f"would delete branch {br} (no worktree, everything on it is on main)")
        else:
            git(main, "branch", "-D", br, check=False)
            if git(main, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{br}", check=False).returncode == 0:
                git(main, "push", "-q", "origin", "--delete", br, check=False)
            say(f"deleted branch {br}: no worktree, everything on it is on main")
    return said


# --------------------------------------------------------------------------------------------- the disk

def _size(p: Path) -> int:
    if p.is_symlink() or p.is_file():
        return p.lstat().st_size
    n = 0
    for root, _, files in os.walk(p):
        tick()
        for f in files:
            tick()
            try:
                n += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return n


def _newest(p: Path) -> float:
    try:
        t = p.lstat().st_mtime
    except OSError:
        return time.time()
    if p.is_dir() and not p.is_symlink():
        for root, dirs, files in os.walk(p):
            tick()
            for n in (*files, *dirs):
                try:
                    t = max(t, os.lstat(os.path.join(root, n)).st_mtime)
                except OSError:
                    pass
    return t


STACK_ROOT = HOME / ".argonia" / "stack"   # the staged mods: stack.py's alone, never the tidy's


def _rm(p: Path):
    try:
        under = Path(os.path.abspath(p)).is_relative_to(Path(os.path.abspath(STACK_ROOT)))
    except ValueError:
        under = False
    if under:   # what the game's mods hold is changed only by stack.py's own named commands (stage, prune, evict)
        raise RuntimeError(f"tidy: refused to delete {p}: under {STACK_ROOT}, which only stack.py changes")
    if p.is_dir() and not p.is_symlink():
        shutil.rmtree(p, ignore_errors=True)
    else:
        p.unlink(missing_ok=True)


def stale_jobs(jobs: Path, now: float, days: float = JOB_DAYS) -> list[tuple[str, list[Path]]]:
    """The spool files of each job that ended more than `days` ago. A queued or running job, a job whose
    process lives, the counters, the locks and the slots are never listed."""
    groups: dict[str, list[Path]] = {}
    exts = ("log.interrupted", "boot", "cmd", "cwd", "env", "log", "pid", "rc", "seq", "state", "unit", "gpu", "lane",
            "machine", "started")
    for f in jobs.iterdir():
        if f.name.startswith(".") or not f.is_file():
            continue
        if f.name.startswith("RESUMED-"):
            groups.setdefault(f.name, []).append(f)
            continue
        ext = next((e for e in exts if f.name.endswith("." + e)), None)
        if ext:
            groups.setdefault(f.name[: -len(ext) - 1], []).append(f)
    out = []
    for name, files in sorted(groups.items()):
        if now - max(f.stat().st_mtime for f in files) < days * 86400:
            continue
        if not name.startswith("RESUMED-"):
            state = (jobs / f"{name}.state").read_text().strip() if (jobs / f"{name}.state").exists() else ""
            try:
                pid = int((jobs / f"{name}.pid").read_text().strip())
            except (OSError, ValueError):
                pid = 0
            if _alive(pid) or (state in ("queued", "running") and not (jobs / f"{name}.rc").exists()):
                continue  # live, or cut off and owed a relaunch by job_resume.sh
        out.append((name, files))
    return out


def session_procs() -> set[str]:
    """The session ids live processes carry (CLAUDE_CODE_SESSION_ID in the environment of every shell, job and
    subagent a session starts)."""
    out = set()
    for p in Path("/proc").glob("[0-9]*"):
        try:
            env = (p / "environ").read_bytes()
        except OSError:
            continue
        i = env.find(b"CLAUDE_CODE_SESSION_ID=")
        if i >= 0 and (i == 0 or env[i - 1] == 0):
            out.add(env[i + 23:].split(b"\0", 1)[0].decode(errors="replace"))
    return out


def session_live(sid: str, now: float, procs: set[str], days: float = SESSION_DAYS, projects: Path = None) -> str | None:
    """Why a session counts as live, or None: a process of it runs, or its transcript (its own file or any file
    of its folder, under whichever project holds it) was written within `days`. A session that waits on a long
    job or on its owner writes nothing for hours and is still live: only days of silence end it."""
    if sid in procs:
        return "a process of the session runs"
    projects = projects or HOME / ".claude/projects"
    newest = 0.0
    for t in (*projects.glob(f"*/{sid}.jsonl"), *projects.glob(f"*/{sid}")):
        newest = max(newest, _newest(t))
    if now - newest < days * 86400:
        return f"its transcript was written under {days:g} days ago"
    return None


def stale_scratch(now: float, days: float = JOB_DAYS, tmp: Path = None, projects: Path = None,
                  procs: set[str] = None) -> list[tuple[Path, str]]:
    """Scratch nothing reads any more. A session's scratch folder under /tmp/claude-<uid>/<project>/<session> goes
    only when the session is not live (session_live) and nothing in it changed for `days`; our tools' own temp
    folders under /tmp when nothing in them changed for `days`. Never a folder a process stands in."""
    tmp, uid, out = tmp or Path(tempfile.gettempdir()), os.getuid(), []
    procs = session_procs() if procs is None else procs
    cand: list[tuple[Path, str]] = []
    for base in tmp.glob(f"claude-{uid}"):
        for d in base.iterdir():
            if d.is_dir() and not d.is_symlink() and d.name.startswith("-"):  # a project's folder: one per session
                cand += [(s, "a past session's scratch") for s in d.iterdir()
                         if not session_live(s.name, now, procs, projects=projects)]
            else:
                cand.append((d, "session scratch"))
    for pat, what in (("lane_commit.*", "lane_commit scratch"), ("lane_cs.*", "lane_commit build scratch"),
                      ("lane_land.*", "lane_land scratch"), ("studio-shots-*", "studio test stills"),
                      ("studio-fixture-*", "studio test fixture"), ("pytest-of-*/pytest-*", "pytest temp")):
        cand += [(p, what) for p in tmp.glob(pat)]
    cwds = set()
    for p in Path("/proc").glob("[0-9]*"):
        try:
            cwds.add(Path(os.readlink(p / "cwd")))
        except OSError:
            pass
    for p, what in cand:
        try:
            if p.lstat().st_uid != uid or now - _newest(p) < days * 86400:
                continue
        except OSError:
            continue
        if any(_inside(c, p) for c in cwds):
            continue
        out.append((p, what))
    return out


def unused_joined(roots: list[Path], now: float, seals: Path | None = None, home: Path | None = None, days: float = 2) -> list[tuple[Path, str]]:
    """Joined models of fixed dressing (tools/places/joined.py) that no checkout's built place and no set of game files
    names, over `days` old. A model is named by its content, so a changed square leaves its old one behind. One the record
    of what is built lists (newworld/built/models) stays: what has been built stays built, and the check asks for it."""
    home = home or HOME / ".argonia/derived/argonia-joined/meshes/Argonia/Joined"
    old = [f for f in home.rglob("*.nif") if now - f.stat().st_mtime > days * 86400] if home.is_dir() else []
    if not old:
        return []
    named = set()
    for f in [*(p for r in _ticking(roots) for p in (r / "out/places/shards").glob("*/plan.json")), *(p for r in roots for p in (r / "out/places/plugin").glob("*.esp")),
              *(r / "newworld/built/models/argonia-joined.json" for r in roots if (r / "newworld/built/models/argonia-joined.json").is_file()),
              *(seals or HOME / ".argonia/state/seals").glob("*/places/plugin/*.esp")]:
        tick()
        named |= {m.decode().lower() for m in re.findall(rb"([0-9a-f]{12,16})\\?\.nif", f.read_bytes())}
    return [(f, "a joined model nothing built names") for f in old if f.stem.lower() not in named]


# Prefixes of the temp folders and files our tools make in /tmp (each cured at its maker so it deletes its own; these
# are what a killed run left). TEMP_LIMIT is how many of one prefix a tidy may find before it says so (check_temp).
TEMP_PREFIXES = ("argonia-strings*", "argonia-nostrings*", "argonia-nobsa*", "argonia-test-state-*", "argonia-no-blackout-*",
                 "argonia-due*", "bare.*", "land-main-*", "tmp.*", "places-strings*", "papyrus-check-*", "look-truth-*",
                 "pt-*", "ptb-*", "kitclean-*", "faults-stage-*", "pc-fixture-*", "devserver-saves-*", "addon-selftest*",
                 "copyname-selftest*", "talk-selftest*", "talkreach*", "formids-selftest-*", "blackout-audit-*")
TEMP_LIMIT = 5


def _held(tmp: Path) -> list[Path]:
    """Every folder a process stands in or has a file open in, under the temp dir."""
    held = []
    for p in Path("/proc").glob("[0-9]*"):
        for name in ["cwd", *(f"fd/{f.name}" for f in (p / "fd").glob("*") if (p / "fd").is_dir())]:
            try:
                q = Path(os.readlink(p / name))
            except OSError:
                continue
            if _inside(q, tmp):
                held.append(q)
    return held


def temp_leftovers(now: float, tmp: Path = None, minutes: float = None) -> list[tuple[Path, str]]:
    """Our tools' temp folders and files in /tmp that nothing holds and nothing touched for TEMP_MIN minutes."""
    tmp, uid = tmp or Path(tempfile.gettempdir()), os.getuid()
    minutes = TEMP_MIN if minutes is None else minutes
    held, out = _held(tmp), []
    for pat in TEMP_PREFIXES:
        for p in tmp.glob(pat):
            try:
                if p.lstat().st_uid != uid or now - _newest(p) < minutes * 60:
                    continue
            except OSError:
                continue
            if any(_inside(h, p) for h in held):
                continue
            out.append((p, f"a tool's temp {'folder' if p.is_dir() else 'file'} ({pat})"))
    for p in tmp.glob("[A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9][A-Za-z0-9]"):   # 550 empty ones, 2026-12-16
        try:
            if p.is_dir() and not p.is_symlink() and p.lstat().st_uid == uid and now - p.lstat().st_mtime >= minutes * 60 \
                    and not any(p.iterdir()) and not any(_inside(h, p) for h in held):
                out.append((p, "an empty six-character temp folder (a library's temp dir, never removed)"))
        except OSError:
            pass
    return out


def temp_counts(tmp: Path = None) -> dict[str, int]:
    """How many entries of each known prefix stand in /tmp now."""
    tmp = tmp or Path(tempfile.gettempdir())
    return {pat: n for pat in TEMP_PREFIXES if (n := len(list(tmp.glob(pat)))) > TEMP_LIMIT}


def old_subagent_transcripts(now: float, days: float = SUB_DAYS, projects: Path = None, procs: set[str] = None,
                             live_days: float = SESSION_DAYS) -> list[tuple[Path, str]]:
    """Subagent transcripts (<projects>/<project>/<session>/subagents/*) not written for `days`, of a session that is
    not live (session_live). A session's own top-level transcript is never listed."""
    projects = projects or HOME / ".claude/projects"
    procs = session_procs() if procs is None else procs
    out, live = [], {}
    for d in projects.glob("*/*/subagents"):
        sess = d.parent
        if d.is_symlink() or not d.is_dir():
            continue
        if sess.name not in live:
            live[sess.name] = session_live(sess.name, now, procs, live_days, projects)
        if live[sess.name]:
            continue
        for f in d.iterdir():
            try:
                if not f.is_symlink() and now - _newest(f) >= days * 86400:
                    out.append((f, f"a subagent transcript of a session that has ended, unwritten over {days:g} days"))
            except OSError:
                pass
    return out


TRANSCRIPT_DAYS = float(os.environ.get("TIDY_TRANSCRIPT_DAYS", "7"))  # the owner: older than a week, always


def old_transcripts(now: float, days: float = TRANSCRIPT_DAYS, projects: Path = None, procs: set[str] = None,
                    live_days: float = SESSION_DAYS) -> list[tuple[Path, str]]:
    """Every Claude transcript (<projects>/**/*.jsonl) not written for `days`, never one of a live session
    (session_live: its id is the transcript's name or a folder above it)."""
    projects = projects or HOME / ".claude/projects"
    procs = session_procs() if procs is None else procs
    out, live = [], {}
    for f in projects.rglob("*.jsonl") if projects.is_dir() else ():
        tick()
        try:
            if f.is_symlink() or now - f.stat().st_mtime < days * 86400:
                continue
        except OSError:
            continue
        rel = f.relative_to(projects).parts
        sid = rel[1].removesuffix(".jsonl") if len(rel) > 1 else f.stem
        if sid not in live:
            live[sid] = session_live(sid, now, procs, live_days, projects)
        if not live[sid]:
            out.append((f, f"a Claude transcript unwritten over {days:g} days"))
    return out


def empty_dirs(root: Path) -> list[Path]:
    """Folders under root left empty, deepest first (root itself stays)."""
    out = []
    for d, dirs, files in os.walk(root, topdown=False):
        tick()
        p = Path(d)
        if p != root and not files and all(q in out for q in (p / x for x in dirs)):
            out.append(p)
    return out


def _running_uses(root: Path) -> bool:
    """Does a live process run from, stand in or carry on its command line a path under `root`?"""
    r = str(root)
    for p in Path("/proc").glob("[0-9]*"):
        try:
            if os.readlink(p / "exe").startswith(r) or _inside(Path(os.readlink(p / "cwd")), root):
                return True
            if r.encode() in (p / "cmdline").read_bytes():
                return True
        except OSError:
            pass
    return False


def old_vscode_servers(servers: Path = None) -> list[tuple[Path, str]]:
    """VS Code CLI servers (Stable-*) but the newest by modification time and any a running process uses."""
    servers = servers or HOME / ".vscode/cli/servers"
    found = sorted((d for d in servers.glob("Stable-*") if d.is_dir() and not d.is_symlink()),
                   key=lambda d: d.stat().st_mtime, reverse=True)
    return [(d, "an old VS Code server") for d in found[1:] if not _running_uses(d)]


def old_claude_versions(versions: Path = None, current: Path = None) -> list[tuple[Path, str]]:
    """Claude CLI versions but the one `claude` resolves to, the newest other, and any a process runs."""
    versions = versions or HOME / ".local/share/claude/versions"
    if current is None:
        c = shutil.which("claude", path=f"{HOME}/.local/bin:{os.environ.get('PATH', '')}")
        current = Path(c).resolve() if c else None
    vs = sorted((v for v in versions.iterdir() if not v.is_symlink()), key=lambda v: v.stat().st_mtime, reverse=True) \
        if versions.is_dir() else []
    keep = [v for v in vs if current and (v == current or _inside(current, v))]
    keep += [v for v in vs if v not in keep][:1]
    return [(v, "an old Claude CLI version") for v in vs if v not in keep and not _running_uses(v)]


def big_pip_cache(cache: Path = None, mb: float = None) -> list[tuple[Path, str]]:
    cache, mb = cache or HOME / ".cache/pip", PIP_MB if mb is None else mb
    if cache.is_dir() and not cache.is_symlink() and _size(cache) > mb * 2**20:
        return [(cache, f"the pip cache, over {mb:g} MB (pip refetches what it needs)")]
    return []


# the navmesh tool's input rasters (tools/navmesh/inputs.py): written whole at the start of every build and read
# only by that build's own check, so a build's leftover rasters are rubbish once it has ended (300 MB each)
NAV_RASTERS = ("out/places/draft_check/*/navmesh/in", "out/places/draft_check/*/navmesh/*/in", "out/places/navmesh/*/in", "out/places/plan/navmesh/*/in",
               "out/newworld/navmesh-samples/*/in", "out/newworld/navmesh-sample/*/in")
DAY = 86400


def old_place_tools(main: Path, lanes: list[Path]) -> list[tuple[Path, str]]:
    """Each tree's copy of the place builder (out/tools/<sha1 of the tree's path, 8 hex>/, tools/places/build.py
    TREE; 28 MB each) but those of the main tree and of the worktrees that exist."""
    import hashlib
    import re
    d = main / "out/tools"
    live = {hashlib.sha1(str(t.resolve()).encode()).hexdigest()[:8] for t in lanes}
    return [(e, "a place builder copy of a worktree that is gone") for e in sorted(d.iterdir()) if d.is_dir()
            and e.is_dir() and not e.is_symlink() and re.fullmatch(r"[0-9a-f]{8}", e.name) and e.name not in live] \
        if d.is_dir() else []


def navmesh_sample_leftovers(main: Path, now: float, days: float = 1) -> list[tuple[Path, str]]:
    """What a navmesh sample run (tools/navmesh sample) left beside its verdicts: every file and folder of a sample
    but its check.json and build.json, untouched for `days` (the run prunes its own; this catches a cut-off one)."""
    out = []
    for d in (main / "out/newworld/navmesh-samples").glob("*"):
        if d.is_dir() and not d.is_symlink():
            out += [(e, "a navmesh sample's working files") for e in sorted(d.iterdir())
                    if e.name not in ("check.json", "build.json") and now - _newest(e) > days * DAY]
    return out


def _last_use(p: Path) -> float:
    st = p.stat()
    return max(st.st_mtime, st.st_atime)


def unused_keyed(cache: Path, now: float, days: float, what: str) -> list[tuple[Path, str]]:
    """Files of a cache kept under a key of their inputs, neither read nor written for `days` (a file system with
    relatime still marks a read once a day): their inputs moved on, so nothing asks for that key again."""
    if not cache.is_dir() or cache.is_symlink():
        return []
    return [(f, what) for f in sorted(cache.iterdir()) if f.is_file() and now - _last_use(f) > days * DAY]


def superseded(cache: Path, now: float, hours: float, what: str) -> list[tuple[Path, str]]:
    """Of a cache's `<name>-<key>.npz` files, every one but the newest of its name, neither read nor written for `hours`:
    the piece was built again, so its key is never asked for (2026-12-23: 1.3 of the kit blocks' 4 GB in one day)."""
    by: dict[str, list[Path]] = {}
    for f in cache.glob("*-*.npz") if cache.is_dir() and not cache.is_symlink() else ():
        by.setdefault(f.stem.rsplit("-", 1)[0], []).append(f)
    return [(f, what) for v in by.values() for f in sorted(v, key=lambda f: f.stat().st_mtime)[:-1]
            if now - _last_use(f) > hours * 3600]


ROW_MB = 40.0    # what one row of the draft check may keep of its earlier results: the newest two always, then the newest within this


def kept_results(root: Path, mb: float = ROW_MB) -> list[tuple[Path, str]]:
    """The draft check's kept results of one row past ROW_MB, the oldest first. Sixteen a row is little for most and 175 MB for
    a city's walking mesh; a result taken away is made again only by a lane still at those inputs."""
    out = []
    for r, _, fs in _ticking(os.walk(root)) if root.is_dir() else ():
        held = 0
        files = sorted(((f.stat().st_mtime, f.stat().st_size, f) for f in (Path(r) / n for n in fs if n.endswith(".json"))), reverse=True)
        for n, (_, size, f) in enumerate(files):
            held += size
            if n >= 2 and held > mb * 2**20:
                out.append((f, "an earlier kept result of a draft check row (made again on need)"))
    return out


def old_tables(cache: Path, now: float, hours: float = 2) -> list[tuple[Path, str]]:
    """Of the tables read from disk (tools/places/cold.py, `<name>.<key>.table`), each that no run opened for `hours` and that
    has a newer one of its name."""
    by: dict[str, list[Path]] = {}
    for f in cache.glob("*.table") if cache.is_dir() else ():
        by.setdefault(f.name.rsplit(".", 2)[0], []).append(f)
    return [(f, "an earlier table of the place tools (made again on need)") for v in by.values()
            for f in sorted(v, key=lambda f: f.stat().st_mtime)[:-1] if now - f.stat().st_mtime > hours * 3600]


PAGE_BUILD = ".page-build"    # projection.py and gallery.py leave it in the folder they build a page into


def page_builds(now: float, hours: float = 2, tmp: Path | None = None) -> list[tuple[Path, str]]:
    """A page built into a session's scratchpad to be sent, untouched for `hours`: it was sent, and is built again in seconds."""
    tmp = tmp or Path(tempfile.gettempdir())
    return [(m.parent, "a page built to be sent") for m in tmp.glob(f"claude-{os.getuid()}/*/*/scratchpad/*/{PAGE_BUILD}")
            if now - _newest(m.parent) > hours * 3600]


def kit_exports(lanes: Path, now: float, days: float = 1) -> list[tuple[Path, str]]:
    """A kit's export in a lane's work folder (its export.done stands), neither read nor written for `days`: taken in, and
    exported again from the kit's commit when it is wanted."""
    return [(d.parent, "a kit's export, taken in") for d in sorted(lanes.glob("*/work/*/export.done"))
            if not d.parent.is_symlink() and now - max((_last_use(f) for f in d.parent.rglob("*") if f.is_file()), default=now) > days * DAY]


def road_sites(kit: Path, now: float, days: float = 1) -> list[tuple[Path, str]]:
    """The working models of each road the kit has built (tools/newworld/roadkit.py: <route>/site, 1 GB for 55 roads): its export
    stands beside them, and a route whose line or code changes makes them anew whole. Their two marks go with them."""
    out = []
    for done in sorted(kit.glob("*/done.json")):
        d = done.parent
        site = d / "site"
        if site.is_dir() and (d / "ProjectDraft").is_dir() and now - max(done.stat().st_mtime, _newest(site)) > days * DAY:
            out += [(p, "a built road's working models") for p in (d / "site.ok", d / "export.ok", site) if p.exists()]
    return out


def whole_if_idle(p: Path, now: float, days: float, what: str) -> list[tuple[Path, str]]:
    """A folder its writer makes again on demand, nothing in it changed for `days`."""
    return [(p, what)] if p.is_dir() and not p.is_symlink() and now - _newest(p) > days * DAY else []


STILLS = (".png", ".jpg", ".jpeg", ".webp")


def raw_walk_films(films: Path = None) -> list[tuple[Path, str]]:
    """The raw recording of a walk film (300 MB a walk) once its cut film was made after it, for every walk but the
    current one (the cut film, captions and log stay)."""
    films = films or HOME / ".argonia/state/ingame-check/walkfilm"
    cur = (films / "current").read_text().strip() if (films / "current").is_file() else ""
    out = []
    for raw in sorted(films.glob("*/raw.mkv")) if films.is_dir() else []:
        film = raw.parent / "film.mp4"
        if raw.parent.name != cur and film.is_file() and film.stat().st_mtime >= raw.stat().st_mtime:
            out.append((raw, "a walk's raw recording whose cut film exists"))
    # a session's parts (session-X, session-Xb ...): the copied-off pieces once raw.mkv holds them, and every raw
    # recording once the session is cut and its films read by the inspectors (cut.done and inspected.done in its first
    # part's folder); the part recording now is never touched
    for d in sorted(films.glob("session-*")) if films.is_dir() else []:
        if not d.is_dir() or "--" in d.name or d.name == cur:
            continue
        first = films / d.name.rstrip("bcdefghijklmnopqrstuvwxyz")
        segs = list((d / "seg").glob("*.mkv"))
        read = (first / "cut.done").exists() and (first / "inspected.done").exists()
        if (d / "seg").is_dir() and (read or (d / "raw.mkv").is_file() and
                                     (d / "raw.mkv").stat().st_size >= 0.9 * sum(p.stat().st_size for p in segs)):
            out.append((d / "seg", "a session part's pieces, held whole in its raw.mkv or read"))
        if read and (d / "raw.mkv").is_file():
            out.append((d / "raw.mkv", "a cut session's raw recording, its films read by the inspectors"))
    return out


_NAME_BYTES = frozenset(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.@+-")


def still_names(b: bytes) -> set[str]:
    """Every still's file name a text holds, in one linear pass: each ".png", ".jpg", ".jpeg" or ".webp" is found and
    the name read back from it. A regex of the name's characters before the extension retried at every byte of a run
    and spun the tidy for hours on 0.9 GB of state (1 to 4 s a 2 MB file, measured 2026-12-11)."""
    low, out = b.lower(), set()
    for ext in (b".png", b".jpg", b".jpeg", b".webp"):
        i = low.find(ext)
        while i >= 0:
            j = i
            while j > 0 and b[j - 1] in _NAME_BYTES:
                j -= 1
            if j < i:
                out.add(b[j:i + len(ext)].decode())
            i = low.find(ext, i + len(ext))
    return out


STILLS_MB = 200.0   # what the in-game checks' old stills hold before any is looked for


def unnamed_stills(main: Path, now: float, days: float = JOB_DAYS, base: Path = None, at_least: float | None = None) -> list[tuple[Path, str]]:
    """In-game check stills (walk films aside) older than `days` whose file name no ledger, record or page names:
    the places' walk-faults rows, docs, the Atlas and dashboard pages and every record under ~/.argonia/state."""
    base = base or HOME / ".argonia/state/ingame-check"
    if not base.is_dir():
        return []
    old = [f for f in base.rglob("*") if f.suffix.lower() in STILLS and "walkfilm" not in f.parts and f.is_file()
           and now - f.stat().st_mtime > days * DAY]
    if sum(f.stat().st_size for f in old) < (STILLS_MB if at_least is None else at_least) * 2**20:
        return []    # their names are looked for through every ledger, 1.9 GB of them, at each pass: never for 66 MB
    named = set()
    roots = [main / "newworld", main / "docs", *main.glob("out/places/atlas*"), *main.glob("out/places/dashboard*"),
             base.parent]
    for r in roots:
        for f in ([r] if r.is_file() else r.rglob("*")):
            tick()
            if f.is_file() and f.suffix in (".jsonl", ".json", ".md", ".html", ".txt", ".yaml") and f.stat().st_size < 50 * 2**20:
                named.update(still_names(f.read_bytes()))
    return [(f, "an in-game check still no ledger names") for f in old if f.name not in named]


def system_caches(dry: bool, log) -> None:
    """The system's own rubbish, by passwordless sudo where the machine allows it: crash dumps, the apt package
    cache and the journal beyond 100 MB."""
    for cmd, what in ((["sh", "-c", "rm -f /var/crash/*.crash"], "crash dumps"), (["apt-get", "clean"], "apt cache"),
                      (["journalctl", "--vacuum-size=100M"], "journal over 100 MB")):
        if dry:
            log(f"would clear {what}")
            continue
        r = subprocess.run(["sudo", "-n", *cmd], capture_output=True, text=True)
        if r.returncode:
            log(f"{what} not cleared: {r.stderr.strip()[:120]}")


def look_leftovers(main: Path, lanes: list[Path], now: float, days: float = 1) -> list[tuple[Path, str]]:
    """Enlarged tiles cut from stills (`look tiles`, a folder <still>-tiles beside each; made again in a second) in
    the in-game check folder and every tree's look folder, and a place lane's own look stills, untouched for `days`."""
    out = []
    for base in (HOME / ".argonia/state/ingame-check", main / "out/places/look", *(t / "out/places/look" for t in lanes)):
        if base.is_dir() and not base.is_symlink():
            out += [(d, "enlarged tiles of a still (look tiles makes them again)") for d in _ticking(base.rglob("*-tiles"))
                    if d.is_dir() and now - _newest(d) > days * DAY]
    # a lane that draws through the main tree has its folder there, by its tree's hash (tools/places/build.py TREE)
    looks = main / "out/places/look"
    shared = [d for d in sorted(looks.iterdir()) if re.match(r"[0-9a-f]{8}", d.name) and d.is_dir()] if looks.is_dir() else []
    for look in (*(t / "out/places/look" for t in lanes), *shared):
        if look.is_dir() and not look.is_symlink():
            out += [(f, "a place lane's look still over a day old") for f in _ticking(look.rglob("*"))
                    if f.suffix.lower() in STILLS and f.is_file() and not f.parent.name.endswith("-tiles")
                    and now - f.stat().st_mtime > days * DAY]
    return out


def navmesh_rasters(trees: list[Path], now: float = 0):
    """Height, water and flag rasters of a navmesh build that has ended: its build.json (written last, after the
    build's own check) is newer than every raster, so nothing reads them again (`python -m tools.navmesh check`
    rebuilds them when they are gone). A build that runs now has no newer build.json, so its rasters stay. The
    world's own navmesh (out/newworld/plugin/navmesh) is the rebuild's and stays."""
    for t in trees:
        for pat in NAV_RASTERS:
            for d in _ticking(t.glob(pat)):
                stamp = d.parent / "build.json"
                ras = [f for f in sorted(d.iterdir()) if f.is_file() and f.suffix in (".f32", ".u8")]
                if ras and stamp.is_file() and stamp.stat().st_mtime >= max(f.stat().st_mtime for f in ras):
                    yield from ((f, "an ended navmesh build's input rasters (its check has run)") for f in ras)


def rm_raster(f: Path) -> bool:
    """Delete one listed raster, judged again now under its build's own lock (tools/navmesh out_lock): the list is minutes
    old by its turn, and a place's build runs one navmesh round after another, so a new round may have written it since."""
    import fcntl
    d = f.parent.parent
    with open(d.parent / f".{d.name}.lock", "w") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False   # a build is in this folder
        stamp = d / "build.json"
        if not (f.is_file() and stamp.is_file() and stamp.stat().st_mtime >= f.stat().st_mtime):
            return False
        _rm(f)
        return True


def _lanes(main: Path) -> list[dict]:
    try:
        return worktrees(main)
    except (RuntimeError, OSError):
        return []


def git_waits(main: Path) -> str | None:
    """Why the repository's clean-up does not start now: an update of the play machine, a landing or a level at work, or a
    tree mid-rebase. None: nothing is."""
    import fcntl
    gd = main / ".git"
    if (STATE / "play-machine-updating").exists():
        return "an update of the play machine is under way"
    for f in (gd / "land.lock", *sorted(gd.glob("worktrees/*/land.lock")), gd / "argonia-level.lock"):
        # a lane check (`make land`) holds its worktree's lock too, for minutes, in one lane or another at most hours: it
        # is no landing, and waited for the clean-up would never come
        if f.exists() and (f.name != "land.lock" or f.read_text(errors="replace").startswith("land.sh")):
            with f.open("a") as fh:
                try:
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError:
                    return f"{f.relative_to(gd)} is held"
    mid = [d for d in (gd, *gd.glob("worktrees/*")) if (d / "rebase-merge").exists() or (d / "rebase-apply").exists()]
    return f"{len(mid)} tree(s) mid-rebase" if mid else None


def git_loose(main: Path) -> int:
    for ln in git(main, "count-objects", "-v", check=False).stdout.splitlines():
        if ln.startswith("count:"):
            return int(ln.split()[1])
    return 0


def git_gc(main: Path, log, patience: float = 600) -> int:
    """`git gc --prune=2.weeks.ago`, timed: no object younger than two weeks is deleted, since other worktrees may be
    mid-commit; every worktree's HEAD, index and reflog count as reachable. Asked again here whether anything stands in the
    way, as the machine's admission may have held it back since the tidy started it; a landing's seconds are waited out, up
    to `patience` seconds, then the next tidy tries again. One at a time."""
    import fcntl
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "git-gc.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0
        till = time.monotonic() + patience
        while why := git_waits(main):
            if time.monotonic() > till:
                log(f"git housekeeping waits: {why}")
                return 0
            time.sleep(2)
        before, t = git_loose(main), time.monotonic()
        (main / ".git/gc.log").unlink(missing_ok=True)
        r = git(main, "gc", "--quiet", "--prune=2.weeks.ago", check=False)
        log(f"git gc --prune=2.weeks.ago: {'done' if r.returncode == 0 else 'failed: ' + r.stderr.strip()[:200]} in "
            f"{time.monotonic() - t:.0f} s ({before} loose objects before, {git_loose(main)} after)")
        return r.returncode


def git_housekeeping(main: Path, dry: bool, log, start=subprocess.Popen) -> None:
    """The repository's own clean-up, done on purpose: git's automatic one is off (gc.auto 0), as it could start
    inside any git command, a landing's among them, which then waited on it. When the loose objects pass the number git's own would
    start at (6,700, its default) or an earlier one left gc.log, `tidy.py gc` starts through the machine's admission in a
    session of its own, so no tidy waits on it and no budget cuts it short."""
    if not dry and git(main, "config", "gc.auto", check=False).stdout.strip() != "0":
        git(main, "config", "gc.auto", "0")
    loose, log_f = git_loose(main), main / ".git/gc.log"
    if loose < 6700 and not log_f.exists():
        return
    if why := git_waits(main):
        log(f"git housekeeping waits: {why}")
        return
    if dry:
        log(f"would run git gc --prune=2.weeks.ago ({loose} loose objects{', and remove .git/gc.log' if log_f.exists() else ''})")
        return
    heavy = HOME / ".argonia/bin/heavy"
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "git-gc.log").open("w") as out:
        start([*([str(heavy)] if heavy.exists() else []), sys.executable, str(Path(__file__).resolve()), "gc"], cwd=main,
              stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
    log(f"git gc started beside this tidy ({loose} loose objects; its end is said in tidy.log)")


def unnamed_sets(state: Path, now: float, days: float = 1) -> list[tuple[Path, str]]:
    """The sets of game files (<state>/seals/<key>) no mark names: not the one the play machine holds, the last checked
    nor the ready one (infra/gpu-box/deploy_keys.sh seal_named), and a day old by the newer of its folder's date
    and the date its list was made. None go while an update of the play machine runs (it copies the set it made, and the set
    it made that from), nor while no mark's own set is on the disk: the newest would be all there is."""
    try:
        if now - (state / "play-machine-updating").stat().st_mtime < DAY:
            return []
    except OSError:
        pass

    def made(d: Path) -> float:
        try:
            at = calendar.timegm(time.strptime(json.loads((d / "manifest.json").read_text())["at"], "%Y-%m-%dT%H:%M:%SZ"))
        except (OSError, ValueError, KeyError, TypeError):
            at = 0
        return max(at, d.stat().st_mtime)
    named = set()
    for f in ("play-machine", "copyable", "ready"):
        try:
            named.add(json.loads((state / f"{f}.json").read_text()).get("build"))
        except (OSError, ValueError):
            pass
    sets = [d for d in sorted((state / "seals").glob("*")) if d.is_dir() and not d.is_symlink()]
    if not any(d.name in named for d in sets):
        return []
    return [(d, "a set of game files no mark names") for d in sets if d.name not in named and now - made(d) > days * DAY]


UNREAD_DAYS = 1   # the finest a file system with relatime tells: a read is marked once a day


def converted_models(main: Path, now: float, need: float, hours: float = IDLE_H):
    """Under the floor: the studio's converted models and textures (out/places/assets), the longest unused first, until
    `need` bytes are found, never one used under `hours` ago (a hit touches the file, tools/places/assets/cache.py). Made
    again from the mods on the next ask: 3,362 models with their textures in 381 s (its warm report), 0.11 s each."""
    files = []
    for kind in ("mesh", "tex"):
        d = main / "out/places/assets" / kind
        for r, _, fs in _ticking(os.walk(d)) if d.is_dir() and not d.is_symlink() else ():
            for f in fs:
                try:
                    st = (Path(r) / f).stat()
                except OSError:
                    continue
                if now - st.st_mtime > hours * 3600:
                    files.append((st.st_mtime, st.st_size, Path(r) / f))
    for _, n, f in sorted(files):
        if need <= 0:
            return
        need -= n
        yield f, f"a converted model or texture unused for {hours:g} hours, the longest unused first (made again in 0.1 s on need)"


def unread_place_caches(main: Path, now: float, days: float) -> list[tuple[Path, str]]:
    """What the place tools make again on need from the mods and the place files, each kept under a key of its inputs, and
    neither read nor written for `days`: pieces' surfaces (shapes, an older version's among them), drawn meshes and
    textures, the measured hulls, sights and collisions; and the C# tool's builds of sources no tree has had since."""
    p = main / "out/places"
    dirs = [p / "shapes", p / "assets/mesh", p / "assets/tex", *(p / "cache" / d for d in ("carry", "collision", "hulls", "interior_navmesh", "sight"))]
    dirs.append(HOME / ".argonia/cache/placing")     # the surveys of outdoor spaces, the pieces' boxes
    out = [(Path(r) / f, "a place tool's cached piece nothing reads (made again on need)")
           for d in dirs if d.is_dir() and not d.is_symlink() for r, _, fs in _ticking(os.walk(d)) for f in fs
           if now - _last_use(Path(r) / f) > days * DAY]
    bins = HOME / ".argonia/plugin-bin"
    return out + [(d, "a build of the C# tool from sources nothing has now") for d in sorted(bins.glob("src-*"))
                  if d.is_dir() and now - d.stat().st_mtime > days * DAY]


def in_bucket(p: Path) -> bool:
    """The bucket's mods/ holds an archive of this name and size."""
    r = _run(["aws", "s3api", "head-object", "--bucket", "argonia-private-050977237313", "--key", f"mods/{p.name}",
              "--query", "ContentLength", "--output", "text"])
    return r.returncode == 0 and r.stdout.strip() == str(p.stat().st_size)


def old_archives(mods: Path, listed: set[str], now: float, held=in_bucket) -> list[tuple[Path, str]]:
    """In the mod archives' folder: a download cut off over a day ago, and a pack of ours under a name no manifest row
    gives it that the bucket holds at the same size, a day old or, under the floor, at once (`stack.py evict` sees only the
    archives rows name)."""
    out = []
    for f in sorted(mods.iterdir()) if mods.is_dir() else ():
        if f.name.endswith(".part") and now - f.stat().st_mtime > DAY:
            out.append((f, "a mod download cut off over a day ago"))
        elif f.name.startswith("built-") and f.suffix == ".tar" and f.name not in listed \
                and (now - f.stat().st_mtime > DAY or free_gb() < FLOOR_GB) and held(f):
            out.append((f, "an earlier pack of ours, in the bucket"))
    return out


def evict_archives(main: Path, dry: bool, log) -> int:
    freed, verb = 0, "would delete" if dry else "deleted"
    # cached mod archives the bucket's mods/ holds: stack.py evict checks each against the manifest's hash, uploads
    # what the bucket lacks, then deletes the local copy; a restage fetches it back. Archives no manifest row names
    # stay. Only once they are worth it (EVICT_GB) or the disk is under its floor: a small cache saves refetching.
    mods, stack = HOME / ".argonia/mods", main / "infra/gpu-box/stack.py"
    py = HOME / ".argonia/venv/bin/python"
    if mods.is_dir() and stack.exists() and py.exists():
        r = _run([str(py), "-c", "import sys,json; sys.path.insert(0, sys.argv[1]); import stack; "
                            "print(sum(stack.archive_path(m).stat().st_size for m in stack.manifest()['mods'] "
                            "if stack.archive_path(m).exists()))", str(stack.parent)])
        n = int(r.stdout.strip() or 0) if r.returncode == 0 else 0
        if n > EVICT_GB * 2**30 or (n and free_gb() < FLOOR_GB):
            freed += n
            log(f"{verb} {n / 2**30:.1f} GB of cached mod archives the bucket's mods/ holds (stack.py evict; a restage fetches them back)")
            if not dry:
                _run([str(py), str(stack), "evict"])   # cut short: each archive goes only once the bucket is seen to hold it
    return freed


def lane_scratch(root: Path, now: float, days: float = JOB_DAYS):
    for d in sorted(root.glob("*")) if root.is_dir() else ():
        if now - _newest(d) > days * DAY:
            yield d, "a lane's scratch folder or file untouched over two days"


def sets_and_packs(main: Path, now: float) -> list[tuple[Path, str]]:
    try:
        rows = json.loads((main / "mods/dependencies.json").read_text())["mods"]
        listed = {m.get("archive") or "" for m in rows if not m.get("sha256")}      # (stack.py archive_path: a pack of ours
        listed |= {f"{Path(m.get('archive') or '').stem}-{m['sha256'][:12]}.tar" for m in rows if m.get("sha256")}   # by its hash)
        old = old_archives(HOME / ".argonia/mods", listed, now)
    except (OSError, ValueError, KeyError):
        old = []
    return [*unnamed_sets(HOME / ".argonia/state", now), *old,
            *unused_keyed(HOME / ".argonia/state/bundle-parsed", now, JOB_DAYS, "a parsed source bundle nothing reads (parsed again on need)")]


def job_spools(dry: bool, log) -> int:
    jobs = stale_jobs(JOBS, time.time()) if JOBS.is_dir() else []
    n = sum(f.stat().st_size for _, fs in jobs for f in fs)
    if jobs:
        log(f"{'would delete' if dry else 'deleted'} the spool of {len(jobs)} jobs ended over {JOB_DAYS:g} days ago ({n / 2**20:.0f} MB, {JOBS})")
    for f in (f for _, fs in jobs for f in fs if not dry):
        f.unlink(missing_ok=True)
    return n


def transcripts_step(dry: bool, log) -> int:
    now, root = time.time(), HOME / ".claude/projects"
    n = delete_items([*old_subagent_transcripts(now), *old_transcripts(now)], dry, log)
    gone = empty_dirs(root) if root.is_dir() and not dry else []
    for d in gone:
        d.rmdir()
    if gone:
        log(f"deleted {len(gone)} empty transcript folders")
    return n


KIT_REPO = "codex-city-kit-builder"   # the owner's city kit, in the home folder: every kit lane works in a worktree of it


def kit_checkouts(kit: Path, dry: bool, log) -> int:
    """The kit's own lane worktrees, by a stricter rule than ours: gone once idle IDLE_H hours with no process or job in
    it, its commit on a branch of origin, and nothing in it but that commit's files (a ledger or an environment keeps it;
    its generated work/ keeps it a day, and is made again by the kit's export). `git worktree add` makes it again. The branch stays."""
    if not (kit / ".git").is_dir():
        return 0
    freed = 0
    for w in worktrees(kit):
        wt = w["path"]
        if not wt.is_dir() or w["lock"] or busy(wt):
            continue
        rows = git(wt, "status", "--porcelain", "--ignored", "-uall", check=False)
        own = [r for r in rows.stdout.splitlines() if not re.search(r"(^|/| )(__pycache__|\.pytest_cache|\.ruff_cache)/", r)]
        if rows.returncode or any(not r.startswith("!! work/") for r in own) or own and idle_hours(wt, 24) < 24:
            continue
        head = git(wt, "rev-parse", "HEAD").stdout.strip()
        if idle_hours(wt, IDLE_H) < IDLE_H or not git(kit, "branch", "-r", "--contains", head, check=False).stdout.strip():
            continue
        n = _size(wt)
        if not dry and git(kit, "worktree", "remove", str(wt), check=False).returncode:   # never --force: git asks again
            continue
        freed += n
        log(f"{'would remove' if dry else 'removed'} the kit checkout {wt} ({n / 2**20:.0f} MB; {head[:8]} is on origin)")
    return freed


def reap_looks(main: Path, dry: bool, log) -> None:
    """Look daemons of checkouts that are gone (tools/places/look/daemon.py reap)."""
    sys.path.insert(0, str(main))
    from tools.places.look.daemon import reap
    for line in reap(dry):
        log(f"{'would stop' if dry else 'stopped'} {line}")


def delete_items(items, dry: bool, log, rm=None) -> int:
    """Delete each (path, why) as it is found, so a step cut at its budget leaves done what it had found; one line for each
    why, with the count, the size and the largest. Returns the bytes."""
    by: dict[str, list] = {}
    try:
        for p, what in items:
            tick()
            n = _size(p)
            if not dry and (rm or _rm)(p) is False:
                continue
            row = by.setdefault(what, [0, 0, 0, p])
            row[0] += 1
            row[1] += n
            if n > row[2]:
                row[2:] = [n, p]
    finally:
        for what, (k, n, _, big) in by.items():
            log(f"{'would delete' if dry else 'deleted'} {k} ({what}; {n / 2**20:.0f} MB; the largest {big})")
    return sum(row[1] for row in by.values())


def tidy_steps(main: Path, dry: bool, log, quiet: bool = True) -> list[tuple[str, bool, object]]:
    """(name, always first, run) of every step of a pass. The ones marked are those that free the most (measured
    2026-12-24: rasters 7.5 GB in 22 sets, worktrees 0.3 to 1.4 GB each, scratch 6.8, decoded kit pieces 3.1): what
    ended lanes left first (worktrees, archives, kit checkouts), then what tools left; a new kind of
    large rubbish is a marked step. A step's work is found inside its run, never before it."""
    now, home = time.time(), HOME
    lanes = lambda: [w["path"] for w in _lanes(main)]  # noqa: E731

    def items(find, rm=None):
        return lambda: delete_items(find(), dry, log, rm)

    def kit_pieces():
        for d in ("kit-block", "kit-blocks"):
            c = home / ".argonia/cache" / d
            yield from superseded(c, now, 2, f"a kit piece's older build, decoded ({d})")
            yield from ((f, w) for f, w in unused_keyed(c, now, UNREAD_DAYS, f"a decoded kit piece nothing reads ({d})") if f.exists())

    return [
        ("worktrees", True, lambda: tidy_worktrees(main, dry, quiet, log) and None),
        ("cached mod archives", True, lambda: evict_archives(main, dry, log)),
        ("kit checkouts", True, lambda: kit_checkouts(home / KIT_REPO, dry, log)),
        ("navmesh input rasters", True, items(lambda: navmesh_rasters([main, *lanes()], now), rm_raster)),
        ("place tools' earlier tables and results", True, items(lambda: [*old_tables(home / ".argonia/cache/cold", now),
                                                                          *kept_results(home / ".argonia/state/draft-rows")])),
        ("kit exports and built roads", True, items(lambda: [*kit_exports(home / "kit-lanes", now), *road_sites(main / "out/newworld/roadkit", now)])),
        ("page builds", True, items(lambda: page_builds(now))),
        ("game file sets and earlier packs", True, items(lambda: sets_and_packs(main, now))),
        ("decoded kit pieces", True, items(kit_pieces)),
        ("place tools' unread pieces", True, items(lambda: unread_place_caches(main, now, UNREAD_DAYS) if free_gb() < FLOOR_GB else ())),
        ("lane scratch", True, items(lambda: lane_scratch(home / ".argonia/scratch", now))),
        # last of the large ones: it takes only what the others left short of the floor
        ("converted models", True, items(lambda: converted_models(main, now, (FLOOR_GB - free_gb()) * 2**30))),
        ("transcripts", False, lambda: transcripts_step(dry, log)),
        ("session and tool scratch", False, items(lambda: stale_scratch(now))),
        ("place builder copies", False, items(lambda: old_place_tools(main, lanes()))),
        ("joined dressing models", False, items(lambda: unused_joined([main, *lanes()], now))),
        ("raw walk films", False, items(raw_walk_films)),
        ("look tiles and lane stills", False, items(lambda: look_leftovers(main, lanes(), now))),
        ("VS Code servers", False, items(old_vscode_servers)),
        ("Claude CLI versions", False, items(old_claude_versions)),
        ("pip cache", False, items(big_pip_cache)),
        ("npm cache", False, items(lambda: whole_if_idle(home / ".npm/_cacache", now, JOB_DAYS, "the npm download cache (refetched on need)"))),
        ("studio compressed copies", False, items(lambda: whole_if_idle(home / ".argonia/cache/studio-z", now, 0, "the studio's old compressed copies"))),
        ("navmesh sample working files", False, items(lambda: navmesh_sample_leftovers(main, now))),
        ("soundscape sources", False, items(lambda: whole_if_idle(home / ".argonia/cache/listen", now, 1,
                                                                  "the soundscape mixer's extracted sources (extracted again for the next render)"))),
        ("questform base index answers", False, items(lambda: unused_keyed(home / ".argonia/cache/baseindex", now, JOB_DAYS,
                                                                          "a base index answer of inputs since changed"))),
        ("job spools", False, lambda: job_spools(dry, log)),
        ("merge leftovers", False, items(lambda: merge_leftovers([main, *lanes()], now))),
        ("temp leftovers", False, lambda: temp_step(now, dry, log)),
        ("look daemons", False, lambda: reap_looks(main, dry, log)),
        ("unnamed in-game stills", False, items(lambda: unnamed_stills(main, now))),
        ("git housekeeping", False, lambda: git_housekeeping(main, dry, log)),
        # the real machine alone, never a test's home
        *([("system caches", False, lambda: system_caches(dry, log))] if home == Path(os.path.expanduser("~")) else ()),
    ]


def merge_leftovers(trees: list[Path], now: float, hours: float = 1) -> list[tuple[Path, str]]:
    """Git's own temporary files of a merge driver (`.merge_file_XXXXXX`, three a file), left in a tree where git was
    killed inside a merge (this tool's time limit on `merge-tree` is one such: six in the main tree, 2026-12-24)."""
    return [(f, "a merge's temporary file, its git gone") for t in trees for f in Path(t).glob(".merge_file_*")
            if f.is_file() and now - f.lstat().st_mtime > hours * 3600]


def temp_step(now: float, dry: bool, log) -> int:
    n = delete_items(temp_leftovers(now), dry, log)
    for pat, k in temp_counts().items():
        log(f"temp leftovers remain: {k} entries of {pat} in {tempfile.gettempdir()} (a maker leaks, or runs hold them)")
    return n


def step_order(steps: list, kept: dict) -> list:
    """The marked steps in their order, then what the last pass never reached, then what it cut short, then the rest."""
    rank = {"unreached": 0, "cut": 1}
    return [s for s in steps if s[1]] + sorted((s for s in steps if not s[1]), key=lambda s: rank.get(kept.get(s[0]), 2))


def run_steps(steps: list, log, kept_at: Path | None) -> list[str]:
    """Run each step inside the pass's budget. A step may take half of what is left, so none keeps the budget from those
    after it; a later step the last pass cut may take all of it, so one longer than half still ends. A step that fails is
    said and the next one runs. `kept_at` holds what each came to, for the next pass. Returns the steps not finished."""
    global _deadline
    end, kept = _deadline, {}
    if kept_at:
        try:
            kept = json.loads(kept_at.read_text())
        except (OSError, ValueError):
            pass
    came = {name: "unreached" for name, _, _ in steps}
    try:
        for name, first, run in step_order(steps, kept):
            t = time.monotonic()
            if t >= end:
                break
            _deadline = end if end == float("inf") or (not first and kept.get(name) == "cut") else t + (end - t) / 2
            try:
                run()
                came[name] = "done"
            except OverBudget:
                came[name] = "cut"
                log(f"{name}: cut at {time.monotonic() - t:.0f} s, taken up again by the next pass")
            except Exception as e:  # noqa: BLE001  one step's fault never keeps the disk from the others
                came[name] = "failed"
                log(f"{name}: not done ({type(e).__name__}: {str(e)[:160]})")
    finally:
        _deadline = end
        if kept_at:
            kept_at.parent.mkdir(parents=True, exist_ok=True)
            kept_at.write_text(json.dumps(came, indent=1))
    return [f"{n} {c}" for n, c in came.items() if c != "done"]


def tidy_disk(main: Path, dry: bool, log, quiet: bool = True, only: set[str] | None = None) -> list[str]:
    """Every step of the disk and the worktrees, or the named ones. Returns the steps not finished."""
    steps = tidy_steps(main, dry, log, quiet)
    wrong = (only or set()) - {s[0] for s in steps}
    if wrong:
        raise SystemExit(f"tidy: no step {', '.join(sorted(wrong))}; the steps are: {', '.join(s[0] for s in steps)}")
    return run_steps([s for s in steps if not only or s[0] in only], log, None if dry or only else STATE / "tidy-steps.json")


# ------------------------------------------------------------------------------------------- the bucket

PRUNED = ("nw/terrain/", "nw/plugin/", "nw/lod/")  # the only prefixes anything is ever deleted from
GRACE_H = float(os.environ.get("TIDY_BUCKET_GRACE_H", "24"))  # nothing younger goes: a job may still be writing it


def bucket_plan(objects: list[dict], refs: dict[str, dict[str, str]], now: float, grace_h: float = GRACE_H):
    """objects: [{key, size, mtime}]. refs: {prefix: {build id: why it is kept}}.
    Returns (delete, keep, other): builds as (prefix + id, bytes, [keys], why); other: {prefix: (count, bytes)}.
    A build under a pruned prefix is kept when a reference names it, when it is the newest there, or when any
    object of it is younger than the grace; every other build goes. Nothing outside PRUNED is ever deleted."""
    builds: dict[tuple[str, str], list[dict]] = {}
    other: dict[str, list[int]] = {}
    for o in objects:
        pre = next((p for p in PRUNED if o["key"].startswith(p)), None)
        if pre is None:
            top = "/".join(o["key"].split("/")[:2 if o["key"].startswith("nw/") else 1]) + "/"
            c = other.setdefault(top, [0, 0])
            c[0] += 1
            c[1] += o["size"]
            continue
        bid = o["key"][len(pre):].split("/")[0]
        bid = bid[:-4] if bid.endswith(".tar") else bid
        builds.setdefault((pre, bid), []).append(o)
    newest = {}
    for (pre, bid), objs in builds.items():
        t = max(o["mtime"] for o in objs)
        if pre not in newest or t > newest[pre][1]:
            newest[pre] = (bid, t)
    delete, keep = [], []
    for (pre, bid), objs in sorted(builds.items()):
        size, keys, t = sum(o["size"] for o in objs), [o["key"] for o in objs], max(o["mtime"] for o in objs)
        why = refs.get(pre, {}).get(bid)
        if not why and newest[pre][0] == bid:
            why = "the newest there"
        if not why and now - t < grace_h * 3600:
            why = f"written under {grace_h:g} h ago"
        if why:
            keep.append((pre + bid, size, keys, why))
        else:
            delete.append((pre + bid, size, keys, "no reference names it and a newer one exists"))
    return delete, keep, {k: tuple(v) for k, v in other.items()}


def _json(p: Path):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def bucket_refs(main: Path, objects: list[dict]) -> dict[str, dict[str, str]]:
    """What the repo, the build outputs and the play machine's records name, read from the main tree and from
    every lane worktree (a lane may have re-seated a place or built a world that has not landed yet)."""
    refs: dict[str, dict[str, str]] = {p: {} for p in PRUNED}
    trees = [main, *(w["path"] for w in worktrees(main))]
    for t in trees:
        tag = "" if t == main else f" (worktree {t.name})"
        b = _json(t / "out/newworld/terrain/build.json")
        if b and b.get("id"):
            refs["nw/terrain/"].setdefault(b["id"], f"the current terrain build, out/newworld/terrain/build.json{tag}")
        held = _json(t / "newworld/sources/terrain_held.json") or {}
        for place, row in (held.get("places") or {}).items():
            if row.get("terrain_build"):
                refs["nw/terrain/"].setdefault(row["terrain_build"], f"{place}'s held ground, newworld/sources/terrain_held.json{tag}")
        man = _json(t / "out/newworld/plugin/land/manifest.json") or {}
        key = (_json(t / "out/newworld/plugin/ArgoniaNewWorld.json") or {}).get("key", "")
        for bid in {man.get("build_id"), key.split(":")[0]} - {None, ""}:
            refs["nw/plugin/"].setdefault(bid, f"the current world file, out/newworld/plugin{tag}")
    # the world file on the play machine: lod.sh send records its hash and time in out/newworld/verify/play-esm.sha256;
    # it was sent from the build current then, so it is the newest world file uploaded up to that time
    sent = main / "out/newworld/verify/play-esm.sha256"
    if sent.exists():
        t_sent = sent.stat().st_mtime
        esms = [o for o in objects if o["key"].startswith("nw/plugin/") and o["key"].endswith(".esm") and o["mtime"] <= t_sent]
        if esms:
            bid = max(esms, key=lambda o: o["mtime"])["key"].split("/")[2]
            refs["nw/plugin/"].setdefault(bid, "the world file on the play machine (sent "
                                          + time.strftime("%F %H:%M", time.gmtime(t_sent)) + ", out/newworld/verify/play-esm.sha256)")
    # the LOD on the play machine: lod.sh run marks each finished step per input key; the key whose last step
    # (dyndolod) finished most recently is the LOD the machine holds
    for m in (HOME / ".argonia/lod-steps").glob("nw-*"):
        done = sorted(m.glob("*/dyndolod"), key=lambda p: p.stat().st_mtime)
        if done:
            refs["nw/lod/"].setdefault(done[-1].parent.name, f"the LOD on {m.name[3:]} (~/.argonia/lod-steps/{m.name})")
    # anything a manifest in the repo names
    for o in objects:
        pre = next((p for p in PRUNED if o["key"].startswith(p)), None)
        if pre:
            bid = o["key"][len(pre):].split("/")[0].removesuffix(".tar")
            if bid not in refs[pre]:
                r = git(main, "grep", "-l", "-F", bid, "--", "*.json", check=False)
                if r.stdout.strip():
                    refs[pre][bid] = f"named by {r.stdout.split()[0]}"
    return refs


def bucket_listing(bucket: str = BUCKET) -> list[dict]:
    aws = shutil.which("aws") or str(HOME / ".local/bin/aws")
    r = subprocess.run([aws, "s3api", "list-objects-v2", "--bucket", bucket, "--output", "json",
                        "--query", "Contents[].[Key,Size,LastModified]"], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"bucket listing failed: {r.stderr.strip()[:200]}")
    import datetime
    return [{"key": k, "size": s, "mtime": datetime.datetime.fromisoformat(t).timestamp()}
            for k, s, t in (json.loads(r.stdout or "null") or [])]


def tidy_bucket(main: Path, dry: bool, quiet: bool, log, bucket: str = BUCKET) -> None:
    objects = bucket_listing(bucket)
    delete, keep, other = bucket_plan(objects, bucket_refs(main, objects), time.time())
    gb = lambda n: f"{n / 2**30:.2f} GB"  # noqa: E731
    for name, size, keys, why in delete:
        log(f"{'would delete' if dry else 'deleted'} s3://{bucket}/{name} ({len(keys)} objects, {gb(size)}): {why}")
        if not dry:
            aws = shutil.which("aws") or str(HOME / ".local/bin/aws")
            for k in keys:
                subprocess.run([aws, "s3", "rm", "--only-show-errors", f"s3://{bucket}/{k}"], check=True, timeout=600)
    if not quiet:
        for name, size, keys, why in keep:
            log(f"keep s3://{bucket}/{name} ({gb(size)}): {why}")
        for pre, (n, size) in sorted(other.items()):
            log(f"keep s3://{bucket}/{pre} ({n} objects, {gb(size)}): "
                + ("the mod cache, never touched" if pre == "mods/" else "no rule deletes here"))
        total = sum(o["size"] for o in objects) - (0 if dry else sum(s for _, s, _, _ in delete))
        log(f"bucket: {gb(total)}" + (f" ({gb(sum(s for _, s, _, _ in delete))} would go)" if dry and delete else ""))


# ---------------------------------------------------------------------------------------------- command

def free_gb() -> float:
    s = os.statvfs("/")
    return s.f_bavail * s.f_frsize / 2**30


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tidy")
    t.add_argument("--dry-run", action="store_true", help="print exactly what would go and why, and what is kept")
    t.add_argument("--quiet", action="store_true", help="only what was removed, and work kept that needs a decision")
    t.add_argument("--disk-only", action="store_true", help="worktrees and disk, never the bucket (the low-disk path)")
    t.add_argument("--bucket", action="store_true", help="the bucket pass now, whatever its once-a-day stamp says")
    t.add_argument("--only", help="only these steps, by name, commas between (a wrong name lists them); whatever is free")
    for name in ("landed", "remove"):
        p = sub.add_parser(name)
        p.add_argument("worktree")
    sub.add_parser("gc", help="git's clean-up of the repository now, unless an update, a landing or a level is at work")
    a = ap.parse_args(argv)
    root = main_tree()
    if a.cmd == "gc":
        return git_gc(root, lambda s: (note(s), print(f"tidy: {s}", flush=True)))
    if a.cmd in ("landed", "remove"):
        wt = Path(a.worktree).resolve()
        w = next((w for w in worktrees(root) if w["path"] == wt), None)
        if w is None:
            print(f"tidy: {wt} is not a lane worktree of {root}", file=sys.stderr)
            return 2
        git(root, "fetch", "-q", "origin", check=False)
        left = unlanded(root, wt)
        for f, why in left:
            print(f"{f}: {why}")
        if left:
            print(f"{wt.name}: {len(left)} files not on main; kept", file=sys.stderr)
            return 1
        if a.cmd == "remove":
            why = busy(wt, w["lock"])
            if why:
                print(f"{wt.name}: everything is on main, but it is in use ({why}); kept", file=sys.stderr)
                return 1
            remove_worktree(root, w, lambda s: (note(s), print(s)))
        else:
            print(f"{wt.name}: everything in it is on main")
        return 0

    return tidy(a.dry_run, a.quiet, a.disk_only, a.bucket, root,
                only={x.strip() for x in a.only.split(",")} if a.only else None)


def note(s: str) -> None:
    """Every deletion's line with its time, however quietly the tidy ran: <state>/tidy.log, its newest half kept past 2 MB."""
    if "keep " in s:
        return
    p = STATE / "tidy.log"
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size > 2 << 20:
        b = p.read_bytes()
        p.write_bytes(b[b.index(b"\n", len(b) // 2) + 1:])
    with open(p, "a") as f:
        f.write(f"{time.strftime('%FT%TZ', time.gmtime())} {s}\n")


def tidy(dry: bool, quiet: bool, disk_only: bool, bucket: bool, root: Path, budget: float = None,
         only: set[str] | None = None) -> int:
    """One tidy pass: one at a time (a second call says so and returns), at once when the disk is above its floor and
    nothing asked for more, and never past the budget. Under --quiet it prints one line."""
    global _deadline
    t0 = time.monotonic()
    STATE.mkdir(parents=True, exist_ok=True)
    import fcntl
    lock = open(STATE / "tidy.lock", "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock.seek(0)
        print(f"tidy: already running ({lock.read().strip() or 'another tidy'}); this call returns", flush=True)
        return 0
    lock.seek(0)
    lock.truncate()
    lock.write(f"pid {os.getpid()} since {time.strftime('%H:%M:%S')}")
    lock.flush()
    before = free_gb()
    full = dry or bucket or only or not disk_only and os.environ.get("TIDY_FULL") == "1"
    if before >= FLOOR_GB and not full:
        # above the floor nothing needs room: only the week-old Claude transcripts go, as always (cheap, one glob)
        n = 0
        for what, items in (("Claude transcripts", old_transcripts(time.time())),
                            ("subagent transcripts", old_subagent_transcripts(time.time()))):
            for p, _ in items:
                n += _size(p)
                _rm(p)
                note(f"deleted {p} ({what} over a week old)")
        try:
            git_housekeeping(root, False, note)   # not for room: too many loose objects slow every git command
        except (RuntimeError, OSError) as e:
            note(f"git housekeeping: not done ({e})")
        print(f"tidy: {before:.1f} GB free, above the floor of {FLOOR_GB:g} GB; "
              f"{n / 2**20:.0f} MB of week-old transcripts deleted ({time.monotonic() - t0:.1f} s)", flush=True)
        return 0
    last_at = STATE / "tidy-last.json"
    if disk_only and quiet and not (dry or bucket or only) and before >= LOW_GB:   # a job's start waits on this pass
        try:
            last = json.loads(last_at.read_text())
        except (OSError, ValueError):
            last = {"at": 0, "free": 0}
        ago = (time.time() - last["at"]) / 60
        if 0 <= ago < AGAIN_MIN and last["free"] - before < AGAIN_GB:
            print(f"tidy: {before:.1f} GB free; a pass ended {ago:.0f} min ago, the next is due {AGAIN_MIN:g} min after it "
                  f"or {AGAIN_GB:g} GB down", flush=True)
            return 0
    _deadline = t0 + (BUDGET_S if budget is None else budget)
    said: list[str] = []

    def out(s):
        if not dry:
            note(s)
        said.append(s) if quiet else print(f"tidy: {s}", flush=True)
    stopped = ""
    try:
        git(root, "fetch", "-q", "origin", check=False)
        left = tidy_disk(root, dry, out, quiet, only)      # first: it is what frees room
        if left:
            stopped = f"not finished, the next tidy carries on: {', '.join(left)}; "
        stamp = STATE / "tidy-bucket.stamp"
        due = not stamp.exists() or time.time() - stamp.stat().st_mtime > BUCKET_EVERY_H * 3600
        if not disk_only and not only and (bucket or dry or due):
            try:
                tidy_bucket(root, dry, quiet, out)
                if not dry:
                    stamp.write_text(time.strftime("%FT%TZ", time.gmtime()))
            except (RuntimeError, subprocess.SubprocessError, OSError) as e:
                out(f"bucket pass skipped ({e}); it runs again next time")
    except OverBudget:
        stopped += f"stopped at its {_deadline - t0:.0f} s budget, the next tidy carries on; "
    finally:
        _deadline = float("inf")
    after = free_gb()
    if not (dry or only):
        last_at.write_text(json.dumps({"at": time.time(), "free": after}))
    line = (f"{after:.1f} GB free" + (f" ({after - before:.1f} GB freed)" if after - before > 0.05 else "")
            + f", {time.monotonic() - t0:.0f} s; " + stopped)
    if quiet:
        loud = [s for s in said if "ABANDONED" in s]
        line += (f"{len(loud)} kept with work not on main (tooling/disk.sh tidy --dry-run lists them)" if loud else "")
    print(f"tidy: {line.rstrip('; ')}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
