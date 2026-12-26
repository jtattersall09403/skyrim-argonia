"""What a piece of our Python code is made of, for a key that moves only when that code changes.

    closure("tools.newworld.verify")  -> the repo files a module runs: itself, what it and they import as they load,
                                         the packages they sit in, and the modules they import inside a function
    names_code(path, names)            -> the source of the named top-level definitions of one file and of every
                                         definition of that file they use, with the files of the modules they import
                                         (verify.py's groups each keyed by their own rows' code: tools/newworld/verify.py)

A module of ours is one under tools/. A module named only at run time (importlib with a string) is not seen: name it
as a read of its own where a check depends on one.
"""
from __future__ import annotations

import ast
import functools
import hashlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = "tools"


def module_file(name: str, repo: Path = REPO) -> Path | None:
    base = repo / Path(*name.split("."))
    for p in (base.with_suffix(".py"), base / "__init__.py"):
        if p.is_file():
            return p
    return None


def _module_of(path: Path, repo: Path) -> str:
    rel = path.relative_to(repo).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def imports_of(tree: ast.AST, here: str, is_pkg: bool, lazy: bool | None = None) -> set[str]:
    """The modules of ours an AST imports, absolute and relative, and the submodules a `from x import y` names:
    those it imports when it runs (`lazy` False: outside any function), those inside functions alone (True), or
    both (None)."""
    out: set[str] = set()
    pkg = here if is_pkg else here.rpartition(".")[0]

    def walk(node, in_fn):
        for ch in ast.iter_child_nodes(node):
            fn = in_fn or isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
            if isinstance(ch, (ast.Import, ast.ImportFrom)) and (lazy is None or lazy == fn):
                yield ch
            yield from walk(ch, fn)
    for node in ([tree] if isinstance(tree, (ast.Import, ast.ImportFrom)) and lazy is None else walk(tree, False)):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg.split(".")
                base = base[:len(base) - (node.level - 1)] if node.level > 1 else base
                mod = ".".join(base + ([node.module] if node.module else []))
            else:
                mod = node.module or ""
            out.add(mod)
            out |= {f"{mod}.{a.name}" for a in node.names}
    return {m for m in out if m == ROOT or m.startswith(ROOT + ".")}


def _files(mods: set[str], repo: Path) -> set[Path]:
    """Each module's file and the packages it sits in (they run first)."""
    files = set()
    for m in mods:
        parts = m.split(".")
        for i in range(1, len(parts) + 1):
            f = module_file(".".join(parts[:i]), repo)
            if f is not None:
                files.add(f)
    return files


@functools.lru_cache(maxsize=None)
def _direct(path: Path, repo: Path, lazy: bool) -> tuple[Path, ...]:
    tree = ast.parse(path.read_bytes())
    return tuple(sorted(_files(imports_of(tree, _module_of(path, repo), path.name == "__init__.py", lazy), repo)))


def _top(start: set[Path], repo: Path) -> set[Path]:
    seen, todo = set(start), list(start)
    while todo:
        for f in _direct(todo.pop(), repo, False):
            if f not in seen:
                seen.add(f)
                todo.append(f)
    return seen


def closure(module: str, repo: Path = REPO) -> list[Path]:
    """The files of ours that running `module` reads as code: what it imports when it loads, theirs in turn, and the
    packages they sit in; and the modules any of those imports inside a function (they run when it is called), with
    what those load. A function-level import inside such a module is not followed further: a module reached only so
    runs the function its caller calls, not every function of its own."""
    return list(_closure(module, Path(repo)))


