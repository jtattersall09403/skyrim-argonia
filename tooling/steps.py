#!/usr/bin/env python3
"""One runner for every step of the shared test: a step runs only when the content of what it reads has moved, and
each step leaves a row saying whether it ran, why, and what it cost.

    steps.py run NAME [inputs] -- CMD...     keeps the step (exit 0, CMD not run) when its key equals the key it last
                                             finished green with; otherwise runs CMD and, on exit 0, keeps the new key
    steps.py key NAME [inputs]               prints the key the step has now
    steps.py audit LOG                       exit 1, each named, for a step that ran with no input moved
    steps.py reads-keep NAME LOG             for a step keyed in deploy_keys.sh: keeps what its Python processes read
    steps.py reads-sum NAME                  those files and folders, each with its content's hash now (`none`: no list)

Inputs (any number of each):
    --version STEP     the step's declared output version (tools/output_versions.json): what stands for its tool's code
    --in FILE          a file by its bytes (a missing file counts as missing); one in a temporary folder by its name
    --tree PATHSPEC    the tracked content under a path as git holds it, with any uncommitted change and untracked
                       file; tests, prose, the time logs and, with --version, the tools' source are left out
    --names PATHSPEC   only which files exist under a path (their names): with --reads, what catches a new file
    --dir DIR          a folder outside git, by every file's bytes
    --env VAR          an environment variable's value
    --reads            also every file the step's Python processes opened, and every folder they listed, the last time
                       it ran (tooling/importlog/sitecustomize.py records them): a file it never opened cannot move
                       its key. A step with no kept list runs. A new file is caught by the folder listings it made
                       and by --names; tools' source is never an input (its --version stands for it), nor is a
                       file in a temporary folder (a copy staged there is declared by --in or --dir)

Keys and kept lists live in $DEPLOY_KEY_DIR (as infra/gpu-box/deploy_keys.sh), rows go to $ARGONIA_STEPS_LOG as JSON
lines: {"step", "ran", "why" (the inputs that moved), "wall", "cpu", "peak_gb", "rc"}.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
# what no step's output depends on (deploy_keys.sh KEY_NOISE and KEY_BUILD_NOISE) and, under a version, the tools'
# source (KEY_CODE)
NOISE = [":(exclude,glob)**/timelog.jsonl", ":(exclude,glob)**/STATE.md", ":(exclude,glob)**/walk-faults.jsonl",
         ":(exclude)tools/questform/provingground/proven.json", ":(exclude,glob)**/tests/**",
         ":(exclude,glob)**/test_*.py", ":(exclude,glob)**/conftest.py", ":(exclude,glob)**/*.md"]
CODE = [":(exclude,glob)tools/**/*.py", ":(exclude,glob)tools/**/*.cs", ":(exclude,glob)tools/**/*.sh",
        ":(exclude,glob)tools/**/*.csproj", ":(exclude,glob)tools/*.py", ":(exclude,glob)tooling/**/*.py",
        ":(exclude,glob)tooling/**/*.sh", ":(exclude,glob)infra/**/*.sh", ":(exclude,glob)infra/**/*.py"]
CODE_SUFFIX = (".py", ".pyc", ".cs", ".sh", ".csproj", ".so")


def key_dir() -> Path:
    d = Path(os.environ.get("DEPLOY_KEY_DIR") or
             Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia/state") / "deploy-keys")
    d.mkdir(parents=True, exist_ok=True)
    return d


_SHA: dict | None = None


def file_sha(p: Path) -> str:
    """A file's sha256, kept by its size, time and inode so a big file (the world file, 472 MB) is hashed once."""
    global _SHA
    try:
        st = p.stat()
    except OSError:
        return "missing"
    if p.is_dir():
        # which files a folder holds, a tool's source and the interpreter's own files apart (code is never an input)
        # nor, in the repository, a file no pass reads (a walk's ledger, a note: tooling/judged.py)
        names = sorted(n for n in os.listdir(p) if n != "__pycache__" and not n.endswith(CODE_SUFFIX) and _pass_reads(p / n))
        return "dir " + hashlib.sha256("\0".join(names).encode()).hexdigest()[:16]
    if st.st_size < 1 << 20:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    f = key_dir() / ".sha-cache.json"
    if _SHA is None:
        try:
            _SHA = json.loads(f.read_text())
        except (OSError, ValueError):
            _SHA = {}
    stamp = [st.st_size, st.st_mtime_ns, st.st_ino]
    got = _SHA.get(str(p))
    if got and got[0] == stamp:
        return got[1]
    h = hashlib.sha256()
    with open(p, "rb") as r:
        while b := r.read(1 << 22):
            h.update(b)
    _SHA[str(p)] = [stamp, h.hexdigest()[:16]]
    tmp = f.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(_SHA))
    os.replace(tmp, f)
    return _SHA[str(p)][1]


