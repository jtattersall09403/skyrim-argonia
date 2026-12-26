"""python -m tools.places <verb> [args]: each verb is the module tools.places.<verb> (dashes as underscores)
with a main(argv) -> int. Adding a verb is adding a module with a main; this file does not change. A module with no
main is a library, never listed as a verb."""
import importlib
import pkgutil
import sys
from pathlib import Path

import tools.places as pkg


def is_verb(m) -> bool:
    """A package (its __init__) or a module whose source defines main()."""
    path = Path(pkg.__path__[0]) / m.name
    src = path / "__init__.py" if m.ispkg else path.with_suffix(".py")
    return src.is_file() and "\ndef main(" in src.read_text()


# verbs that load a whole place and ran outside the heavy lock (2026-12-07: `draft check helstrom` at 3.4 GB while the
# machine swapped): they take it themselves; a build plans a whole place in this process (Gideon 1.8 GB, Giovesse 1.1 GB
# measured 2026-12-20, outside the admission), so it runs inside it whole; check and refresh take it for their heavy steps
# A verb that opens a place's scene (`Scene(`) or runs our dotnet tools takes the admission: its module calls heavy_lock or
# its name is here, as test_every_heavy_entry_point_takes_the_lock asks.
HEAVY_VERBS = ("draft", "rest", "layout", "build")
QUERY = ["search", "query"]      # reads the whole piece index (0.8 GB), whatever it is asked: one kind


VENV = Path.home() / ".argonia/venv"


def venv_to_run(prefix: str = sys.prefix, venv: Path = VENV) -> Path | None:
    """The project's venv python when this run is outside it, else None. The place verbs need its packages (scipy for
    `draft bare`, aiohttp for the look studio); a system python3 failed them deep inside a stage (2026-12-15)."""
    py = venv / "bin/python"
    if py.is_file() and Path(prefix).resolve() != venv.resolve():
        return py
    return None


MODULE_VERBS = ("build", "check", "refresh", "draft")   # runs whose loaded modules say what a place's verdict reads
MODULES = "place-modules.json"


def note_modules(verb: str, ids: list[str]) -> None:
    """The tools/places modules a finished build, check or refresh (green or red) of these places loaded, kept per place and verb in
    the state folder (tooling/every_place_stamp.py reads them: a change to a module no proving place loads owes no
    proving place's check)."""
    import json
    import os
    root = Path(__file__).resolve().parents[2]
    places = [i for i in ids if (root / "newworld/places" / i / "place.json").exists()]
    if not places:
        return
    mods = sorted(m.__file__ for m in list(sys.modules.values())
                  if getattr(m, "__name__", "").startswith("tools.places") and getattr(m, "__file__", None))
    rel = sorted({str(Path(f).resolve().relative_to(root)) for f in mods if str(Path(f).resolve()).startswith(str(root))})
    f = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / MODULES
    try:
        d = json.loads(f.read_text()) if f.exists() else {}
        for pid in places:
            d.setdefault(pid, {})[verb] = rel
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(d))
        tmp.replace(f)
    except (OSError, ValueError):
        pass


def main(argv: list[str]) -> int:
    verbs =sorted(m.name.replace("_", "-") for m in pkgutil.iter_modules(pkg.__path__)
                   if not m.name.startswith("_") and is_verb(m))
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: python -m tools.places <verb> [args]\nverbs: " + " ".join(verbs))
        return 0 if argv else 2
    name = argv[0].replace("-", "_")
    try:
        mod = importlib.import_module(f"tools.places.{name}")
    except ModuleNotFoundError as e:
        if e.name != f"tools.places.{name}":
            raise
        print(f"unknown verb {argv[0]!r}; verbs: " + " ".join(verbs), file=sys.stderr)
        return 2
    if argv[:2] == ["draft", "check"]:      # a call that cannot run says so now, not after its wait for the machine
        from tools.places.draft.check import misasked
        if wrong := misasked(argv[2:]):
            print(wrong)
            return 2
    from tools.places import timelog
    st, rc = timelog.begin(argv), 1
    try:
        if (name in HEAVY_VERBS or argv[:2] == QUERY) and not {"-h", "--help"} & set(argv[1:]):   # a verb that loads a whole place runs inside the machine-wide memory admission
            from tools.places.heavy_lock import heavy_lock
            kind = ["places", name, *[a for a in argv[1:] if not a.startswith("-") and "/" not in a][:2]]
            if "--only" in argv:   # a few rules alone: its own measured kind, far lighter than the whole check
                kind += ["only", argv[argv.index("--only") + 1] if argv.index("--only") + 1 < len(argv) else ""]
            from tools.places.heavy_lock import flags_of
            kind += flags_of(argv[1:])
            if argv[:2] == QUERY:
                kind = ["places", *QUERY]
            with heavy_lock(" ".join(kind), world="none" if argv[:2] == QUERY else None):
                rc = int(mod.main(argv[1:]) or 0)
        else:
            rc = int(mod.main(argv[1:]) or 0)
        return rc
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        raise
    finally:
        timelog.record(argv, st, rc)
        if rc in (0, 1) and name in MODULE_VERBS and "--only" not in argv and "--no-build" not in argv:
            note_modules(name, [a for a in argv[1:] if not a.startswith("-")])


if __name__ == "__main__":
    if (py := venv_to_run()) is not None:
        import os
        os.execv(str(py), [str(py), "-m", "tools.places", *sys.argv[1:]])
    sys.exit(main(sys.argv[1:]))