# the interpreter guard each tool package runs as it loads (tools/venv_guard.py): it refuses a python without our
# packages before any work, and never changes what a stage makes; its file and its two lines in a package's
# __init__ are no code of a stage's (2026-12-20: its arrival made every stage of the world stale)
GUARD = "tools/venv_guard.py"
# tools/places' package files that decide only where a job finds out/ (outlink: a lane's worktree linked to the main
# tree's) and when a heavy job is admitted (heavy_lock, and __init__'s MEMORY_VERSION it counts by): what a stage makes
# never depends on them, so they are no code of a stage's (2026-12-20: a MEMORY_VERSION bump made signposts, caches,
# height-fog, map, smithing and esm stale). test_places_init_holds_only_run_settings keeps __init__ to that.
RUN_ONLY = ("tools/places/__init__.py", "tools/places/outlink.py", "tools/places/heavy_lock.py", "tools/places/started.py")
NOT_CODE = (GUARD, *RUN_ONLY)


def _is_guard(node: ast.AST) -> bool:
    if isinstance(node, ast.ImportFrom) and node.module == GUARD[:-3].replace("/", "."):
        return True
    return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "require" and not node.value.args)


@functools.lru_cache(maxsize=None)
def _closure(module: str, repo: Path) -> tuple[Path, ...]:
    start = module_file(module, repo)
    if start is None:
        return ()
    loaded = _top(_files({module}, repo), repo)
    called = _top({f for p in loaded for f in _direct(p, repo, True)}, repo)
    return tuple(sorted(f for f in loaded | called if f not in {repo / n for n in NOT_CODE}))


# what a message says never changes what a stage makes: a Python file is digested by its syntax tree with its
# docstrings, its comments and the words of what it prints or logs left out (SAYS), so a reworded message leaves every
# stage that reads the file current. LEGACY: the file's bytes, as records made before this were keyed (rebuild rekey).
SAYS = {"print", "log", "say", "warn"}
LEGACY = False


def code_digest(data: bytes, name: str = "") -> bytes:
    """A Python file's digest as a stage's key reads it (SAYS); any other file's, its bytes'."""
    if LEGACY or not name.endswith(".py"):
        return hashlib.sha256(data).digest()
    try:
        tree = ast.parse(data)
    except (SyntaxError, ValueError):
        return hashlib.sha256(data).digest()
    if any(_is_guard(n) for n in tree.body) and any(isinstance(n, ast.ImportFrom) and _is_guard(n) for n in tree.body):
        tree.body = [n for n in tree.body if not _is_guard(n)]
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            body[0] = ast.Pass()            # a docstring
        if isinstance(node, ast.Call):
            f = node.func
            said = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if said in SAYS:
                node.args = [a if not isinstance(a, (ast.JoinedStr, ast.Constant, ast.BinOp)) else ast.Constant("")
                             for a in node.args]
    return hashlib.sha256(b"ast1:" + ast.dump(tree).encode()).digest()


@functools.lru_cache(maxsize=None)
def _file_sha(f: Path) -> bytes:
    return code_digest(f.read_bytes(), str(f))


def set_legacy(on: bool) -> None:
    global LEGACY
    LEGACY = on
    _file_sha.cache_clear()


def files_digest(files, repo: Path = REPO) -> str:
    h = hashlib.sha256()
    for f in sorted(files):
        h.update(f"{Path(f).relative_to(repo)}:".encode() + _file_sha(Path(f)))
    return h.hexdigest()[:20]


