"""A draft check row's result, kept on disk and keyed by the files it read.

`cached(name, fn)` runs `fn` with every file open, every module import and every directory listing recorded (the
interpreter's audit hook), and keeps its result beside the stamp of each thing read: a file in the repository by its
content, any other file (the bundles, the player's plugins) by its size and time, a directory by its names. A later
call, by any lane or by the main check, rechecks those stamps and returns the kept result when none moved; else it runs
`fn` again. So a row is recomputed exactly when something it read changed, never when anything else did, and nobody
lists a row's inputs by hand.

Kept under `~/.argonia/state/draft-rows/<name>/` (ARGONIA_DRAFT_ROWS overrides; ARGONIA_DRAFT_NOCACHE=1 runs every
row), the newest KEEP results a row, written whole by rename so lanes may share it.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
KEEP = 16
_rec: list[set] = []       # the read sets of the rows running now (a row inside a row records into both)
_hooked = False


def root() -> Path:
    return Path(os.environ.get("ARGONIA_DRAFT_ROWS") or Path.home() / ".argonia" / "state" / "draft-rows")


def _hook(event: str, args: tuple) -> None:
    if not _rec:
        return
    if event == "open":
        p, mode = args[0], args[1]
        if isinstance(p, int):
            return
        writes = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
            (isinstance(args[2] if len(args) > 2 else None, int) and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT))
        what = ("w" if writes else "f", os.fsdecode(p))
    elif event in ("os.listdir", "os.scandir"):
        p = args[0]
        if isinstance(p, int):
            return
        what = ("d", os.fsdecode(p if p is not None else "."))
    else:
        return
    for s in _rec:
        s.add(what)


_TOOL = 4            # a sys.monitoring tool id of our own (0-5 are free for tools; 0-2 and 5 are taken by debuggers,
_runs: list = []     # coverage and profilers)


def _code_start() -> set:
    """Begin recording the source file of every function that starts running; the set it fills."""
    ran: set = set()
    mon = getattr(sys, "monitoring", None)
    if mon is None:      # an interpreter without it: every module of ours loaded counts as run
        ran.update(m.__file__ for m in list(sys.modules.values()) if getattr(m, "__file__", None))
        ran.add(None)
        return ran
    _runs.append(ran)
    if len(_runs) == 1:
        try:
            mon.use_tool_id(_TOOL, "rowcache")
        except ValueError:
            pass

        def start(code, _offset):
            for r in _runs:
                r.add(code.co_filename)
            return mon.DISABLE        # once per function: the file is known
        mon.register_callback(_TOOL, mon.events.PY_START, start)
        mon.set_events(_TOOL, mon.events.PY_START)
    mon.restart_events()              # every function seen anew for this row, also those an earlier or outer row saw
    return ran


def _drop(stack: list, one: set) -> None:
    """Take `one` itself out of the stack: a nested row's set can equal its outer row's, and `list.remove` would then
    take the outer one out and leave the inner to be missed."""
    for i in range(len(stack) - 1, -1, -1):
        if stack[i] is one:
            del stack[i]
            return


def _code_stop(ran: set) -> None:
    mon = getattr(sys, "monitoring", None)
    if mon is None or None in ran:
        ran.discard(None)
        ran.update(m.__file__ for m in list(sys.modules.values()) if getattr(m, "__file__", None))
        return
    _drop(_runs, ran)
    if not _runs:
        mon.set_events(_TOOL, 0)
        mon.register_callback(_TOOL, mon.events.PY_START, None)
        mon.free_tool_id(_TOOL)


def note(path) -> None:
    """A file a row reads through a cache of its own (draft/io's parsed bundles): kept as read, as if opened."""
    for s in _rec:
        s.add(("f", os.fsdecode(path)))
    from tools.places import check_reads   # a place check reading through it stands on the same files
    check_reads.note_file(path)


def _install() -> None:
    global _hooked
    if not _hooked:
        sys.addaudithook(_hook)
        _hooked = True


def _norm(path: str) -> str:
    """A path as kept: one in the repository relative to it (`@/...`), so a result is shared by every worktree."""
    p = Path(path)
    p = (p if p.is_absolute() else Path.cwd() / p).resolve()
    return f"@/{p.relative_to(REPO)}" if p == REPO or REPO in p.parents else str(p)


HASH_UP_TO = 64 << 20   # a file outside the repository up to this size is stamped by its content, a larger one by size and time


_hashed: dict[str, tuple] = {}      # a file's content hash, by the state of the file it was taken from


def stamp(kind: str, path: str) -> str | None:
    """A thing read, as it stands now: a file's content hash (outside the repository only up to HASH_UP_TO: a larger
    one by its size and time), a directory's sorted names; None when it is gone."""
    inrepo = path.startswith("@/")
    p = REPO / path[2:] if inrepo else Path(path)
    try:
        if kind == "d":
            return hashlib.sha1("\0".join(sorted(os.listdir(p))).encode()).hexdigest()[:16]
        if not p.is_file():
            return None
        st = p.stat()
        if inrepo or st.st_size <= HASH_UP_TO:
            # hashed once a process while it stands: a place's 61 rooms each hashed the same few hundred files again
            # (80 s of one plan, 2026-12-23)
            now = (st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
            if (kept := _hashed.get(path)) is None or kept[0] != now:
                kept = _hashed[path] = (now, hashlib.sha1(p.read_bytes()).hexdigest()[:16])
            return kept[1]
        return f"{st.st_size}:{int(st.st_mtime)}"
    except OSError:
        return None


def _valid(entry: dict) -> bool:
    """Every thing it read stands as it was; and it kept the code that ran (an entry that kept no file of ours knew
    nothing of what it read)."""
    return any(p.startswith("@/") and p.endswith(".py") for _k, p, _s in entry["reads"]) \
        and all(stamp(k, p) == s for k, p, s in entry["reads"])


def _load(d: Path) -> list[tuple[Path, dict]]:
    out = []
    for f in sorted(d.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True):
        try:
            out.append((f, json.loads(f.read_text())))
        except (OSError, ValueError):
            continue
    return out


def _timed(x, path: str = "", depth: int = 0) -> str | None:
    """The path of a timing (a "times" key) inside a result, or None."""
    if depth > 6:
        return None
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "times":
                return f"{path}/{k}"
            hit = _timed(v, f"{path}/{k}", depth + 1)
            if hit:
                return hit
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x[:50]):
            hit = _timed(v, f"{path}[{i}]", depth + 1)
            if hit:
                return hit
    return None


def cached(name: str, fn, args=None, pickled: bool = False):
    """`fn()`'s result, kept by the stamps of what it read (the module's words) and by `args`, the values it was
    given (hashed by their pickle): JSON, or any picklable value when `pickled`."""
    if os.environ.get("ARGONIA_DRAFT_NOCACHE"):
        return fn()
    import base64
    import pickle
    given = hashlib.sha256(pickle.dumps(args, protocol=4)).hexdigest()[:24] if args is not None else None
    d = root() / name
    verify = bool(os.environ.get("ARGONIA_ROWCACHE_VERIFY"))   # the shared test: every kept result made again
    kept_hit = None
    for f, e in _load(d) if d.is_dir() else []:
        if e.get("args") == given and _valid(e):
            if not verify:
                os.utime(f)
                return pickle.loads(base64.b64decode(e["result"])) if e.get("pickled") else e["result"]
            kept_hit = (f, e)
            break
    _install()
    reads: set = set()
    _rec.append(reads)
    ran = _code_start()
    try:
        result = fn()
    finally:
        _drop(_rec, reads)
        _code_stop(ran)
    if _timed(result):
        raise ValueError(f"{name}: a kept result holds its timings ({_timed(result)}): they differ every run, so the "
                         "shared test's fresh copy never matches; return them apart from the kept result")
    if kept_hit is not None:
        f, e = kept_hit
        was = base64.b64decode(e["result"]) if e.get("pickled") else json.dumps(e["result"], sort_keys=True).encode()
        now = pickle.dumps(result, protocol=4) if pickled else json.dumps(result, sort_keys=True).encode()
        if was != now:   # a kept result a lane reused differs from the result made afresh: a red of the cache
            f.unlink(missing_ok=True)
            red = Path(os.environ.get("ARGONIA_ROWCACHE_REDS") or root() / "reds.txt")
            red.parent.mkdir(parents=True, exist_ok=True)
            with red.open("a") as h:
                h.write(f"{name}: a kept result differs from the one made afresh (dropped)\n")
    # the code that ran: each file of ours a function of which ran in the row (never every module the process had
    # loaded: an edit of the checks remade Helstrom's navmesh, 300 s, 2026-12-19)
    reads |= {("f", f) for f in ran if f.startswith(str(REPO))}
    made = {_norm(p) for k, p in reads if k == "w"}      # what the row wrote is its output, never its input
    kept = sorted({(k, n) for k, p in reads if k != "w" for n in [_norm(p)] if not _volatile(n)} - {("f", m) for m in made})
    stamped = [[k, p, stamp(k, p)] for k, p in kept]
    # a thing read that is gone now (a temporary file) is no input; one that never existed (a probe) must stay absent
    entry = {"at": time.time(), "reads": stamped, "args": given, "pickled": pickled,
             "result": base64.b64encode(pickle.dumps(result, protocol=4)).decode() if pickled else result}
    d.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(json.dumps([entry["reads"], given]).encode()).hexdigest()[:16]
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w") as h:
        json.dump(entry, h)
    os.replace(tmp, d / f"{key}.json")
    for f, _e in _load(d)[KEEP:]:
        f.unlink(missing_ok=True)
    return result


# caches every place tool keeps by its own content key (meshes, shapes, footprints): derived, rewritten by others
DERIVED = ("/out/places/assets/", "/out/places/shapes/", "/out/places/maps/", "/out/places/footprints.json",
           "/out/places/cache/")


# the machine's admission notes, which every job that starts or ends rewrites: 2026-12-23, a row admitted while it ran
# kept them as read, so one walking mesh of the same inputs was made four times in one update (110 of 145 place rows held
# them); and what a .NET build leaves beside its sources
LOCKS = str(Path.home() / ".argonia" / "locks")
NET_MADE = re.compile(r"/(?:obj|bin)(?:/|$)")


def _volatile(p: str) -> bool:
    """What a row reads that is no input: the interpreter's own files, /proc, /dev, temporary files, the derived
    caches (DERIVED) and this cache. A repository file (`@/...`) is an input wherever the repository stands, a
    worktree under /tmp too (else a row run there keeps nothing it read and stands for the place for ever)."""
    if p.startswith("@/"):
        return any(x in p for x in DERIVED) or "__pycache__" in p or bool(NET_MADE.search(p))
    return any(x in p or p.startswith("@" + x) for x in DERIVED) or p.startswith(("/proc", "/dev", "/sys", "/tmp", sys.prefix, sys.base_prefix, tempfile.gettempdir())) \
        or "__pycache__" in p or p.startswith((str(root()), str(Path.home() / ".argonia" / "cache"), str(PARSED), LOCKS)) \
        or "site-packages" in p


# the parsed bundles (draft/io._parsed): a cache of the bundle files, which it notes as read (`note`) in its place
PARSED = Path(os.environ.get("ARGONIA_BUNDLE_PARSED") or Path.home() / ".argonia" / "state" / "bundle-parsed")
