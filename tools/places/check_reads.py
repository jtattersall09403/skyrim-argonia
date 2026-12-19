"""What each place check read, recorded as it runs, and which checks a change reaches.

A full check runs every check through one accessor (`Recorder`): the check's context is a dict that notes each key
it reads, one level into the plan, the plugin's read-back and the world facts (`plan.refs`, `dump.npcs`), and an audit
hook notes each file it opens and each folder it lists. Each check's read set is kept in its place's check.json with
the content digest of every part it read. On the next check of the place, a check runs again only when a part it
read moved (or its own code version did); the others keep their findings. Nothing is listed by hand: what a check
reads is what it was seen to read.

A value one check makes for later ones (ctx["streets"], a navmesh index) carries its maker's reads, and its maker
runs again with the reader."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import tempfile
import threading

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WIDE = "*"           # a whole value read (its items walked, its length taken)
NESTED = ("plan", "dump", "facts")   # values whose second-level keys are read apart
# values a check keeps in the context only so a later check need not make them again: a pure function of what their
# maker read, so a reader of one reads what its maker read (never a link that runs the maker again)
CACHES = {"_nav_index", "_nav_index_of", "_shared", "_makers_doors", "_entrance_seated"}
_ACTIVE: list = []   # the recorder of the check now running (one at a time in a process)
_HOOKED = [False]


class Reads:
    """One check's reads: ctx parts as tuples, files and folders as paths, values made by another check."""

    def __init__(self) -> None:
        self.parts: set[tuple] = set()
        self.files: set[str] = set()
        self.made_by: set[str] = set()
        self.inherit: set[str] = set()     # checks whose cache it read: their reads are its reads


class RecDict(dict):
    """A dict that notes each key read into the running check's Reads, under `prefix`."""

    def __init__(self, data: dict, rec: "Recorder", prefix: tuple = ()):
        super().__init__(data)
        self._rec, self._prefix = rec, prefix

    def _note(self, key) -> None:
        self._rec.note(self._prefix + (key,))

    def __getitem__(self, key):
        self._note(key)
        return super().__getitem__(key)

    def get(self, key, default=None):
        self._note(key)
        return super().get(key, default)

    def __contains__(self, key):
        self._note(key)
        return super().__contains__(key)

    def setdefault(self, key, default=None):
        self._note(key)
        if not super().__contains__(key):
            self._rec.made(self._prefix + (key,))
        return super().setdefault(key, default)

    def __setitem__(self, key, value):
        self._rec.made(self._prefix + (key,))
        super().__setitem__(key, value)

    def pop(self, key, *default):
        self._note(key)
        return super().pop(key, *default)

    def _all(self) -> None:
        self._rec.note(self._prefix + (WIDE,))

    def keys(self):
        self._all()
        return super().keys()

    def values(self):
        self._all()
        return super().values()

    def items(self):
        self._all()
        return super().items()

    def __iter__(self):
        self._all()
        return super().__iter__()

    def __len__(self):
        self._all()
        return super().__len__()

    def copy(self):
        self._all()
        return dict(super().items())

    def __reduce__(self):
        return (dict, (dict(super().items()),))


class Recorder:
    """Runs a place's checks one by one, each with its Reads."""

    def __init__(self) -> None:
        self.reads: dict[str, Reads] = {}
        self.maker: dict[tuple, str] = {}       # a ctx part a check made -> that check
        self.base: set = set()                   # the ctx keys load() gave
        self.now: str | None = None
        self.root: dict = {}
        self.digests: dict = {}                  # each part's digest as first read (before any check changed it)

    def wrap(self, ctx: dict) -> RecDict:
        self.base = set(dict.keys(ctx))
        self.root = ctx
        top = {k: (RecDict(v, self, (k,)) if k in NESTED and isinstance(v, dict) and not isinstance(v, RecDict) else v)
               for k, v in dict.items(ctx)}
        return RecDict(top, self)

    def note(self, part: tuple) -> None:
        if self.now is None:
            return
        r = self.reads[self.now]
        top = part[0]
        if part[:1] in self.maker or part in self.maker:
            who = self.maker.get(part) or self.maker.get(part[:1])
            if who != self.now:
                (r.inherit if top in CACHES else r.made_by).add(who)
            return
        if top not in self.base:
            return
        if len(part) == 1 and top in NESTED:
            return          # the nested value's own keys are noted as they are read
        part = part[:2]
        if part not in self.digests:
            self.digests[part] = part_digest(self.root, part)
        r.parts.add(part)

    def made(self, part: tuple) -> None:
        if self.now is not None:
            self.maker.setdefault(part[:2], self.now)

    def open_hook(self, path: str, kind: str) -> None:
        # a listing of a made folder under out/ only finds a file kept by its content (a unit plan, a mesh): the file it
        # then opens is the read; the listing moves whenever another place adds one
        if self.now is not None and not volatile(path) and not (kind == "dir" and "/out/" in path):
            self.reads[self.now].files.add(f"{kind}:{path}")

    def run(self, name: str, fn, ctx):
        _hook()
        self.reads[name] = Reads()
        self.now = name
        _ACTIVE[:] = [self]
        try:
            return fn(ctx)
        finally:
            self.now = None
            _ACTIVE[:] = []