def names_code(path: Path, roots: list[ast.AST], repo: Path = REPO, leave: tuple = ()) -> str:
    """A digest of the given AST nodes of one file, of every top-level definition of that file they use (by name,
    in turn; but the names in `leave`), and of the closures of the modules of ours they import."""
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    top: dict[str, list[ast.AST]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            top.setdefault(node.name, []).append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for t in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        top.setdefault(n.id, []).append(node)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                top.setdefault((a.asname or a.name).split(".")[0], []).append(node)
    here = _module_of(path, repo)
    taken: list[ast.AST] = []
    todo = list(roots)
    while todo:
        node = todo.pop()
        if any(node is t for t in taken):
            continue
        taken.append(node)
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and n.id in top and n.id not in leave:
                todo += top[n.id]
    mods = set()
    for node in taken:
        mods |= imports_of(node, here, path.name == "__init__.py")
    files = {f for m in mods for f in closure(m, repo)} - {path}
    h = hashlib.sha256()
    for node in sorted(taken, key=lambda n: (n.lineno, n.col_offset)):
        h.update((ast.get_source_segment(src, node) or ast.dump(node)).encode() + b"\0")
    h.update(files_digest(files, repo).encode())
    return h.hexdigest()[:20]


def _resolve(node: ast.ImportFrom, here: str, is_pkg: bool) -> str:
    if not node.level:
        return node.module or ""
    base = (here if is_pkg else here.rpartition(".")[0]).split(".")
    base = base[:len(base) - (node.level - 1)] if node.level > 1 else base
    return ".".join(base + ([node.module] if node.module else []))


def defs_code(module: str, names: tuple[str, ...], repo: Path = REPO) -> str:
    """A digest of the named top-level definitions of one module of ours and of everything they reach, followed
    definition by definition across modules: a name of the same file, `mod.attr` of a module of ours imported
    under any name, and `from mod import name`. A module of ours used whole (passed on, not through an attribute)
    is read whole (`closure`). So an edit to a function the named ones never reach leaves the digest as it was."""
    parts: dict = {}
    seen: set = set()
    whole: set = set()
    todo = [(module, n) for n in names]
    while todo:
        mod, name = todo.pop()
        if (mod, name) in seen:
            continue
        seen.add((mod, name))
        path = module_file(mod, repo)
        if path is None:
            continue
        st = path.stat()
        src, tree = _parsed(path, st.st_mtime_ns, st.st_size)
        is_pkg = path.name == "__init__.py"
        top: dict = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                top.setdefault(node.name, []).append(node)
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                for t in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name):
                            top.setdefault(n.id, []).append(node)
        if name not in top:          # a submodule named as an attribute, or a name the module imports
            sub = f"{mod}.{name}"
            if module_file(sub, repo) is not None:
                whole.add(sub)
                continue
        alias: dict = {}             # name -> (module, attribute or None)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.asname:
                        alias[a.asname] = (a.name, None)
                    else:
                        alias[a.name.split(".")[0]] = (a.name.split(".")[0], None)
            elif isinstance(node, ast.ImportFrom):
                m = _resolve(node, mod, is_pkg)
                for a in node.names:
                    sub = f"{m}.{a.name}"
                    alias[a.asname or a.name] = (sub, None) if module_file(sub, repo) is not None else (m, a.name)
        taken: list = []
        stack = list(top.get(name, []))
        while stack:
            node = stack.pop()
            if any(node is t for t in taken):
                continue
            taken.append(node)
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and n.id in top and n.id != name:
                    stack += top[n.id]
        parts[(mod, name)] = [ast.get_source_segment(src, n) or ast.dump(n)
                              for n in sorted(taken, key=lambda n: (n.lineno, n.col_offset))]
        for node in taken:
            attrs = {id(n.value) for n in ast.walk(node) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
            for n in ast.walk(node):
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias:
                    m, attr = alias[n.value.id]
                    if attr is None and module_file(m, repo) is not None:
                        todo.append((m, n.attr))
                elif isinstance(n, ast.Name) and n.id in alias and n.id not in top:
                    m, attr = alias[n.id]
                    if attr is not None and module_file(m, repo) is not None:
                        todo.append((m, attr))
                    elif attr is None and id(n) not in attrs and module_file(m, repo) is not None:
                        whole.add(m)
    h = hashlib.sha256()
    for k in sorted(parts):
        h.update(f"{k[0]}:{k[1]}\0".encode() + "\0".join(parts[k]).encode())
    h.update(files_digest({f for m in sorted(whole) for f in closure(m, repo)}, repo).encode())
    return h.hexdigest()[:20]


@functools.lru_cache(maxsize=None)
def _parsed(path: Path, mtime_ns: int = 0, size: int = 0):    # the file's time and size: an edit is read again
    src = path.read_text(encoding="utf-8")
    return src, ast.parse(src)
