"""The files of tools/ArgoniaPlugin that Argonia.esp's build (plugin.sh build: Spriggit, then `fixup` and `seq`) can
reach, one path a line: every file not C# (the script, the project, the json the tool reads) and the C# files whose
types `fixup` and `seq` name, followed type by type. Argonia.esp's key reads these and no other C# file, so a change
to a quest-only file (a file none of these types reaches) leaves Argonia.esp as it is (#131: 35 of 223 commits to
tools/ArgoniaPlugin from 1 to 19 Dec touched only such files).

    python3 tooling/argonia_seed_files.py            the paths, sorted
    python3 tooling/argonia_seed_files.py --entry NewWorldBorders.cs    the files that command reaches
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "ArgoniaPlugin"
ENTRY = ("Fixup.cs", "Seq.cs")   # what plugin.sh build runs; Program.cs, which dispatches them, is keyed but not followed
DISPATCH = "Program.cs"
TYPE = re.compile(r"\b(?:class|record|struct|enum|interface)\s+([A-Z]\w*)")
HIDDEN = re.compile(r"\(\s*this\s|\busing\s+static\b|\bpartial\s|ModuleInitializer|\bglobal\s+using\b")
NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|@?"(?:\\.|[^"\\])*"', re.S)


def reached(tool: Path = TOOL, entry: tuple = ENTRY) -> list[str]:
    srcs = {f.name: f.read_text(encoding="utf-8") for f in tool.glob("*.cs")}
    where: dict[str, set[str]] = {}
    for n, s in srcs.items():
        for m in TYPE.finditer(s):
            where.setdefault(m.group(1), set()).add(n)
    code = {n: NOISE.sub("", s) for n, s in srcs.items()}
    names = re.compile(r"\b(" + "|".join(map(re.escape, sorted(where))) + r")\b") if where else None
    todo, seen = [e for e in entry if e in srcs], set()
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        for t in set(names.findall(code[f])) if names else ():
            todo += where[t]
    # a type can be reached without its name (an extension method, a partial type, a static using, a module
    # initialiser): where an unreached file holds one, the closure cannot be trusted and every file is keyed
    if any(HIDDEN.search(code[n]) for n in srcs if n not in seen):
        seen = set(srcs)
    other = [f.name for f in tool.iterdir() if f.is_file() and f.suffix != ".cs"]
    return sorted(str((tool / n).relative_to(ROOT)) for n in seen | set(other) | {DISPATCH})


if __name__ == "__main__":
    # `--entry A.cs[,B.cs]`: the files another command of the tool reaches (the deploy's borders check: NewWorldBorders.cs)
    ent = tuple(sys.argv[sys.argv.index("--entry") + 1].split(",")) if "--entry" in sys.argv else ENTRY
    sys.stdout.write("".join(p + "\n" for p in reached(entry=ent)))