HOME = str(Path.home())
# what a check opens that is no input: the interpreter's own files, the machine's state, the admission's lock files,
# and the caches tools keep by the content of what they hold (a mesh by its hash, a parsed bundle, a kept row: each
# notes what it stands on in its place, draft/rowcache.note)
VOLATILE = ("/proc/", "/sys/", "/dev/", f"{HOME}/.argonia/locks/", f"{HOME}/.argonia/state/draft-rows",
            f"{HOME}/.argonia/state/bundle-parsed", f"{HOME}/.argonia/cache/", "/out/places/assets/",
            "/out/places/shapes/", "/out/places/maps/", "/out/places/cache/", "__pycache__", "site-packages")


# found once, here: gettempdir() opens files to probe the folder under a lock of its own, so called from inside the
# audit hook it waited on itself (a check hung for good, 2026-12-19)
TEMP = tempfile.gettempdir()


def volatile(path: str) -> bool:
    return any(v in path for v in VOLATILE) or path.startswith((sys.prefix, sys.base_prefix, TEMP, "/tmp/"))


def note_file(path) -> None:
    """A file a check reads through a cache of its own: kept as read (draft/rowcache.note calls it)."""
    if _ACTIVE:
        _ACTIVE[0].open_hook(os.path.realpath(os.fsdecode(path)), "file")


def _hook() -> None:
    if _HOOKED[0]:
        return
    _HOOKED[0] = True

    main = threading.main_thread().ident

    inside = [False]

    def hook(event: str, args: tuple) -> None:
        if not _ACTIVE or inside[0] or threading.get_ident() != main:   # a watcher thread's reads are no check's
            return
        inside[0] = True     # what the hook itself does never comes back into it
        try:
            _note(event, args)
        finally:
            inside[0] = False

    def _note(event: str, args: tuple) -> None:
        if event == "open":
            path, mode = args[0], args[1]
            if isinstance(path, int) or (isinstance(mode, str) and mode[:1] in "wax"):
                return
            kind = "file"
        elif event in ("os.listdir", "os.scandir"):
            path, kind = (args[0] if args and args[0] is not None else "."), "dir"
        elif event == "glob.glob":
            path, kind = args[0], "glob"
        else:
            return
        try:
            p = os.fsdecode(path)
        except (TypeError, ValueError):
            return
        if kind != "glob":
            p = os.path.realpath(p)
        _ACTIVE[0].open_hook(p, kind)
    sys.addaudithook(hook)


# ---- digests --------------------------------------------------------------------------------------------------------

def _feed(h, v) -> None:
    if isinstance(v, dict):
        h.update(b"{")
        for k in sorted(dict.keys(v), key=repr):
            _feed(h, k)
            h.update(b":")
            _feed(h, dict.__getitem__(v, k))
        h.update(b"}")
    elif isinstance(v, (list, tuple)):
        h.update(b"[")
        for x in v:
            _feed(h, x)
            h.update(b",")
        h.update(b"]")
    elif isinstance(v, (set, frozenset)):
        h.update(b"s")
        for x in sorted(v, key=repr):
            _feed(h, x)
    elif isinstance(v, np.ndarray):
        h.update(f"a{v.dtype}{v.shape}".encode())
        h.update(np.ascontiguousarray(v).tobytes())
    elif isinstance(v, (str, bytes, int, float, bool, type(None), np.generic, Path)):
        h.update(repr(v).encode())
    elif callable(v):
        h.update(f"fn{id(v)}".encode())      # a function given in the context: never the same twice, always read again
    elif hasattr(v, "__dict__") or hasattr(v, "__slots__"):
        h.update(type(v).__qualname__.encode())
        d = {k: x for k, x in getattr(v, "__dict__", {}).items() if not k.startswith("_")}   # never a lazy cache
        for s in getattr(type(v), "__slots__", ()):
            if hasattr(v, s):
                d[s] = getattr(v, s)
        _feed(h, d)
    else:
        h.update(repr(v).encode())


