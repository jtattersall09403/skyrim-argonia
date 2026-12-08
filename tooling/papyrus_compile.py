#!/usr/bin/env python3
"""Compile every Papyrus script of ours on the build machine, so a script mistake is found before the final build.

    tooling/papyrus_compile.py build          make the compiler (Caprica, MIT, with our Linux patch) under ~/.argonia/tools/caprica
    tooling/papyrus_compile.py check [DIR..]  compile every .psc under papyrus/ (or the given folders) against the game's
                                              script sources; exit 1 with file (line, column): the error on any mistake

The compiler is Orvid/Caprica at the commit pinned below, built with clang after `tooling/caprica-linux.patch` (the
Windows-only calls replaced by the standard library and POSIX; nothing else changed). The game's script sources are the
Creation Kit's `Scripts.zip`, copied once from the play machine and unpacked under ~/.argonia/ref/vanilla-scripts (a game
file: never committed). The Creation Kit's own compiler on the play machine (infra/gpu-box/records_jobs.sh papyrus)
stays the one that makes the shipped .pex; this check is the early one. Output goes to a throwaway folder and every
script must leave a compiled file there, since a compiler can report success and write nothing.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("HOME", "/home/ubuntu"))
TOOLS = HOME / ".argonia" / "tools" / "caprica"
SRC, BUILD = TOOLS / "src", TOOLS / "build-clang"
EXE = BUILD / "Caprica" / "Caprica"
SOURCES = HOME / ".argonia" / "ref" / "vanilla-scripts" / "Source" / "Scripts"
FLAGS = SOURCES / "TESV_Papyrus_Flags.flg"
# SKSE's own script sources (the staged mod's), imported before the game's: our scripts call SKSE's Papyrus functions
SKSE = HOME / ".argonia" / "stack" / "MO2" / "mods" / "skse" / "Scripts" / "Source"
# SkyUI's and MCM Helper's script headers (MCM Helper's public sources, MIT: github Exit-9B/MCM-Helper scripts/public, and
# its SKI_PlayerLoadGameAlias), for ARG_Settings (an MCM menu); fetched once by `build`, never committed
MCM = HOME / ".argonia" / "ref" / "mcm-sources"
MCM_URL = "https://raw.githubusercontent.com/Exit-9B/MCM-Helper/main/scripts/"
MCM_FILES = ("public/MCM.psc", "public/MCM_ConfigBase.psc", "public/SKI_ConfigBase.psc", "public/SKI_QuestBase.psc",
             "private/SKI_PlayerLoadGameAlias.psc")
PIN = "e4dee0860914d75e770d3f9ab374f7aba474b701"
PATCH = REPO / "tooling" / "caprica-linux.patch"
CXXFLAGS = "-fms-extensions -fpermissive -w -msse4.2"


def ready() -> str:
    """Empty when the compiler and the sources are in place, else what is missing and how to get it."""
    if not EXE.exists():
        return f"the compiler is not built: run tooling/papyrus_compile.py build ({EXE})"
    if not FLAGS.exists():
        return (f"the game's script sources are missing ({SOURCES}): copy the Creation Kit's Scripts.zip from the play "
                f"machine to ~/.argonia/ref/vanilla-scripts/ and unpack it there")
    if any(not (MCM / Path(f).name).exists() for f in MCM_FILES):
        return f"SkyUI's and MCM Helper's script headers are missing ({MCM}): run tooling/papyrus_compile.py build"
    return ""


def headers() -> None:
    """SkyUI's and MCM Helper's headers under MCM, fetched once."""
    MCM.mkdir(parents=True, exist_ok=True)
    for f in MCM_FILES:
        if not (MCM / Path(f).name).exists():
            subprocess.run(["curl", "-sfL", "-o", str(MCM / Path(f).name), MCM_URL + f], check=True)


def build() -> int:
    headers()
    TOOLS.mkdir(parents=True, exist_ok=True)
    if not SRC.exists():
        subprocess.run(["git", "clone", "-q", "https://github.com/Orvid/Caprica.git", str(SRC)], check=True)
    subprocess.run(["git", "-C", str(SRC), "checkout", "-q", "-f", PIN], check=True)
    subprocess.run(["git", "-C", str(SRC), "apply", str(PATCH)], check=True)
    BUILD.mkdir(exist_ok=True)
    env = dict(os.environ, CXX="clang++")
    subprocess.run(["cmake", str(SRC), "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_CXX_FLAGS={CXXFLAGS}"],
                   cwd=BUILD, env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["make", f"-j{os.cpu_count() or 2}"], cwd=BUILD, check=True, stdout=subprocess.DEVNULL)
    print(f"built {EXE}")
    return 0


def compile_dirs(dirs: list[Path]) -> tuple[int, str]:
    """(0, summary) when every script compiled; (1, the compiler's errors) otherwise."""
    why = ready()
    if why:
        return 2, why
    # a script of our SKSE plugin's functions (global native, as SKSE's own) is read as an import, never compiled here:
    # Caprica requires a Native flag the Skyrim compiler does not have; the Creation Kit compiles it on the play machine
    natives = {p for d in dirs for p in d.rglob("*.psc") if is_native_api(p)}
    scripts = sorted(p for d in dirs for p in d.rglob("*.psc") if p not in natives)
    if not scripts:
        return 0, "no scripts"
    out = Path(tempfile.mkdtemp(prefix="papyrus-check-"))
    try:
        imports = ";".join([*map(str, dirs), *([str(SKSE)] if SKSE.is_dir() else []), *([str(MCM)] if MCM.is_dir() else []),
                            str(SOURCES)])
        r = subprocess.run([str(EXE), "-g", "skyrim", "-f", str(FLAGS), "-i", imports, "-o", str(out), "-q",
                            "--ignorecwd", *map(str, scripts)], capture_output=True, text=True, cwd=out)
        text = (r.stdout + r.stderr).strip()
        missing = [p.stem for p in scripts if not (out / f"{p.stem}.pex").exists()]
        errors = [ln for ln in text.splitlines() if "Error" in ln]
        if r.returncode or errors or missing:
            lines = errors or ([text] if text else [])
            if missing:
                lines.append("no compiled file for: " + ", ".join(missing))
            return 1, "\n".join(lines)
        return 0, f"{len(scripts)} scripts compiled"
    finally:
        shutil.rmtree(out, ignore_errors=True)


def is_native_api(p: Path) -> bool:
    """A script that only declares an SKSE plugin's global native functions (ArgoniaNaming.psc)."""
    code = [ln.split(";")[0].strip() for ln in p.read_text(encoding="utf-8", errors="replace").splitlines()]
    funcs = [ln for ln in code if ln.lower().startswith("function ") or " function " in f" {ln.lower()} "]
    return bool(funcs) and all(ln.lower().endswith("global native") for ln in funcs)


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "check"
    if cmd == "build":
        return build()
    if cmd != "check":
        print(__doc__)
        return 2
    dirs = [Path(a).resolve() for a in argv[1:]] or [REPO / "papyrus"]
    rc, msg = compile_dirs(dirs)
    print(msg, file=sys.stderr if rc else sys.stdout)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