def _pass_reads(p: Path) -> bool:
    """False for a file of the repository that no pass reads (tooling/judged.py UNREAD: ledgers, notes, tests)."""
    try:
        rel = str(p.resolve().relative_to(REPO.resolve()))
    except ValueError:
        return True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import judged
    return not judged.UNREAD.search(rel)


def _git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout


def tree_parts(spec: str, code_out: bool, names_only: bool = False) -> dict[str, str]:
    """Each file under a pathspec with the hash of its content as the working tree holds it."""
    specs = [spec, *NOISE, *(CODE if code_out else [])]
    out = {}
    for ln in _git("ls-files", "-s", "--", *specs).splitlines():
        meta, _, path = ln.partition("\t")
        out[path] = "" if names_only else meta.split()[1][:16]
    changed = _git("diff", "HEAD", "--name-only", "--", *specs).split("\n")
    untracked = _git("ls-files", "-o", "--exclude-standard", "--", *specs).split("\n")
    for path in filter(None, changed + untracked):
        p = REPO / path
        if names_only:
            if p.exists():
                out[path] = ""
            else:
                out.pop(path, None)
        else:
            out[path] = file_sha(p)
    return out


def label(f: str) -> str:
    """How an input file is named in the record: a file in a temporary folder by its name alone, never its path."""
    p = Path(f)
    if not p.is_absolute():
        return f
    try:
        return str(p.resolve().relative_to(REPO))
    except ValueError:
        pass
    tmp = Path(os.environ.get("TMPDIR") or "/tmp")
    return f"staged/{p.name}" if str(p).startswith((str(tmp) + os.sep, "/tmp/")) else str(p)


def parts(a, reads: list[str] | None) -> dict[str, str]:
    """Every input of the step with its content hash: the record a stale step is explained from."""
    out: dict[str, str] = {}
    if a.version:
        sys.path.insert(0, str(REPO))
        from tools import output_versions
        out["version"] = output_versions.version(a.version)
    for f in a.files:
        out[label(f)] = file_sha(Path(f))
    for spec in a.trees:
        out.update(tree_parts(spec, bool(a.version)))
    for spec in a.names:
        out.update({f"name {k}": "" for k in tree_parts(spec, False, names_only=True)})
    for d in a.dirs:
        base = Path(d)
        for p in sorted(base.rglob("*")) if base.is_dir() else []:
            if p.is_file():
                out[f"{label(d)}/{p.relative_to(base)}"] = file_sha(p)
        if not base.is_dir():
            out[label(d)] = "missing"
    for v in a.envs:
        out[f"env {v}"] = os.environ.get(v, "")
    for r in reads or []:
        p = Path(r)
        out.setdefault(f"read {label(r) if p.is_absolute() else r}", file_sha(p if p.is_absolute() else REPO / p))
    return out


def key_of(ps: dict[str, str]) -> str:
    return hashlib.sha256(json.dumps(ps, sort_keys=True).encode()).hexdigest()[:16]


# where nothing a step reads is an input of ours: the system, the interpreters and their packages, temporary folders
# (a copy staged there is declared by --in or --dir), and files that only record a run
NOT_INPUT = ("/usr/", "/lib/", "/lib64/", "/bin/", "/sbin/", "/proc/", "/sys/", "/dev/", "/etc/", "/run/", "/tmp/",
             "/var/", "/opt/", "/snap/")
