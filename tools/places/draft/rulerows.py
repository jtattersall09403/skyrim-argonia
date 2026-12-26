"""The draft check's rules, each a kept row of its own (tools/places/draft/rowcache.py), over shared inputs made once a run.

A rule is a function of the place's inputs (`Shared`) that returns its findings. Its row stands until a file it read or a
function it ran changes; the rules beside it are not read again. What several rules need (the scene's rows, the bases, the
ground) is made by the first rule that asks and handed to the others, so three things keep each row's record whole:

- a shared input's reads and code are recorded as it is made, and given to every rule that asks for it after (`Shared.get`);
- a rule that needs another rule's answer names it (`takes`): the answer is part of its key, so a rule read again that says
  the same leaves the rules behind it standing;
- a file read once a process behind a table or a cache (a parsed bundle, a mesh) is remembered with the functions that were
  running (`_ledger`), and counts for every later rule that leans on one of them (`_behind_tables`).

With every row standing nothing shared is made.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

from tools.places.draft import rowcache

# ---- what was read behind a table ------------------------------------------------------------------------------------
_ledger: dict[tuple, set] = {}     # (file, function) -> what was read while it ran: ("f" | "d", path), ("row", a kept
_watched = [False]                 # row's file), ("db", the world database's file)
_machines: set = set()             # what the admission of jobs read (heavy_lock): how the machine runs, never an input
DB = "@/tools/argonia_world/db.py"
# keeps what it read in the one copy of the files its caller was given, and every caller is given a copy of its own
OWN_COPY = {("@/tools/places/edits.py", "_LazyFiles._fill")}
CODE = f"{Path(__file__).resolve().parents[3]}{os.sep}"
_named = functools.cache(rowcache._norm)


def _hook(event: str, args: tuple) -> None:
    if event == "open":
        p, mode = args[0], args[1]
        if isinstance(p, int) or (isinstance(mode, str) and any(c in mode for c in "wax+")) \
                or (isinstance(args[2] if len(args) > 2 else None, int) and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)):
            return
        kind = "f"
    elif event in ("os.listdir", "os.scandir"):
        p, kind = (args[0] if args[0] is not None else "."), "d"
        if isinstance(p, int):
            return
    elif event == "sqlite3.connect":       # the world's tables kept as one database: no `open` tells of them
        p, kind = args[0], "db"
    else:
        return
    f = sys._getframe(1)
    if f.f_code.co_filename == rowcache.IMPORTER:
        return
    p = os.fsdecode(p)
    if getattr(rowcache._own, "on", False):       # the row cache reading for itself: only which kept row was looked up
        if not p.startswith(f"{rowcache.root()}{os.sep}") or not p.endswith(".json"):
            return
        kind = "row"
    under = []
    while f is not None and f.f_code is not _bounded.__code__:
        under.append(f.f_code)
        f = f.f_back
    if f is None and kind == "row":      # a rule's own row looked up, by no rule
        return
    if any(c.co_filename.endswith("/tools/places/heavy_lock.py") for c in under):
        _machines.add((kind, p))
        return
    for c in under:
        if c.co_filename.startswith(CODE) and c.co_filename not in (rowcache.__file__, __file__):
            _ledger.setdefault((c.co_filename, c.co_qualname.split(".<locals>")[0]), set()).add((kind, p))


def watch() -> None:
    """Begin remembering who read what; from here on, for the process."""
    if not _watched[0]:
        _watched[0] = True
        # the row cache tries once a process whether the bytecode shows that a function has run; tried first while a row
        # is recorded it can answer yes wrongly, and code that ran would then count as never run: tried here, before any row
        rowcache._tells()
        sys.addaudithook(_hook)


def _bounded(fn):
    """`fn()`: what it reads is laid to the functions under it, never to those that called it."""
    return fn()


def _keeps(src, unit: str) -> bool:
    """Whether a function (or a file's own statements) may keep what it read for a later caller."""
    return not unit or src.kept(unit) or any(unit in who for who in src.fills.values()) or any(unit == u for _c, u in src.far)


def _behind_tables() -> None:
    """What the row or shared input running now stands on without having opened it: read earlier in the process under a
    function that keeps what it read and that this one ran, or that filled what it reads (rowcache._behind)."""
    if not rowcache._runs:
        return
    got: set = set()
    by_file: dict[str, set] = {}
    for f, q in list(_ledger):
        by_file.setdefault(_named(f), set()).add((f, q))
    for kind, at in rowcache._code(rowcache._runs[-1]):
        name, _, unit = at.partition("::")
        if name not in by_file or kind not in ("c", "m", "f"):
            continue
        src = rowcache._source(name)
        for f, q in by_file[name]:
            if kind == "f" or src is None:
                got |= _ledger[(f, q)]
            elif ("" if q == "<module>" else q) == unit and (name, unit) not in OWN_COPY:
                got |= {x for x in _ledger[(f, q)].copy() if _keeps(src, unit) or name == DB}
    for kind, p in sorted(got):
        if kind == "row":
            try:
                entry = json.loads(Path(p).read_text())
            except (OSError, ValueError):
                continue
            for k, q, _s in entry["reads"] if rowcache._valid(entry) else ():
                rowcache._saw((None, k, q))
        elif kind == "db":
            for f in _tables(p):
                _note("f", f)
        else:
            _note(kind, p)


def _tables(database: str) -> list[str]:
    """The table files the world's database was made from, when that is what was opened."""
    from tools.argonia_world import db
    at = database.removeprefix("file:").partition("?")[0]
    if not at.endswith(db.OUT):
        return []
    root = Path(at[:-len(db.OUT)] or ".")
    return [str(p) for p in (root / db.SCHEMA, *sorted((root / db.DB_DIR).glob("*.jsonl")))]


def _note(kind: str, path) -> None:
    for s in rowcache._rec:
        s.add((kind, os.fsdecode(path)))


# ---- shared inputs ---------------------------------------------------------------------------------------------------
MAKERS: dict = {}


def shared(fn):
    """A maker of one shared input, asked for by its name."""
    MAKERS[fn.__name__.lstrip("_")] = fn
    return fn


class Shared:
    """A place's inputs, each made the first time a rule asks for it (as an attribute); `made` says which were."""

    def __init__(self, place_id: str, bundles: Path, places: Path, gives: list | None = None, keep: bool = False):
        self.place_id, self.bundles, self.places, self.given, self.keep = place_id, bundles, places, gives, keep
        self.pdir = Path(places) / place_id
        self.made: dict = {}

    def __getattr__(self, name: str):
        if name.startswith("_") or name not in MAKERS:
            raise AttributeError(name)
        if name not in self.made:
            self.made[name] = _recorded(lambda: MAKERS[name](self)) if self.keep else (MAKERS[name](self), set(), set())
        value, reads, ran = self.made[name]
        for s in rowcache._rec:
            s |= reads
        for s in rowcache._runs:
            s |= ran
        return value


def _recorded(fn) -> tuple:
    """(fn(), what it read, what it ran), for the rules that ask for it once it is made."""
    rowcache._install()
    reads: set = set()
    rowcache._rec.append(reads)
    told = rowcache._told()
    ran = rowcache._code_start()
    try:
        value = _bounded(fn)
        rowcache._apart(_behind_tables)
    finally:
        rowcache._drop(rowcache._rec, reads)
        rowcache._code_stop(ran, told)
    return value, reads, ran


# ---- rules -----------------------------------------------------------------------------------------------------------
RULES: dict[str, SimpleNamespace] = {}


def rule(name: str, part: str = "place", takes: tuple = (), given=None, unread=None, live: bool = False):
    """A rule, in the order it is written. `part`: "place", "promises", "people", or "answer" (no findings: what other
    rules take). `takes`: the rules whose answers it is given after the inputs. `given(shared)`: a value of its key that
    no read of a file shows (a folder's sizes and times). `unread(shared)`: a folder whose files it opens but takes only
    what `takes` already says of them. `live`: run every time, since what it stands on cannot all be seen."""
    def mark(fn):
        RULES[name] = SimpleNamespace(name=name, part=part, takes=takes, given=given, unread=unread, live=live, fn=fn)
        return fn
    return mark


def _plain(value):
    """A value as its kept row gives it back, so a rule is given the same whether the one before it ran or stood."""
    return json.loads(json.dumps(value))


class Rules:
    """One run of a place's rules."""

    def __init__(self, inputs: Shared):
        self.inputs = inputs
        self.answers: dict = {}
        self.ran: list[str] = []       # the rules read again in this run
        watch()

    def answer(self, name: str):
        """What a rule says, from its kept row where it stands."""
        if name in self.answers:
            return self.answers[name]
        r, at = RULES[name], self.inputs
        took = [self.answer(t) for t in r.takes]

        def run():
            from tools.places import edits     # the people's files are read only where a rule asks for them
            self.ran.append(name)
            was, edits.PEOPLE_LAZY = edits.PEOPLE_LAZY, at.keep
            try:
                return _plain(_bounded(lambda: r.fn(at, *took)))
            finally:
                edits.PEOPLE_LAZY = was
        if not at.keep or r.live:
            got = run()
        else:
            got = rowcache.cached(f"draft-place/{at.place_id}/{name}", lambda: self._row(run),
                                  args=[sha(took), sha(self._beside()), sha(r.given(at) if r.given else None)],
                                  work=r.unread(at) if r.unread else None)
        self.answers[name] = got
        return got

    def _row(self, run):
        got = run()
        rowcache._apart(_behind_tables)
        # whether a file of the place is there is asked without opening it: the names in its folders say so
        for d in (self.inputs.pdir, self.inputs.pdir / "spaces", *sorted((self.inputs.pdir / "spaces").glob("*/"))):
            _note("d", d)
        for s in rowcache._rec[-1:]:
            s -= _machines
        return got

    def _beside(self) -> list:
        """What a rule may ask of the files beside the place's folder without opening them: whether they are there."""
        sources, pid = self.inputs.places.parent / "sources", self.inputs.place_id
        return [(sources / d / f"{pid}.json").exists() for d in ("people", "stock/places")]

    def said(self, name: str) -> list[str]:
        """A rule's findings."""
        got = self.answer(name)
        return got["bad"] if isinstance(got, dict) else got

    def part(self, part: str) -> tuple[list[str], dict]:
        """(every finding, the measures) of one part's rules, in the order they are written; what each says of owed
        findings is printed."""
        bad, measures = [], {}
        for r in [r for r in RULES.values() if r.part == part]:
            bad += self.said(r.name)
            got = self.answer(r.name)
            if isinstance(got, dict):
                measures.update(got.get("measures") or {})
                for line in got.get("say") or []:
                    print(line)
        return bad, measures


def sha(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:20]
