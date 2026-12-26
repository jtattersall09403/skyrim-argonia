"""A draft check row's result, kept on disk and keyed by the files it read and the code it ran.

`cached(name, fn)` runs `fn` with every file open and every directory listing recorded (the interpreter's audit hook)
and every function that starts (sys.monitoring), and keeps its result beside the stamp of each: a file in the repository
by its content, any other file (the bundles, the player's plugins) by its size and time, a directory by its names, and
our code by what of it ran (kinds "c" and "m", below). A later call, by any lane or by the main check, rechecks those
stamps and returns the kept result when none moved; else it runs `fn` again. So a row is recomputed exactly when
something it read or ran changed, never when anything else did, and nobody lists a row's inputs by hand.

Code: "c" `<file>::<function>` is one function's own source (its decorators, default values and the functions nested in
it with it), "m" `<file>::` the statements of a file outside its functions, both by their syntax, so a comment, a
docstring or a move down the file changes neither. What did not start in the row yet stands behind it counts too
(`_behind`): a function called as its file loads, one behind a cache or a module's table filled before the row, and the
constants of another file of ours. Where the interpreter cannot say what ran, the file counts whole (kind "f").

A costly result whose method is one declared step (`cached(..., code=<step>)`: a place's walking mesh) is stamped with that
step's declared version (kind "v", tools/output_versions.json) in place of the code that ran: everything it read still
stales it, an edit of code never does until the version is bumped (tools/places/meshcode.py holds the bump to it).

Kept under `~/.argonia/state/draft-rows/<name>/` (ARGONIA_DRAFT_ROWS overrides; ARGONIA_DRAFT_NOCACHE=1 runs every
row), the newest KEEP results a row, written whole by rename so lanes may share it.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import inspect
import json
import opcode
import os
import re
import sys
import tempfile
import threading
import time
from pathlib import Path

from tools.places import started

REPO = Path(__file__).resolve().parents[3]
KEEP = 16
_rec: list[set] = []       # the read sets of the rows running now (a row inside a row records into both)
_hooked = False


def root() -> Path:
    return Path(os.environ.get("ARGONIA_DRAFT_ROWS") or Path.home() / ".argonia" / "state" / "draft-rows")


IMPORTER = "<frozen importlib._bootstrap_external>"
PYTHON = re.compile(r"(^|[/ ])python[\d.]*( |$)")


STARTS = ("subprocess.Popen", "os.system", "os.posix_spawn")


def _words(args: tuple) -> list:
    """The program and the arguments of an event that starts one."""
    cmd = args[1] if len(args) > 1 and isinstance(args[1], (list, tuple)) else args[1:2]
    return [a for a in (args[0], *cmd) if isinstance(a, (str, bytes, os.PathLike))]


def _hook(event: str, args: tuple) -> None:
    if not _rec or getattr(_own, "on", False):
        return
    if event in ("open", "os.listdir") and sys._getframe(1).f_code.co_filename == IMPORTER \
            and (event == "os.listdir" or str(args[0]).endswith((".py", ".pyc")) and str(args[0]).startswith(f"{REPO}{os.sep}")):
        return      # a module looked for (a script's own folder is listed so), or one of ours loaded: its code counts by what of it runs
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
    elif event in STARTS and any(PYTHON.search(os.fsdecode(a)) for a in _words(args)):
        _saw(("", None, 0))      # another interpreter's functions are not seen: every file that ran counts whole
        return
    else:
        return
    for s in _rec:
        s.add(what)


_TOOL = 4            # a sys.monitoring tool id of our own (0-5 are free for tools; 0-2 and 5 are taken by debuggers,
_runs: list = []     # coverage and profilers)
_own = threading.local()        # .on while this cache reads and stamps for itself: no row's reads or code
_kids: list = []     # (a file a forked worker writes what it ran to, the process that opened it)
_ever: set = set()   # every function this cache has seen start in this process
SPAWNS = ("spawnv_passfds",)
GENERATED = "__create_fn__."    # a dataclass's own methods, made from its fields: the class statement says all of them


def _saw(item: tuple) -> None:
    """One thing the rows running now stand on: (file, function, line) of a function that started, function None for the
    whole file; or (None, kind, path), a stamp a kept row inside this one stands on. A forked worker tells its parent."""
    for r in _runs:
        r.add(item)
    if _kids and _kids[0][1] != os.getpid():
        os.write(_kids[0][0].fileno(), json.dumps(item).encode() + b"\n")


def _started(code, _offset):
    """sys.monitoring's call as a function starts, or a generator goes on."""
    _ever.add((code.co_filename, code.co_qualname.split(".<locals>")[0]))
    if getattr(_own, "on", False):
        return None                   # not switched off: a row may run the same function in earnest later
    f, q, line = code.co_filename, code.co_qualname, code.co_firstlineno
    if q in SPAWNS and f.endswith("multiprocessing/util.py"):
        f, q = "", None               # another Python started with no event of its own
        _saw((f, q, line))
        return None
    if f == __file__:
        return sys.monitoring.DISABLE     # this cache's own code is each entry's `v`
    if f.startswith("<") and not f.startswith("<frozen"):    # made by exec: its module's file, whole
        f = sys._getframe(1).f_globals.get("__file__")
        q = "<module>" if q.startswith(GENERATED) else None
    if f:
        _saw((f, q, line))
    return sys.monitoring.DISABLE         # once per function


