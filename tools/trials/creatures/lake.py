"""The lake's trials: how far off each of Lake Ulaish's beasts notices a swimmer, and which of them fight each other.

    python3 tools/trials/creatures/lake.py <out folder>     ARGT_Lake.esp and Scripts/*.pex

Each trial is a quest that's started by hand (startquest), puts the world's own D4 creatures in the water round the player, and
writes what they do in the Papyrus log."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
W = "ArgoniaNewWorld.esm:"
KINDS = {"small-crocodile": W + "020591", "bull-crocodile": W + "020593", "leviathan": W + "0207B9", "giant-leech": W + "020026",
         "slaughterfish": W + "020A04"}
LEVI_FACTION = "King of the Murkmire.esp:000932"
FAR = [45, 35, 30, 25, 20, 17, 13, 9]


def quests() -> list[dict]:
    def p(name, type_, value):
        return {"name": name, "type": type_, "value": value}
    out = []
    for i, (tag, kind, deep) in enumerate((("leviathan-still", "leviathan", -350.0), ("bull-still", "bull-crocodile", -350.0),
                                           ("small-still", "small-crocodile", -350.0), ("leviathan-swim", "leviathan", -350.0),
                                           ("bull-swim", "bull-crocodile", -350.0), ("leviathan-deep", "leviathan", -900.0),
                                           ("bull-deep", "bull-crocodile", -900.0))):
        out.append({"id": f"{0x800 + i:X}", "edid": "ARGT_" + "".join(x.title() for x in tag.split("-")), "script": "ARGT_Notice",
                    "props": [p("Kind", "object", KINDS[kind]), p("Tag", "string", tag), p("Metres", "floats", FAR), p("Deep", "float", deep),
                              p("Seconds", "float", 20.0)]})
    names = list(KINDS)
    pairs = [("leviathan", "bull-crocodile"), ("leviathan", "slaughterfish"), ("leviathan", "leviathan"), ("bull-crocodile", "small-crocodile"),
             ("bull-crocodile", "slaughterfish"), ("bull-crocodile", "giant-leech"), ("leviathan", "giant-leech")]
    out.append({"id": "810", "edid": "ARGT_Feud", "script": "ARGT_Feud", "props": [
        p("Kinds", "objects", list(KINDS.values())), p("Tags", "strings", names), p("PairA", "ints", [names.index(a) for a, _ in pairs]),
        p("PairB", "ints", [names.index(b) for _, b in pairs]), p("TakenOff", "object", LEVI_FACTION),
        p("TakenOffFrom", "int", names.index("leviathan")), p("Seconds", "float", 40.0)]})
    return out


def plugin(name: str, rows: list[dict], out: Path, scripts: Path = HERE / "papyrus") -> None:
    from tooling import papyrus_compile as C
    home = Path.home()
    out.mkdir(parents=True, exist_ok=True)
    (out / "Scripts").mkdir(exist_ok=True)
    src = out / "quests.json"
    src.write_text(json.dumps(rows, indent=1))
    build = home / ".argonia/scratch/creatures/trial-plugin"
    env = dict(os.environ, DOTNET_ROOT=str(home / ".dotnet"))
    subprocess.run([str(home / ".dotnet/dotnet"), "build", "-v", "q", "-o", str(build / "bin"), f"-p:BaseIntermediateOutputPath={build}/obj/",
                    str(HERE / "plugin/Trial.csproj")], check=True, env=env)
    subprocess.run([str(home / ".dotnet/dotnet"), str(build / "bin/Trial.dll"), str(src), str(out / name), "Skyrim.esm", "Update.esm", "Dawnguard.esm",
                    "HearthFires.esm", "Dragonborn.esm", "King of the Murkmire.esp", "ArgoniaNewWorld.esm"], check=True, env=env)
    src.unlink()
    for s in sorted({r["script"] for r in rows}):
        subprocess.run([str(C.EXE), "-g", "skyrim", "-f", str(C.FLAGS), "-i", ";".join(map(str, (scripts, C.SKSE, C.SOURCES))), "-o",
                        str(out / "Scripts"), "-q", "--ignorecwd", str(scripts / f"{s}.psc")], check=True, cwd=out)


if __name__ == "__main__":
    plugin("ARGT_Lake.esp", quests(), Path(sys.argv[1]))