VOLATILE = ("timelog.jsonl", "heavy-estimates.json", "heavy-lock.json", "heap_floor.json")
# never a file: a database opened by address or in memory, a file being written; and a tool's kept answers, each
# already kept under the hash of what it read (out/places/cache, ~/.argonia/cache)
NOT_A_FILE = (":memory:", "file:")
KEPT_ANSWERS = ("/out/places/cache/", "/.argonia/cache/")


PLUGINS = (".esp", ".esm", ".esl", ".bsa")


def kept_reads(log: Path, plugins: bool = True) -> list[str]:
    """The files and folders a run's Python processes read, as inputs: a file of the repository by its path in it, any
    other by its full path; never a tool's source, git's own files, the system's or an interpreter's files, or
    anything in a temporary folder."""
    home = str(Path.home())
    skip = NOT_INPUT + tuple(f"{home}/{d}/" for d in (".dotnet", ".cache", ".nuget", ".local", ".argonia/venv", ".argonia/jobs", ".argonia/state", ".argonia/scratch", ".argonia/locks"))
    tmp = os.environ.get("TMPDIR")
    if tmp:
        skip += (os.path.realpath(tmp) + os.sep,)
    repo = os.path.realpath(REPO)
    keys = os.path.realpath(key_dir())
    out = set()
    for ln in log.read_text().splitlines() if log.exists() else []:
        p = Path(ln)
        if ln.startswith(NOT_A_FILE) or ".tmp" in p.name or any(k in ln + "/" for k in KEPT_ANSWERS):
            continue
        if (p.suffix in CODE_SUFFIX or p.suffix == ".log" or p.name in VOLATILE or "__pycache__" in p.parts
                or ".git" in p.parts or "site-packages" in p.parts or ln.startswith(keys)):
            continue
        if not plugins and p.suffix.lower() in PLUGINS:   # a plugin the step declares as a file or as a view of it
            continue
        if ln.startswith(repo + os.sep):   # the repository's own files, wherever the repository stands
            if _pass_reads(p):
                out.add(os.path.relpath(ln, repo))
        elif not ln.startswith(skip) and ln != repo:
            out.add(ln)
    return sorted(out)


def log_row(row: dict) -> None:
    f = os.environ.get("ARGONIA_STEPS_LOG")
    if f:
        with open(f, "a") as h:
            h.write(json.dumps(row) + "\n")


def moved(was: dict[str, str], now: dict[str, str]) -> list[str]:
    return sorted(k for k in set(was) | set(now) if was.get(k) != now.get(k))