def _code_start() -> set:
    """Begin recording every function that starts running; the set it fills."""
    ran: set = set()
    mon = getattr(sys, "monitoring", None)
    _runs.append(ran)
    if mon is None:      # an interpreter without it: every module of ours loaded counts as run, whole
        ran.add(None)
        return ran
    if not _kids:
        _kids.append((tempfile.TemporaryFile(buffering=0), os.getpid()))
    if len(_runs) == 1:
        try:
            mon.use_tool_id(_TOOL, "rowcache")
        except ValueError:
            pass
        for event in (mon.events.PY_START, mon.events.PY_RESUME):
            mon.register_callback(_TOOL, event, _started)
        mon.set_events(_TOOL, mon.events.PY_START | mon.events.PY_RESUME)
    mon.restart_events()              # every function seen anew for this row, also those an earlier or outer row saw
    return ran


def _drop(stack: list, one: set) -> None:
    """Take `one` itself out of the stack: a nested row's set can equal its outer row's, and `list.remove` would then
    take the outer one out and leave the inner to be missed."""
    for i in range(len(stack) - 1, -1, -1):
        if stack[i] is one:
            del stack[i]
            return


def _code_stop(ran: set, told: int = 0) -> None:
    """End it, with what its forked workers ran (their file from `told` on)."""
    mon = getattr(sys, "monitoring", None)
    _drop(_runs, ran)
    if mon is None or None in ran:
        ran.discard(None)
        ran.update((m.__file__, None, 0) for m in list(sys.modules.values()) if getattr(m, "__file__", None))
        return
    if not _runs:
        mon.set_events(_TOOL, 0)
        for event in (mon.events.PY_START, mon.events.PY_RESUME):
            mon.register_callback(_TOOL, event, None)
        mon.free_tool_id(_TOOL)
    fd = _kids[0][0].fileno()
    ran.update(tuple(json.loads(ln)) for ln in os.pread(fd, os.fstat(fd).st_size - told, told).splitlines())


def _told() -> int:
    return os.fstat(_kids[0][0].fileno()).st_size if _kids else 0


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
    one by its size and time), a directory's sorted names, a function's source ("c") or the statements of a file outside
    its functions ("m"), a step's declared version ("v"); None when it is gone."""
    if kind == "v":
        from tools import output_versions
        row = output_versions.table().get(path)
        return output_versions.version(path) if row else None
    if kind in ("c", "m"):
        file, _, unit = path.partition("::")
        src = _source(file)
        try:
            return src.stamp(unit) if src else None
        except RecursionError:           # an expression too deep to write out: the file counts whole (`_keep`)
            _sources[file] = (_sources[file][0], None)
            return None
    inrepo = path.startswith("@/")
    p = REPO / path[2:] if inrepo else Path(path)
    try:
        if kind == "d":
            names = sorted(os.listdir(p))
            if path.endswith("out/places/bundles"):     # what is listed there is the sources and grounds: a draft is opened by its place's id
                names = [n for n in names if not n.startswith((".", "draft."))]
            return hashlib.sha1("\0".join(names).encode()).hexdigest()[:16]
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


# decorators that hand back the function as it is, or call it each time: any other may keep what it made (a cache), note
# the function in a table as its file loads, or compile it out of sys.monitoring's sight
PLAIN = {"property", "setter", "getter", "deleter", "staticmethod", "classmethod", "contextmanager", "abstractmethod", "overload",
         "wraps"}
FUNC = (ast.FunctionDef, ast.AsyncFunctionDef)


