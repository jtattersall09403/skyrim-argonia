"""tools/places/draft/rowcache.py: a kept row stands until the code it ran changes, function by function."""
import importlib
import json
import multiprocessing as mp
import sys
from pathlib import Path

import pytest

from tools.places.draft import rowcache

MAIN = '''"""A made-up tool."""
import functools
from made import sizes
from made.other import helper

LIMIT = 3
_TABLE = {}


def ran(n=2):
    """What ran."""
    def inner(x):
        return x + LIMIT
    return inner(n) + helper()


def idle():
    return "idle"


def table():
    if "k" not in _TABLE:
        _TABLE["k"] = fill()
    return _TABLE["k"]


def fill():
    return deeper()


def deeper():
    return 5


@functools.lru_cache
def kept():
    return 7


def asks():
    return kept()


def sized():
    return sizes.STEP


def forks():
    import multiprocessing as mp
    with mp.get_context("fork").Pool(1) as pool:
        return pool.map(worker, [1])


def worker(x):
    return x * 2


class Thing:
    def value(self):
        return 1


def begun():
    yield 1
    yield 2


def _made():
    return 4


AT_LOAD = _made()

if __name__ == "__main__":
    idle()
'''
OTHER = "def helper():\n    return 1\n\n\ndef unused():\n    return 2\n"


