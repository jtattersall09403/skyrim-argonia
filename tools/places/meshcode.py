"""The code that makes a place's outside walking mesh, and whether its declared version was bumped with it.

    python3 -m tools.places.meshcode                     what moved since the version was last stated (exit 1 if anything)
    python3 -m tools.places.meshcode --base <commit>     the same, with each function that differs from that commit's and its lines
    python3 -m tools.places.meshcode bump "<why>"        the mesh comes out otherwise: a new version, every mesh made again
    python3 -m tools.places.meshcode same "<why>"        the mesh comes out the same: the version stands, the code restated

The outside mesh the generator makes for a place (or its group) is kept by what it was given, every file it read and the
version declared for `places-navmesh` in tools/output_versions.json, never by the code that ran (rowcache, `code=`): Thorn's and the mine's
were made again, 454 s and 466 s, for edits that changed neither (2026-12-25). A version bumped by hand can be
forgotten, so the row also holds, file by file, a digest of the code that makes the mesh (`made_by`): every function
reached by name from ROOTS, the statements of its file that it or they name, and the generator's C# sources. The test
(tools/tests/test_places_meshcode.py) is red while a digest differs from the row's: say `bump` or `same`. The shared
test makes kept meshes again and compares (ARGONIA_ROWCACHE_VERIFY), which is what catches a wrong `same`. A mesh carried
from a source (carried_navmesh) reads the place through the studio's scene, too much code to state: it is kept by the code
that ran, as every other kept row is.
"""
from __future__ import annotations

import ast
import difflib
import hashlib
import json
import re
import subprocess
import sys

from tools import output_versions
from tools.places.draft import rowcache as rc

STEP = "places-navmesh"
BUILD = "@/tools/places/build.py"
ROOTS = ((BUILD, "exterior_navmesh"),)        # what the kept call runs, for a mesh the generator makes
SOURCES = "tools/navmesh/ArgoniaNav"        # the generator the mesh is made by


def _bound(st: ast.stmt) -> set[str]:
    """The names a statement of a file gives a value."""
    if isinstance(st, (ast.Import, ast.ImportFrom)):
        return {(a.asname or a.name).split(".")[0] for a in st.names}
    if isinstance(st, ast.ClassDef):
        return {st.name}
    return {n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}


def reached() -> dict[str, tuple[set[str], set[str]]]:
    """{file: (its functions, its other names)} reached by name from ROOTS, through every file of ours."""
    got: dict[str, tuple[set[str], set[str]]] = {}
    todo = list(ROOTS)
    done: set = set()
    while todo:
        item = name, what = todo.pop()
        if item in done:
            continue
        done.add(item)
        src = rc._source(name)
        if src is None:
            continue
        units, names = got.setdefault(name, (set(), set()))
        if what in src.units:
            units.add(what)
            chains, unit = src.names(what)[0], what
        else:       # a constant, a class, an import: the statements that make it, and what they name
            names.add(what)
            if what in src.classes:
                todo += [(name, u) for u in src.units if u.startswith(f"{what}.")]
            chains, unit = set(), ""
            for st in src.bare.body:
                if what in _bound(st):
                    chains |= {tuple(c) for n in ast.walk(st) if isinstance(n, (ast.Name, ast.Attribute)) and (c := rc._chain(n))}
        for c in chains:
            if c[0] == "":
                continue
            there, at = rc._means(src, c, unit) or (None, "")
            if there is None:
                continue
            while at and at not in there.units and at not in there.classes and "." in at:
                at = at.rpartition(".")[0]          # `TABLE.get`, `Class.CONSTANT`: the thing it is asked of
            if at in there.units or at in there.classes or at in there.binds:
                todo.append((there.name, at))
    return got


def made_by() -> dict[str, str]:
    """{file: digest} of the code that makes the mesh: a comment, a docstring, a move or an unreached function never
    moves it."""
    out = {}
    for name, (units, names) in reached().items():
        src = rc._source(name)
        told = [f"{u}={rc._sha(src.units[u])}" for u in sorted(units)]
        told += [ast.dump(st) for st in src.bare.body if not isinstance(st, (ast.Import, ast.ImportFrom)) and _bound(st) & names]
        out[name[2:]] = hashlib.sha256("\n".join(told).encode()).hexdigest()[:12]
    h = hashlib.sha256()
    for p in sorted((rc.REPO / SOURCES).glob("*.cs*")):
        h.update(p.name.encode() + b"\0" + p.read_bytes())
    out[f"{SOURCES}/*.cs*"] = h.hexdigest()[:12]
    return dict(sorted(out.items()))


