"""python -m tools.kits <step> <kit folder> [args]

  check  <kit>                       brief.json and kit.json hold what every step reads
  plan   <kit>                       the Fal requests still owed (concepts, then meshes), as JSON with submission keys
  take   <kit> <piece> concept|mesh <request id> <url> <cost>
                                     fetch one result into the piece's folder and note it
  clean  <kit> [piece ...]           each piece with a raw mesh and no cut piece (or the named ones): cleaned, fitted, cut
  render <kit> test|house|all        the trial scene, bare and dressed (house: every camera, no piece views), and each piece alone and in wireframe
  page   <kit> [--extra-tab title=<html file>]   the kit's page, tabs from <kit>/page_text.json
  spent  <kit>                       dollars spent on the kit by its request records
Blender and pymeshlab come from KITS_BLENDER and KITS_PY (defaults under ~/.argonia/tools/)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from tools.kits import kit as K

HERE = Path(__file__).resolve().parent
BLENDER = os.environ.get("KITS_BLENDER", os.path.expanduser("~/.argonia/tools/blender/blender"))
PY = os.environ.get("KITS_PY", os.path.expanduser("~/.argonia/tools/kits-venv/bin/python"))


def blender_line(script: str, *args: str) -> list[str]:
    """Blender on one of our scripts, always inside the machine's admission: a render is about a gigabyte."""
    heavy = Path.home() / ".argonia" / "bin" / "heavy"
    return [*([str(heavy)] if heavy.is_file() else []), BLENDER, "-b", "-P", str(HERE / "blender" / script), "--", *args]


def blender(script: str, *args: str) -> int:
    return subprocess.run(blender_line(script, *args)).returncode


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    step, folder, rest = argv[0], argv[1], argv[2:]
    k, brief, kit = K.load(folder)
    if step == "check":
        print("ok", len(kit["pieces"]), "pieces")
    elif step == "plan":
        print(json.dumps(K.plan(k, brief, kit), indent=1))
    elif step == "take":
        piece, which, rid, url, cost = rest
        print(K.take(k, piece, which, rid, url, float(cost)))
    elif step == "clean":
        names = rest or [p for p in kit["pieces"] if K.piece_state(k, p)["raw"] and not K.piece_state(k, p)["piece"]]
        for p in names:
            if blender("clean.py", str(k), p, PY):
                return 1
    elif step == "render":
        return blender("scene.py", str(k), rest[0] if rest else "test")
    elif step == "page":
        from tools.kits import page
        extra = [a.split("=", 1) for a in rest[1:]] if rest[:1] == ["--extra-tab"] else []
        print(page.build(k, brief, kit, extra))
    elif step == "spent":
        print(K.spent(k))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