@pytest.fixture
def made(tmp_path, monkeypatch):
    """(edit a file of a made-up package, run a row over it: how often it has really run)."""
    pkg = tmp_path / "repo" / "made"
    pkg.mkdir(parents=True)
    for name, text in (("__init__", ""), ("main", MAIN), ("other", OTHER), ("sizes", "STEP = 8\n")):
        (pkg / f"{name}.py").write_text(text)
    monkeypatch.setattr(rowcache, "REPO", tmp_path / "repo")
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    for v in ("ARGONIA_DRAFT_NOCACHE", "ARGONIA_ROWCACHE_VERIFY"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.syspath_prepend(str(tmp_path / "repo"))
    runs = []

    def fresh():
        for m in [m for m in sys.modules if m.split(".")[0] == "made"]:
            del sys.modules[m]
        importlib.invalidate_caches()
        return importlib.import_module("made.main")

    def run(call="ran", before=None):
        mod = fresh()
        if before:
            before(mod)

        def row():
            runs.append(1)
            return call(mod) if callable(call) else getattr(mod, call)()
        rowcache.cached("made", row)
        return len(runs)

    def edit(old, new, name="main"):
        f = pkg / f"{name}.py"
        assert f.read_text().count(old) == 1
        f.write_text(f.read_text().replace(old, new))
    yield edit, run
    for m in [m for m in sys.modules if m.split(".")[0] == "made"]:
        del sys.modules[m]


def test_an_edit_of_a_function_that_did_not_run_keeps_the_row(made):
    edit, run = made
    assert run() == run() == 1
    edit('return "idle"', 'return "busy"')
    edit("return 2\n", "return 3\n", "other")
    edit("def idle():", "def added():\n    return 0\n\n\ndef idle():")
    assert run() == 1


@pytest.mark.parametrize("old, new, name", [
    ("return inner(n) + helper()", "return inner(n) - helper()", "main"),      # the function that ran
    ("return x + LIMIT", "return x - LIMIT", "main"),                          # one nested in it
    ("LIMIT = 3", "LIMIT = 4", "main"),                                        # a constant
    ("n=2", "n=3", "main"),                                                    # a default value
    ("return 1\n", "return 9\n", "other"),                                     # a helper in another file
    ("def ran(", "@functools.lru_cache\ndef ran(", "main"),                    # a decorator
    ("def _made():\n    return 4", "def _made():\n    return 5", "main"),      # a function called as the file loads
    ("def idle():", "def helper():\n    return 0\n\n\ndef idle():", "main"),   # one that hides a name it uses
])
def test_an_edit_of_what_ran_makes_the_row_again(made, old, new, name):
    edit, run = made
    assert run() == 1
    edit(old, new, name)
    assert run() == run() == 2


def test_a_comment_a_docstring_and_a_move_keep_the_row(made):
    edit, run = made
    assert run() == 1
    edit('"""A made-up tool."""', '"""Said otherwise."""\n# a comment\n\n')
    edit('"""What ran."""', '"""What ran, said otherwise."""   # and a comment')
    assert run() == 1


@pytest.mark.parametrize("call, old, new", [
    ("table", "return deeper()", "return deeper() + 1"),
    ("table", "return 5", "return 6"),
    ("asks", "return 7", "return 8"),
])
def test_what_a_table_or_a_cache_was_filled_by_before_the_row_counts(made, call, old, new):
    edit, run = made

    def before(mod):
        getattr(mod, call)()
    assert run(call, before) == run(call, before) == 1
    edit('return "idle"', 'return "busy"')
    assert run(call, before) == 1
    edit(old, new)
    assert run(call, before) == 2


def test_a_constant_of_a_file_none_of_whose_functions_ran_counts(made):
    edit, run = made
    assert run("sized") == 1
    edit("STEP = 8", "STEP = 9", "sizes")
    assert run("sized") == 2


def test_a_method_that_ran_counts(made):
    edit, run = made
    assert run(lambda m: m.Thing().value()) == 1
    edit("        return 1\n\n\ndef begun", "        return 2\n\n\ndef begun")
    assert run(lambda m: m.Thing().value()) == 2


def test_a_generator_begun_before_the_row_counts(made):
    edit, run = made
    held = {}

    def before(mod):
        held["g"] = mod.begun()
        next(held["g"])
    assert run(lambda m: next(held["g"]), before) == 1
    edit("yield 2", "yield 3")
    assert run(lambda m: next(held["g"]), before) == 2


@pytest.mark.skipif("fork" not in mp.get_all_start_methods(), reason="no fork here")
def test_what_a_forked_worker_ran_counts(made):
    edit, run = made
    assert run("forks") == run("forks") == 1
    edit('return "idle"', 'return "busy"')
    assert run("forks") == 1
    edit("return x * 2", "return x * 3")
    assert run("forks") == 2


def test_a_row_stands_on_the_kept_row_inside_it(made):
    edit, run = made

    def outer(mod):
        return rowcache.cached("inner", mod.ran)
    run(lambda m: rowcache.cached("inner", m.ran) and 0)     # the inner row is kept now
    n = run(lambda m: [outer(m)])
    assert run(lambda m: [outer(m)]) == n
    edit("return inner(n) + helper()", "return inner(n) - helper()")
    assert run(lambda m: [outer(m)]) == n + 1


def _all_edits_of_the_file(edit, run):
    assert run() == run() == 1
    edit('return "idle"', 'return "busy"')
    assert run() == 2


def test_an_interpreter_without_monitoring_counts_the_whole_file(made, monkeypatch):
    monkeypatch.delattr(sys, "monitoring", raising=False)
    _all_edits_of_the_file(*made)


def test_a_function_made_by_exec_counts_its_file_whole(made):
    edit, run = made
    call = 'def made_up():\n    exec("def g(): return 1", globals())\n    return g()   # noqa: F821\n\n\ndef idle():'
    edit("def idle():", call)
    assert run("made_up") == 1
    edit('return "idle"', 'return "busy"')
    assert run("made_up") == 2


def test_a_file_that_moved_under_the_process_counts_whole(made, tmp_path):
    edit, run = made
    main = tmp_path / "repo" / "made" / "main.py"
    assert run(before=lambda m: main.write_text("# one\n" * 40 + MAIN)) == 1
    kept = json.loads(next((tmp_path / "rows" / "made").glob("*.json")).read_text())
    assert "f" in [k for k, p, _ in kept["reads"] if p == "@/made/main.py"]


def test_a_row_kept_before_this_form_is_stale_once(made, tmp_path):
    _edit, run = made
    assert run() == 1
    f = next((tmp_path / "rows" / "made").glob("*.json"))
    e = json.loads(f.read_text())
    del e["v"], e["files"]
    f.write_text(json.dumps(e))
    assert run() == run() == 2


def test_importing_a_module_inside_the_row_is_no_reading_of_its_file(made):
    edit, run = made

    def late(mod):
        for m in ("made.main", "made.other"):
            del sys.modules[m]
        return importlib.import_module("made.main").ran()
    assert run(late) == 1
    edit('return "idle"', 'return "busy"')
    assert run(late) == 1
    edit("LIMIT = 3", "LIMIT = 4")
    assert run(late) == 2


def test_how_the_machine_runs_is_no_input():
    for p in ("@/.git", "@/.git/HEAD", "@/tools/places/heavy_lock.py", "@/tools/places/outlink.py",
              "@/tools/places/heavy_lock.py::heavy_lock",
              str(Path.home() / ".argonia/lib/heavy_lock/heavy_lock.py")):
        assert rowcache._volatile(p), p
    assert not rowcache._volatile("@/.gitignore") and not rowcache._volatile("@/tools/places/build.py::")


FAR = """import functools
from made import main
STORE = {}


def fill():
    STORE["a"] = 5


def outside():
    main._TABLE["far"] = 6


def through(m):
    m._TABLE["far"] = 8


def nothing():
    return 0


class Far:
    @functools.cached_property
    def big(self):
        return 11


class Base:
    def __init_subclass__(cls):
        cls.n = 7
"""
MORE = """
from made import far


def by_alias():
    t = _TABLE
    if "a" not in t:
        t["a"] = deeper()
    return t["a"]


def by_default(_c={}):
    if "a" not in _c:
        _c["a"] = deeper()
    return _c["a"]


def put(d):
    d["p"] = 5


def by_call():
    if "p" not in _TABLE:
        put(_TABLE)
    return _TABLE["p"]


def from_far():
    return far.STORE["a"]


def from_here():
    return _TABLE["far"] + far.nothing()


def of_far(t=far.Far()):
    return t.big + far.nothing()


class Holder:
    def __init__(self):
        self.a, self.b = 5, None

    def first(self):
        return self.a

    def memo(self):
        if self.b is None:
            self.b = deeper()
        return self.b

    @functools.cached_property
    def big(self):
        return 5


HELD = Holder()
FUNCS = (deeper,)
VALUES = [f() for f in FUNCS]


class Sub(far.Base):
    pass


def spawns():
    import os
    import sys
    return os.system(f"{sys.executable} -c pass")


def says():
    return says.__doc__


def branches(flag=False):
    _TABLE["n"] = 1
    if flag:
        _TABLE["n"] = idle()
    return _TABLE.get("n")


if __name__"""


@pytest.fixture
def more(made, tmp_path):
    edit, run = made
    (tmp_path / "repo" / "made" / "far.py").write_text(FAR)
    edit("\nif __name__", MORE)
    return edit, run


FIVE = ("return 5\n\n\n@functools.lru_cache", "return 6\n\n\n@functools.lru_cache", "main")


@pytest.mark.parametrize("call, before, edit_", [
    ("by_alias", "by_alias", FIVE),
    ("by_default", "by_default", FIVE),
    ("by_call", "by_call", ('d["p"] = 5', 'd["p"] = 6', "main")),
    ("from_far", lambda m: m.far.fill(), ('STORE["a"] = 5', 'STORE["a"] = 6', "far")),
    ("from_here", lambda m: m.far.outside(), ('["far"] = 6', '["far"] = 7', "far")),
    ("from_here", lambda m: m.far.through(m), ('["far"] = 8', '["far"] = 9', "far")),
    ("of_far", "of_far", ("return 11", "return 12", "far")),
    (lambda m: m.HELD.first(), None, ("self.a, self.b = 5", "self.a, self.b = 6", "main")),
    (lambda m: m.HELD.memo(), lambda m: m.HELD.memo(), FIVE),
    (lambda m: m.idle() and m.VALUES, None, FIVE),
    (lambda m: m.idle() and m.Sub.n, None, ("cls.n = 7", "cls.n = 8", "far")),
    ("spawns", None, ('return "idle"', 'return "busy"', "main")),
])
def test_what_stood_filled_before_the_row_counts_however_it_was_filled(more, call, before, edit_):
    edit, run = more
    first = (lambda m: getattr(m, before)()) if isinstance(before, str) else before
    assert run(call, first) == run(call, first) == 1
    edit(*edit_)
    assert run(call, first) == 2


def test_a_file_that_reads_a_docstring_counts_them(more):
    edit, run = more
    edit("def says():\n", 'def says():\n    """One."""\n')
    assert run("says") == run("says") == 1
    edit("One.", "Two.")
    assert run("says") == 2


def test_a_function_a_filler_names_but_nothing_ever_ran_keeps_the_row(more):
    edit, run = more
    assert run("branches") == 1
    edit('return "idle"', 'return "busy"')
    assert run("branches") == 1
    assert run("branches", lambda m: m.branches(True)) == 1      # the row kept above still stands on what it stood on


def test_an_interpreter_that_cannot_tell_what_ever_ran_takes_all_a_filler_names(more, monkeypatch):
    edit, run = more
    monkeypatch.setattr(rowcache.started, "on", False)
    monkeypatch.setattr(rowcache, "_tells", lambda: False)
    assert run("branches") == 1
    edit('return "idle"', 'return "busy"')
    assert run("branches") == 2


def test_an_expression_too_deep_to_write_out_counts_its_file_whole(made):
    edit, run = made
    edit("def idle():", "def long():\n    return " + "+".join(["1"] * 1200) + "\n\n\ndef idle():")
    assert run("long") == run("long") == 1
    edit('return "idle"', 'return "busy"')
    assert run("long") == 2


<<<<<<< HEAD
def test_a_row_still_running_may_add_to_what_it_ran_while_that_is_read(monkeypatch):
    """Coldbrine's landing stopped with `Set changed size during iteration`: reading what a row ran starts functions, and
    each one started is added to that same row."""
    ran = {(None, "c", f"@/tools/places/made{i}.py::a") for i in range(40)} | {(f"{rowcache.REPO}/tools/places/made.py", "a", 1)}

    def grows(name):
        ran.add((None, "f", f"{name}{len(ran)}"))
    monkeypatch.setattr(rowcache, "_source", grows)
    assert len(rowcache._code(ran)) >= 40
=======
def test_a_row_that_still_records_is_read_from_a_copy(monkeypatch):
    """Reading a source for `_code` runs code that the recorder adds to the very set being read."""
    from tools.places.draft import rowcache
    ran = {(None, "c", f"tools/a{i}.py::f") for i in range(4)}

    def source(name):
        ran.add((None, "c", f"tools/more{len(ran)}.py::g"))
        return None
    monkeypatch.setattr(rowcache, "_source", source)
    assert {p for _k, p in rowcache._code(ran)} >= {f"tools/a{i}.py" for i in range(4)}
>>>>>>> d817cebb1e (Marshgate's and Hist-Deek Fen's shores drawn smooth; a draft check that still records its row no longer stops)