def _plain(v):
    """A value json cannot write, as one it can (the C encoder digests a plan's lists of rows twenty times faster than
    _feed walks them)."""
    if isinstance(v, np.ndarray):
        return {"a": str(v.dtype), "s": list(v.shape), "h": hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()}
    if isinstance(v, np.generic):
        return v.item()
    if isinstance(v, (set, frozenset)):
        return {"set": sorted(map(repr, v))}
    if isinstance(v, (Path, bytes)):
        return repr(v)
    raise TypeError


def digest(v) -> str:
    h = hashlib.sha256()
    try:
        h.update(json.dumps(v, sort_keys=True, default=_plain, separators=(",", ":")).encode())
        h.update(b"j")
    except (TypeError, ValueError):     # keys json cannot sort, objects: walked
        h = hashlib.sha256()
        _feed(h, v)
    return h.hexdigest()[:20]


def part_digest(ctx: dict, part: tuple) -> str:
    v = dict.get(ctx, part[0], None)
    if len(part) > 1 and part[1] != WIDE:
        v = dict.get(v, part[1], None) if isinstance(v, dict) else None
    return digest(v)


def file_digest(token: str) -> str:
    kind, path = token.split(":", 1)
    try:
        if kind == "file":
            p = Path(path)
            if not p.exists():
                return "absent"
            if p.is_dir():
                return "dir"
            if str(p).startswith(str(ROOT) + os.sep) and "/out/" not in str(p) and p.stat().st_size < 64 << 20:
                return hashlib.sha256(p.read_bytes()).hexdigest()[:20]
            st = p.stat()
            return f"{st.st_size}:{st.st_mtime_ns}"
        if kind == "dir":
            return digest(sorted(os.listdir(path))) if os.path.isdir(path) else "absent"
        if kind == "glob":
            import glob as g
            return digest(sorted(g.glob(path, recursive=True)))
    except OSError:
        return "unreadable"
    return "?"


def stamp(rec: Recorder, ctx: dict) -> dict:
    """{check: {"parts": {part: digest}, "files": {token: digest}, "made_by": [checks]}} for check.json."""
    cache: dict = {}
    out = {}
    def closure(name, seen):
        r = rec.reads[name]
        parts, files = set(r.parts), set(r.files)
        for m in r.inherit - seen:
            if m in rec.reads:
                p2, f2 = closure(m, seen | {name})
                parts |= p2
                files |= f2
        return parts, files
    for name, r in rec.reads.items():
        all_parts, all_files = closure(name, set())
        parts = {}
        for p in sorted(all_parts):
            if p not in cache:
                cache[p] = rec.digests.get(p) or part_digest(ctx, p)
            parts["/".join(map(str, p))] = cache[p]
        files = {}
        for t in sorted(all_files):
            if t not in cache:
                cache[t] = file_digest(t)
            files[t] = cache[t]
        out[name] = {"parts": parts, "files": files, "made_by": sorted(x for x in r.made_by if x and x != "load")}
    return out


def moved(reads: dict, ctx: dict, names) -> dict[str, list[str]]:
    """{check: [what it read that moved]} for each of `names` whose recorded reads differ now; a check with no record
    is moved ("never recorded"). Its makers' moves are its own."""
    cache: dict = {}
    why: dict[str, list[str]] = {}
    for n in names:
        r = reads.get(n)
        if not r:
            why[n] = ["never recorded"]
            continue
        got = []
        for p, d in r.get("parts", {}).items():
            part = tuple(p.split("/"))
            if part not in cache:
                cache[part] = part_digest(ctx, part)
            if cache[part] != d:
                got.append(p)
        for t, d in r.get("files", {}).items():
            if volatile(t.split(":", 1)[1]):
                continue
            if t not in cache:
                cache[t] = file_digest(t)
            if cache[t] != d:
                got.append(t)
        if got:
            why[n] = got
    # a check that reads a value another made runs with its maker (both read again, the maker first)
    changed = True
    while changed:
        changed = False
        for n in names:
            for m in (reads.get(n) or {}).get("made_by", []):
                if n in why and m not in why and m in names:
                    why[m] = [f"made a value {n} reads"]
                    changed = True
                if m in why and n not in why:
                    why[n] = [f"reads a value {m} made"]
                    changed = True
    return why