def _chain(node: ast.AST) -> list[str]:
    """`a.b.c` as its names; [] for anything else."""
    names = []
    while isinstance(node, ast.Attribute):
        names.append(node.attr)
        node = node.value
    return [node.id, *reversed(names)] if isinstance(node, ast.Name) else []


def _marks(node: ast.AST) -> list:
    """A function's decorators that are not PLAIN."""
    return [d for d in node.decorator_list if (_chain(d.func if isinstance(d, ast.Call) else d) or [""])[-1] not in PLAIN]


def _sha(nodes, *more) -> str:
    return hashlib.sha1("\0".join([*(n if isinstance(n, str) else ast.dump(n) for n in nodes), *more]).encode()).hexdigest()[:16]


class _Bare(ast.NodeTransformer):
    """Takes the functions outside other functions out of a file's tree, into `units` by qualified name. In their place
    stand a method's name (a new one can hide an inherited one) and the decorators that may do something at load."""

    def __init__(self):
        self.units, self.classes, self.at = {}, {}, ""

    def visit_FunctionDef(self, node):
        self.units.setdefault(self.at + node.name, []).append(node)
        marks = _marks(node)
        if not self.at and not marks:
            return None
        return ast.Expr(ast.Tuple([ast.Constant(node.name), *(ast.Call(d, [], []) for d in marks)], ast.Load()))

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        was, self.at = self.at, f"{self.at}{node.name}."
        self.classes[self.at[:-1]] = node
        self.generic_visit(node)
        self.at = was
        return node

    def visit_Lambda(self, node):
        return node


def _tree(data: bytes) -> ast.Module:
    """A file's syntax without its docstrings, unless it reads one (`__doc__`)."""
    tree = ast.parse(data)
    if b"__doc__" in data:
        return tree
    for n in ast.walk(tree):
        body = getattr(n, "body", None)
        if isinstance(n, (ast.Module, ast.ClassDef, *FUNC)) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            body[0] = ast.copy_location(ast.Pass(), body[0])
    return tree