def run(a, cmd: list[str]) -> int:
    kd = key_dir()
    rec = kd / f"{a.name}.step.json"
    try:
        last = json.loads(rec.read_text())
    except (OSError, ValueError):
        last = None
    reads = (last or {}).get("reads") if a.reads else None
    now = parts(a, reads)
    if last and last.get("key") == key_of(now) and not (a.reads and reads is None):
        print(f"{a.name}: inputs unchanged, kept")
        log_row({"step": a.name, "ran": False})
        return 0
    # a step that failed on these very inputs is red as it was, its lines said again, with no run: a red is cured by a
    # change, and the change moves an input (2026-12-15: a marker check red on a world file nothing had touched ran
    # again every pass, 31 s of processor and 133 to 363 s under load)
    redf = kd / f"{a.name}.red.json"
    try:
        red = json.loads(redf.read_text())
    except (OSError, ValueError):
        red = None
    if red and red.get("key") == key_of(parts(a, red.get("reads") if a.reads else None)):
        sys.stdout.write(red.get("out", ""))
        print(f"{a.name}: inputs unchanged, red as it was (rc {red['rc']})")
        log_row({"step": a.name, "ran": False, "red": True})
        return red["rc"]
    why = moved(last["parts"], now) if last else ["never run green here"]
    if last:
        print(f"{a.name}: stale: {len(why)} input(s) moved: {' '.join(why[:8])} ", file=sys.stderr)
    env = dict(os.environ)
    rlog = kd / f"{a.name}.reads.new"
    if a.reads:
        rlog.write_text("")
        env.update(ARGONIA_READ_LOG=str(rlog),
                   PYTHONPATH=f"{REPO / 'tooling/importlog'}{os.pathsep}{env['PYTHONPATH']}" if env.get("PYTHONPATH")
                   else str(REPO / "tooling/importlog"))
    t = time.time()
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    said: list[str] = []
    for ln in p.stdout:
        sys.stdout.write(ln)
        sys.stdout.flush()
        said.append(ln)
        del said[:-400]
    rc = p.wait()
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    log_row({"step": a.name, "ran": True, "why": why[:12], "wall": round(time.time() - t, 1),
             "cpu": round(u.ru_utime + u.ru_stime, 1), "peak_gb": round(u.ru_maxrss / 1e6, 2), "rc": rc})
    if rc == 0:
        new_reads = kept_reads(rlog) if a.reads else None
        after = parts(a, new_reads)
        tmp = rec.with_suffix(".tmp")
        tmp.write_text(json.dumps({"key": key_of(after), "parts": after, "reads": new_reads}))
        os.replace(tmp, rec)
        redf.unlink(missing_ok=True)
    else:
        new_reads = kept_reads(rlog) if a.reads else None
        redf.write_text(json.dumps({"key": key_of(parts(a, new_reads)), "reads": new_reads, "rc": rc, "out": "".join(said)}))
    rlog.unlink(missing_ok=True)
    return rc


def reads_keep(name: str, log: Path) -> int:
    """Keeps what a step's Python processes read (their read log) as <name>.reads, for a step keyed in
    deploy_keys.sh: the plugins apart, which such a step declares by file or by view."""
    f = key_dir() / f"{name}.reads"
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(kept_reads(log, plugins=False)))
    os.replace(tmp, f)
    log.unlink(missing_ok=True)
    return 0


def reads_sum(name: str) -> int:
    """One line for each file and folder the step read the last time it ran green, with its content's hash now;
    `none` when no list is kept (the step then runs)."""
    try:
        reads = json.loads((key_dir() / f"{name}.reads").read_text())
    except (OSError, ValueError):
        print("none")
        return 0
    for r in reads:
        p = Path(r)
        print(file_sha(p if p.is_absolute() else REPO / p), r)
    return 0


def audit(log: Path) -> int:
    bad = []
    for ln in log.read_text().splitlines() if log.exists() else []:
        r = json.loads(ln)
        if r.get("ran") and not r.get("why"):
            bad.append(r["step"])
    for b in bad:
        print(f"FAIL step {b} ran though no input of its had moved")
    return 1 if bad else 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd: list[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, cmd = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if argv[:1] == ["reads-keep"] and len(argv) == 3:
        return reads_keep(argv[1], Path(argv[2]))
    if argv[:1] == ["reads-sum"] and len(argv) == 2:
        return reads_sum(argv[1])
    ap.add_argument("verb", choices=("run", "key", "audit"))
    ap.add_argument("name")
    ap.add_argument("--version")
    ap.add_argument("--in", dest="files", action="append", default=[])
    ap.add_argument("--tree", dest="trees", action="append", default=[])
    ap.add_argument("--names", action="append", default=[])
    ap.add_argument("--dir", dest="dirs", action="append", default=[])
    ap.add_argument("--env", dest="envs", action="append", default=[])
    ap.add_argument("--reads", action="store_true")
    a = ap.parse_args(argv)
    if a.verb == "audit":
        return audit(Path(a.name))
    if a.verb == "key":
        try:
            reads = json.loads((key_dir() / f"{a.name}.step.json").read_text()).get("reads") if a.reads else None
        except (OSError, ValueError):
            reads = None
        print(key_of(parts(a, reads)))
        return 0
    if not cmd:
        ap.error("run needs `-- CMD...`")
    return run(a, cmd)


if __name__ == "__main__":
    sys.exit(main())