def moved() -> list[str]:
    """The files whose part of the mesh's code is not what the row holds."""
    was, now = output_versions.table()[STEP].get("made_by") or {}, made_by()
    return sorted(f for f in was.keys() | now.keys() if was.get(f) != now.get(f))


MOST = 14        # the lines of one function's change that are printed


def _git(*a) -> str | None:
    r = subprocess.run(["git", "-C", str(rc.REPO), *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def _lines(was: str, now: str) -> list[str]:
    d = [x for x in difflib.unified_diff(was.splitlines(), now.splitlines(), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
    return d[:MOST] + ([f"... and {len(d) - MOST} lines more"] if len(d) > MOST else [])


def _parts(src, units, names) -> dict[str, str]:
    """{function, or the names a statement gives a value: its code} of what the mesh runs of a file."""
    if src is None:
        return {}
    got = {u: "\n".join(ast.unparse(n) for n in src.units[u]) for u in units if u in src.units}
    for st in src.bare.body:
        if not isinstance(st, (ast.Import, ast.ImportFrom)) and _bound(st) & names:
            got[", ".join(sorted(_bound(st) & names))] = ast.unparse(st)
    return got


def told(files: list[str], base: str) -> list[str]:
    """What changed in each moved file since `base`, the commit a lane left main at: the file, the function and its
    lines (owner, 2026-12-10: "This check should be made to record what is there")."""
    out, now = [], reached()
    base = (_git("merge-base", base, "HEAD") or base).strip()
    for f in files:
        if "*" in f:
            for p in (_git("diff", "--name-only", base, "--", SOURCES) or "").split():
                heads = re.findall(r"^@@ .*?@@ ?(.*)$", d := _git("diff", "-U0", base, "--", p) or "", re.M)
                out.append(f"{p}: in {'; '.join(dict.fromkeys(h.strip() or 'its head' for h in heads)) or 'the whole file'}")
                q = [x for x in d.splitlines() if x[:1] in "+-" and not x.startswith(("+++", "---"))]
                out += [f"    {x}" for x in q[:MOST]] + ([f"    ... and {len(q) - MOST} lines more"] if len(q) > MOST else [])
            continue
        if (rc.REPO / f).exists() and rc._source(f"@/{f}") is None:
            out.append(f"{f}: cannot be read as Python")
            continue
        units, names = now.get(f"@/{f}", (set(), set()))
        text_ = _git("show", f"{base}:{f}")
        a = _parts(rc._Source(f"@/{f}", text_.encode()) if text_ else None, units, names)
        b = _parts(rc._source(f"@/{f}"), units, names)
        differ = [k for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
        for k in differ:
            how = "new" if k not in a else "gone" if k not in b else "changed"
            out += [f"{f}: {k} {how}", *(f"    {x}" for x in _lines(a.get(k, ""), b.get(k, "")))]
        if not differ:
            out.append(f"{f}: its functions read as they did; the mesh now runs others of them than the row holds, by a change in another file "
                       f"(it runs {', '.join(sorted(units)) or 'none of it'})")
    return out


def state(why: str, bump: bool) -> None:
    """The row restated: today's code under the next version (`bump`) or the standing one."""
    t = output_versions.table()
    row = t[STEP]
    if bump:
        row["version"] += 1
        row["why"] = f"{row['version']}: {why}; {row['why']}"
    else:
        row["same"] = why
    row["made_by"] = made_by()
    output_versions.FILE.write_text(text(t))


def text(t: dict) -> str:
    """The table as its file is laid out: a step's `checks` on one line."""
    return re.sub(r'"checks": (\{[^}]*\})', lambda m: '"checks": ' + json.dumps(json.loads(m[1])),
                  json.dumps(t, indent=1, ensure_ascii=False)) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] in ("bump", "same") and argv[1].strip():
        state(argv[1].strip(), argv[0] == "bump")
        print(output_versions.version(STEP))
        return 0
    base = argv[1] if len(argv) == 2 and argv[0] == "--base" else None
    if argv and not base:
        print(__doc__, file=sys.stderr)
        return 2
    m = moved()
    print(f"{output_versions.version(STEP)}: " + (f"moved in {', '.join(m)}: `bump` or `same`" if m else "its code stands"))
    if m and base:
        print("\n".join(told(m, base)))
    return 1 if m else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