class _Source:
    """One of our files taken apart: its functions (`units`), what is left of it (`bare`), and what each names."""

    def __init__(self, name: str, data: bytes):
        self.name = name
        tree = _tree(data)
        self.alias = {}                # a name an import binds, anywhere in the file -> what it stands for, dotted
        pkg = name[2:].split("/")[:-1]
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    self.alias[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
            elif isinstance(n, ast.ImportFrom):
                base = pkg[:len(pkg) - n.level + 1] if n.level else []
                for a in n.names:
                    self.alias[a.asname or a.name] = ".".join([*base, *([n.module] if n.module else []), a.name])
        state = {g for n in ast.walk(tree) if isinstance(n, ast.Global) for g in n.names}
        cut = _Bare()
        self.bare = cut.visit(tree)
        self.units, self.classes = cut.units, cut.classes
        self.binds = {n.id for n in ast.walk(self.bare) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        self.stamps, self.known = {}, {}
        self.state = state | self.binds | self.units.keys()       # what outlives a call and a function can change
        self.far = set()         # (what of another file a function here changes, that function)
        self.fills = {}                                           # each of those -> the functions that change it
        for u in self.units:
            for name in self.names(u)[1]:
                if name in self.state or "." in name or name.startswith("="):
                    self.fills.setdefault(name, []).append(u)
        self.loads()

    def unit(self, qual: str, line: int) -> str | None:
        """The function a started one belongs to; "" for a statement outside them; None when this file does not hold it
        (the file has moved since it was loaded)."""
        q = qual.split(".<locals>")[0]
        if q in self.units:
            return q if any(min([n.lineno, *(d.lineno for d in n.decorator_list)]) <= line <= n.end_lineno
                            for n in self.units[q]) else None
        return "" if q.split(".")[-1].startswith("<") or q in self.classes else None

    def names(self, unit: str) -> tuple:
        """What a function names: (each dotted name, the module's names whose value it changes, those it reads)."""
        if unit in self.known:
            return self.known[unit]
        nodes = [x for n in self.units[unit] for x in ast.walk(n)]
        glob = {g for x in nodes if isinstance(x, ast.Global) for g in x.names}
        local = {x.id for x in nodes if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)} - glob
        for x in (x for x in nodes if isinstance(x, ast.arguments)):
            local |= {a.arg for a in (*x.posonlyargs, *x.args, *x.kwonlyargs, x.vararg, x.kwarg) if a}
        inner = {id(x.value) for x in nodes if isinstance(x, ast.Attribute)}
        chains, changed, loads = set(), {}, {}
        owner = unit.rpartition(".")[0]
        lent = {}                    # a local name for a table that outlives the call: a global's, or a default value's
        for x in nodes:
            if isinstance(x, ast.Assign) and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name) \
                    and isinstance(x.value, ast.Name) and x.value.id not in local:
                lent[x.targets[0].id] = x.value.id
            elif isinstance(x, ast.arguments):
                pos = [*x.posonlyargs, *x.args]
                for a, d in (*zip(pos[len(pos) - len(x.defaults):], x.defaults), *zip(x.kwonlyargs, x.kw_defaults)):
                    if isinstance(d, (ast.Dict, ast.List, ast.Set, ast.Call)):
                        lent[a.arg] = f"={unit}:{a.arg}"

        def key(node) -> str | None:
            """What outlives the call and `node` is, or lies in: a global, a table lent to a local, `Class.attribute`."""
            while isinstance(node, (ast.Subscript, ast.Attribute)):
                if owner and isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in ("self", "cls"):
                    return f"{owner}.{node.attr}"
                node = node.value
            if not isinstance(node, ast.Name):
                return None
            return lent.get(node.id) or (None if node.id in local else node.id)

        def change(node, by):
            if k := key(node):
                changed[k] = changed.get(k, 0) + by
                while isinstance(node, ast.Subscript):
                    node = node.value
                c = _chain(node)
                if c and c[0] in self.alias:
                    self.far |= {(tuple(c[:i]), unit) for i in range(1, len(c) + 1)}
            else:                       # of a value: any table or attribute of that name may be the one
                self.far |= {(("", x.attr), unit) for x in ast.walk(node) if isinstance(x, ast.Attribute)}
        for x in nodes:
            if isinstance(x, (ast.Attribute, ast.Name)) and id(x) not in inner and (c := _chain(x)) \
                    and (c[0] in ("self", "cls") or c[0] not in local):
                chains.add(tuple(c))
            if isinstance(x, ast.Attribute):
                chains.add(("", x.attr))            # of a value: only a cached method of this file answers to it
            if isinstance(x, ast.Name):
                if isinstance(x.ctx, ast.Load) and (k := key(x)):
                    loads[k] = loads.get(k, 0) + 1
                elif x.id in glob:
                    change(x, 0)
            elif isinstance(x, (ast.Subscript, ast.Attribute)) and not isinstance(x.ctx, ast.Load):
                # `TABLE[k] = v` names TABLE and does not read it; `self.a = v` names nothing it could have read
                change(x, not (isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in ("self", "cls")))
            elif isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in ("self", "cls") and owner:
                loads[key(x)] = loads.get(key(x), 0) + 1
            elif isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in CHANGES:
                change(x.func.value, x.func.attr != "setdefault")
            elif isinstance(x, ast.Call) and (c := _chain(x.func)) and (c[0] in self.alias or c[0] in self.units):
                for a in x.args:                    # handed to a function of ours, which may fill it
                    if isinstance(a, ast.Name) and a.id not in self.alias and a.id not in self.units:
                        change(a, 0)
        reads = {n for n, k in loads.items() if k > changed.get(n, 0)}
        self.known[unit] = chains, set(changed), reads
        return self.known[unit]

    def loads(self) -> tuple:
        """What the statements outside functions name: (every dotted name, those inside a call). The block a script runs
        as its own program makes nothing a row reads."""
        if "" not in self.known:
            told, called, loops = set(), set(), [False]

            def walk(node, in_call):
                if isinstance(node, ast.If) and "__main__" in ast.dump(node.test):
                    return
                # a loop that calls: what it goes over may be a table of functions filled anywhere in the file
                loops[0] |= isinstance(node, LOOPS) and any(isinstance(x, ast.Call) for x in ast.walk(node))
                in_call = in_call or isinstance(node, ast.Call)
                if isinstance(node, (ast.Attribute, ast.Name)) and (c := _chain(node)):
                    if isinstance(node.ctx, ast.Load):
                        (called if in_call else told).add(tuple(c))
                    return
                for ch in ast.iter_child_nodes(node):
                    walk(ch, in_call)
            walk(self.bare, False)
            self.known[""] = (told | called, told | called if loops[0] else called)
        return self.known[""]

    def kept(self, unit: str) -> bool:
        return any(_marks(n) for n in self.units[unit])

    def stamp(self, unit: str) -> str | None:
        if unit not in self.stamps:
            if unit and unit not in self.units:
                return None
            # with the functions of this file it names: one added later hides an import or a builtin of that name
            self.stamps[unit] = _sha(self.units[unit], *sorted({c[0] for c in self.names(unit)[0]} & self.units.keys())) \
                if unit else _sha([self.bare])
        return self.stamps[unit]


LOOPS = (ast.For, ast.While, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
CHANGES = {"setdefault", "update", "append", "add", "extend", "insert"}
_sources: dict[str, tuple] = {}     # a file taken apart, by its content


def _source(name: str) -> _Source | None:
    """A file of ours (`@/...`) taken apart; None when it cannot be read as Python."""
    sha = stamp("f", name)
    if (had := _sources.get(name)) is None or had[0] != sha:
        try:
            src = _Source(name, (REPO / name[2:]).read_bytes()) if sha else None
        except (OSError, SyntaxError, ValueError, RecursionError):
            src = None
        had = _sources[name] = (sha, src)
    return had[1]


@functools.lru_cache(maxsize=None)
def _module(dotted: str, repo: Path) -> tuple[str, str] | None:
    """The file of ours a dotted name lies in, and the rest of the name inside it."""
    parts = dotted.split(".")
    if not (repo / parts[0]).exists() and not (repo / f"{parts[0]}.py").exists():
        return None
    for i in range(len(parts), 0, -1):
        base = repo.joinpath(*parts[:i])
        for f in (base.with_suffix(".py"), base / "__init__.py"):
            if f.is_file():
                return f"@/{f.relative_to(repo)}", ".".join(parts[i:])
    return None


def _means(src: _Source, chain: tuple, unit: str = "", depth: int = 0) -> tuple[_Source | None, str] | None:
    """What a dotted name in a file of ours stands for: (the file it is made in, its name there); (None, the file) when
    that file cannot be taken apart."""
    if chain[0] in ("self", "cls") and "." in unit:
        chain = (*unit.split(".")[:-1], *chain[1:])
    first = chain[0]
    if first in src.alias and first not in src.units and first not in src.classes and depth < 8:
        at = _module(".".join([src.alias[first], *chain[1:]]), REPO)
        there = _source(at[0]) if at and at[1] and not _volatile(at[0]) else None
        if there is None:
            return (None, at[0]) if at and at[1] and not _volatile(at[0]) else None
        return _means(there, tuple(at[1].split(".")), "", depth + 1)
    return src, ".".join(chain)


def _untouched(code) -> bool:
    """The interpreter rewrites a function's first instruction, RESUME, in place the first time it runs: this one's is as
    compiled."""
    resume, plain = opcode.opmap["RESUME"], code.co_code
    at = next((i for i in range(0, len(plain), 2) if plain[i] == resume), None)
    return at is not None and code._co_code_adaptive[at] == resume


@functools.cache
def _tells() -> bool:
    """This interpreter shows by its bytecode whether a function has ever run: tried on two of our own, since nothing
    promises it. Where it does not, what started since the place tools were imported is known (tools/places/started.py),
    and every function of a file loaded before that may have run."""
    def used(x): return [len(x)]
    def unused(x): return [len(x)]
    used("")
    try:
        return _untouched(unused.__code__) and not _untouched(used.__code__)
    except (AttributeError, KeyError):
        return False


def _never(src: _Source, unit: str, mods: dict) -> bool:
    """The function has never run in this process, so nothing a row reads can have come from it."""
    path = str(REPO / src.name[2:])
    if path not in mods:
        return not any(f == path for f, _u in _ever.copy())      # never loaded
    if (path, unit) in _ever or len(src.units[unit]) > 1:
        return False
    obj = mods[path]
    for part in unit.split("."):
        obj = inspect.getattr_static(obj, part, None)
    while obj is not None and not hasattr(obj, "__code__"):
        obj = next((o for a in ("__func__", "__wrapped__", "fget", "func") if (o := getattr(obj, a, None))), None)
    code = getattr(obj, "__code__", None)
    return code is not None and (code.co_filename, code.co_qualname) == (path, unit) \
        and (_untouched(code) if _tells() else started.on and path not in started.BEFORE and (path, unit) not in started.EVER)


def _behind(ran: set) -> set:
    """The stamps ("c", "m") of the functions that ran, given as (file, function), and of what stands behind them that
    did not start in the row: each file's own statements; the functions those call as the file loads; a constant's file;
    a function whose decorator may keep its answer; and, where a function reads a table, a global or an object's
    attribute that another fills, the filler and all it names (it may have been filled before the row began: `deep`).
    A function that has never run in this process stands behind nothing."""
    mods = {f: m for m in list(sys.modules.values()) if isinstance(f := getattr(m, "__file__", None), str)}
    seen, tables, attrs, whole, never = set(), set(), set(), set(), {}
    todo = [(f, u, False) for f, u in ran]
    tells = _tells() or started.on

    def add(src, unit):
        at = (src.name, unit)
        if at not in ran and at not in never:
            never[at] = tells and _never(src, unit, mods)
        if not never.get(at):
            todo.append((*at, True))

    def across() -> bool:
        """Over the files met: a value's cached method, and a table or an attribute filled from another file."""
        named = {n.rpartition(".")[2] for _f, n in tables}
        for src in [_source(n) for n in {n for n, _u, _d in seen}]:
            for u in src.units:
                if u.rpartition(".")[2] in attrs and "." in u and src.kept(u):
                    add(src, u)
            for c, u in src.far:
                at = _means(src, c) if c[0] else None
                if c[1] in named if not c[0] else at and at[0] and at[0] is not src and (at[0].name, at[1]) in tables:
                    add(src, u)
        todo[:] = [t for t in todo if t not in seen]
        return bool(todo)
    while todo or across():
        name, unit, deep = item = todo.pop()
        if item in seen or (name, unit, True) in seen or _volatile(name):
            continue
        seen.add(item)
        src = _source(name)
        todo.append((name, "", False))
        chains, called = src.loads() if not unit else (src.names(unit)[0], ())
        if unit:
            for w in {w for n in src.names(unit)[2] & src.fills.keys() for w in src.fills[n]}:
                add(src, w)
            tables |= {(name, n) for n in src.names(unit)[2]}
        for c in chains:
            if c[0] == "":
                attrs.add(c[1])
                continue
            there, what = _means(src, c, unit) or (None, "")
            if there is None:
                whole |= {("f", what)} if what else set()
                continue
            every = deep or c in called
            while what and what not in there.units and what not in there.classes and "." in what:
                what = what.rpartition(".")[0]        # `TABLE.get`, `Class.CONSTANT`: the thing it is asked of
            if what in there.units:
                if every or there.kept(what):
                    add(there, what)
            elif what in there.classes:
                if every and c[0] not in ("self", "cls"):      # an object made then: any method may have run
                    for u in there.units:
                        if u.startswith(f"{what}."):
                            add(there, u)
                if not unit and f"{what}.__init_subclass__" in there.units:
                    add(there, f"{what}.__init_subclass__")
                todo.append((there.name, "", False))
            elif what in there.binds:
                todo.append((there.name, "", False))
                if there is not src and unit:
                    tables.add((there.name, what))
                    for w in there.fills.get(what, ()):
                        add(there, w)
    return whole | {("c" if u else "m", f"{f}::{u}") for f, u, _ in seen}


def _code(ran: set) -> set:
    """What a row ran, as the things its stamps are taken of."""
    ran = ran.copy()                 # a thread the row started may still be writing its own lines into it
    whole, parts = set(), set()
    ran = ran.copy()        # the row may still be running: what this starts, or another thread, adds to it meanwhile
    out = {(k, p) if k not in ("c", "m") or _source(p.partition("::")[0]) else ("f", p.partition("::")[0])
           for k, p in (i[1:] for i in ran if i[0] is None)}
    blind = any(i[0] == "" for i in ran)          # another interpreter ran for the row
    for f, q, line in (i for i in ran if i[0] and i[0].startswith(str(REPO))):
        n = _norm(f)
        if _volatile(n) or not n.startswith("@/"):
            continue
        src = None if blind or q is None else _source(n)
        unit = src.unit(q, line) if src else None
        if unit is None:
            whole.add(n)
        else:
            parts.add((n, unit))
    return out | {("f", n) for n in whole} | {(k, p) for k, p in _behind(parts) if p.partition("::")[0] not in whole}


@functools.cache
def _form() -> str:
    """The version of this cache an entry was written by: its own code, so an entry it would now write otherwise is stale."""
    return _sha([_tree(Path(__file__).read_bytes())])


# the form before `code=`: it wrote every row it kept as this one writes a row without a declared version, so those stand
# (a change of what an entry holds, or of how it is judged, empties this)
SAME_FORMS = ("08d13d8c13b0f706",)

# our code read as a file (a tool's own keys hash the sources they run: tools/navmesh/memo.py, codekey.py), never data
CODE_READ = re.compile(r"@/(?:tools|tooling)/.*\.(?:py|cs|csproj)|@/tools/navmesh/same-code\.json")


def _is_code(kind: str, path: str) -> bool:
    """A stamp of our code, which a declared version stands for: what ran, a source read as a file, a listing of sources."""
    return kind in ("c", "m") or bool(CODE_READ.fullmatch(path)) or (kind == "d" and path.startswith("@/tools/"))


def _valid(entry: dict) -> bool:
    """Every thing it read and ran stands as it was; and it kept the code that ran (an entry that kept no file of ours
    knew nothing of what it read). An entry an older form of this cache wrote never stands. A file whose content is the
    recorded one (`files`) is not taken apart: all its parts stand."""
    if entry.get("v") not in (_form(), *SAME_FORMS) or not any(k == "v" or p.startswith("@/") and ".py" in p for k, p, _s in entry["reads"]):
        return False
    same = functools.cache(lambda file: entry["files"].get(file) == stamp("f", file))
    return all((k in ("c", "m") and same(p.partition("::")[0])) or stamp(k, p) == s for k, p, s in entry["reads"])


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


def _apart(fn, *args):
    """`fn(*args)`, this cache's own reading: none of it is recorded for a row that runs now."""
    was, _own.on = getattr(_own, "on", False), True
    try:
        return fn(*args)
    finally:
        _own.on = was


def _of_step(entry: dict, code: str) -> bool:
    """An entry a declared step may take: stamped with its version (`_valid` says whether it is today's), or of before the
    step had one, which stands by the code that ran while the version is still its first."""
    return any(k == "v" and p == code for k, p, _s in entry["reads"]) or stamp("v", code) == f"{code}-v1"


def cached(name: str, fn, args=None, pickled: bool = False, work: Path | None = None, code: str | None = None):
    """`fn()`'s result, kept by the stamps of what it read (the module's words) and by `args`, the values it was
    given (hashed by their pickle): JSON, or any picklable value when `pickled`. `work`: the folder `fn` keeps its own
    part results in, which is no input: where it lies and what is left in it never decide whether the result stands.
    `code`: the step of tools/output_versions.json whose declared version stands for all the code `fn` runs."""
    if code and _apart(stamp, "v", code) is None:
        raise KeyError(f"{name}: {code} has no row in tools/output_versions.json")
    if os.environ.get("ARGONIA_DRAFT_NOCACHE"):
        return fn()
    import base64
    import pickle
    given = hashlib.sha256(pickle.dumps(args, protocol=4)).hexdigest()[:24] if args is not None else None
    d = root() / name
    verify = bool(os.environ.get("ARGONIA_ROWCACHE_VERIFY"))   # the shared test: every kept result made again
    kept_hit = None
    for f, e in _apart(_load, d) if d.is_dir() else []:
        if e.get("args") == given and (not code or _apart(_of_step, e, code)) and _apart(_valid, e):
            if not verify:
                os.utime(f)
                for k, p, _s in e["reads"] if _rec else ():      # the row this one is inside stands on them too
                    _saw((None, k, p))
                return pickle.loads(base64.b64decode(e["result"])) if e.get("pickled") else e["result"]
            kept_hit = (f, e)
            break
    _install()
    reads: set = set()
    _rec.append(reads)
    told = _told()
    ran = _code_start()
    try:
        result = fn()
    finally:
        _drop(_rec, reads)
        _code_stop(ran, told)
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
    if work:
        own = f"{_norm(str(work))}/"
        reads = {(k, p) for k, p in reads if k == "w" or not f"{_norm(p)}/".startswith(own)}
    _apart(_keep, d, given, pickled, result, reads, ran, code)
    return result


def _keep(d: Path, given: str | None, pickled: bool, result, reads: set, ran: set, code: str | None = None) -> None:
    """A result written beside the stamps of what its row read and ran."""
    import base64
    import pickle
    # the code that ran, function by function (never every module the process had loaded: an edit of the checks remade
    # Helstrom's navmesh, 300 s, 2026-12-19; never a whole file for one function of it: 2,823 room meshes made again in
    # two days, 1,974 of them the same, 2026-12-25)
    made = {_norm(p) for k, p in reads if k == "w"}      # what the row wrote is its output, never its input
    while True:
        stood = {(k, _norm(p)) for k, p in reads if k != "w"}
        if code:       # with what the kept rows inside it stand on; all code but its own version left out
            stood = {(k, p) for k, p in stood | {i[1:] for i in ran if i[0] is None} if not _is_code(k, p)} | {("v", code)}
        else:
            stood |= _code(ran)
        whole = {n for k, n in stood if k == "f"}
        kept = sorted((k, n) for k, n in stood if not _volatile(n) and (k, n) not in {("f", m) for m in made}
                      and not (k in ("c", "m") and n.partition("::")[0] in whole))
        stamped = [[k, p, stamp(k, p)] for k, p in kept]
        if not any(k in ("c", "m") and st is None and not _source(p.partition("::")[0]) for k, p, st in stamped):
            break             # else a file could not be taken apart after all: once more, with it whole
    files = {n: stamp("f", n) for n in sorted({p.partition("::")[0] for k, p in kept if k in ("c", "m")})}
    # a thing read that is gone now (a temporary file) is no input; one that never existed (a probe) must stay absent
    entry = {"v": _form(), "at": time.time(), "files": files, "reads": stamped, "args": given, "pickled": pickled,
             "result": base64.b64encode(pickle.dumps(result, protocol=4)).decode() if pickled else result}
    d.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(json.dumps([entry["v"], entry["reads"], given]).encode()).hexdigest()[:16]
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w") as h:
        json.dump(entry, h)
    os.replace(tmp, d / f"{key}.json")
    for f, _e in _load(d)[KEEP:]:
        f.unlink(missing_ok=True)


# caches every place tool keeps by its own content key (meshes, shapes, footprints): derived, rewritten by others
DERIVED = ("/out/places/assets/", "/out/places/shapes/", "/out/places/maps/", "/out/places/footprints.json",
           "/out/places/cache/")


# the machine's admission notes, which every job that starts or ends rewrites: 2026-12-23, a row admitted while it ran
# kept them as read, so one walking mesh of the same inputs was made four times in one update (110 of 145 place rows held
# them); and what a .NET build leaves beside its sources
LOCKS = str(Path.home() / ".argonia" / "locks")
# how the machine runs, never what a result is, each as LOCKS is (2026-12-25: one gear list made 15 times, the same each
# time, for a change of `.git` or of heavy_lock.py): `.git` is opened only to find the main tree of a worktree; heavy_lock
# decides when a job starts, with its copy for every tree under ~/.argonia/lib; outlink where a tree's out/ lies, and what
# is read there is kept as read itself; and this cache, whose own code is each entry's `v` (`_form`)
RUN_ONLY = ("@/.git", "@/tools/places/heavy_lock.py", "@/tools/places/outlink.py", "@/tools/places/draft/rowcache.py")
LOCK_LIB = os.environ.get("ARGONIA_HEAVY_LIB") or str(Path.home() / ".argonia" / "lib" / "heavy_lock")
NET_MADE = re.compile(r"/(?:obj|bin)(?:/|$)")


def _volatile(p: str) -> bool:
    """What a row reads that is no input: the interpreter's own files, /proc, /dev, temporary files, the derived
    caches (DERIVED), how the machine runs (RUN_ONLY, LOCKS) and this cache. A repository file (`@/...`) is an input wherever the repository stands, a
    worktree under /tmp too (else a row run there keeps nothing it read and stands for the place for ever)."""
    if p.startswith("@/"):
        return p.partition("::")[0] in RUN_ONLY or p.startswith("@/.git/") or any(x in p for x in DERIVED) or "__pycache__" in p or bool(NET_MADE.search(p))
    return any(x in p or p.startswith("@" + x) for x in DERIVED) or p.startswith(("/proc", "/dev", "/sys", "/tmp", sys.prefix, sys.base_prefix, tempfile.gettempdir())) \
        or "__pycache__" in p or p.startswith((str(root()), str(Path.home() / ".argonia" / "cache"), str(PARSED), PIECES, LOCKS, LOCK_LIB)) \
        or "site-packages" in p


# the parsed bundles (draft/io._parsed): a cache of the bundle files, which it notes as read (`note`) in its place
PARSED = Path(os.environ.get("ARGONIA_BUNDLE_PARSED") or Path.home() / ".argonia" / "state" / "bundle-parsed")
# and the pieces' groundings (look/piecekeep.py), each kept by the content of all it reads
PIECES = os.environ.get("ARGONIA_DRAFT_PIECES") or str(Path.home() / ".argonia" / "state" / "draft-pieces")
