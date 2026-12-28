"""Which code of the far landscape has been run green on the small test world, and the raw-file readers its tools share.

    python -m tools.newworld.world.lodkeys [--esm <the small world's file>]
        -> {"proof": {"terrain": k, "texgen": k, "dyndolod": k, "edit": k}, "small": {"terrain": k, ...}}

Nothing here decides that a part of the far landscape is made again: once made it is used as made, and only an edit
changes it (tools/newworld/world/farland.py).

"proof" is each step's code: the scripts that drive it, its settings, its tools and what writes its plan (PROOF).
`lod.sh selftest` and `lod.sh trial` record on the machine what they ran green on the small world, and the first make
and an edit of the real far landscape refuse to run code that is not recorded there.
"small" is the mark of the small world's own throw-away runs: its step's code over the small world file (--esm).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SETTINGS = REPO / "infra/gpu-box/lod-settings.json"
TOOLS = REPO / "infra/gpu-box/lod-tools.json"
LEAVES = REPO / "newworld/sources/flora/recolour.json"
COMPRESSED = 0x00040000
# References no far form is made from: Skyrim.esm's marker bases (COCMarkerHeading 000032, MapMarker 000010; Skyrim.esm is
# every plugin's first master).
MARKER_BASES = {0x00000032, 0x00000010}


def _subs(body: bytes):
    o, big = 0, None
    while o + 6 <= len(body):
        sig, ln = body[o:o + 4], struct.unpack_from("<H", body, o + 4)[0]
        if sig == b"XXXX":  # the next subrecord's true size
            big = struct.unpack_from("<I", body, o + 6)[0]
            o += 6 + ln
            continue
        if big is not None:
            ln, big = big, None
        yield sig, body[o + 6:o + 6 + ln]
        o += 6 + ln


def _sha(*parts) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update((p if isinstance(p, bytes) else json.dumps(p, sort_keys=True).encode()) + b"\0")
    return h.hexdigest()[:16]


# What each step's code is: the files whose change must be run on the small world before a full run (repo paths).
DRIVERS = ("infra/gpu-box/lod.sh", "infra/gpu-box/lod.ps1", "infra/gpu-box/pscheck.ps1", "tools/newworld/world/lodkeys.py")
PLAN = ("tools/newworld/world/lodplan.py", "tools/newworld/world/lod_models.json", "tools/ArgoniaPlugin/NewWorldMap.cs")
PROOF = {"terrain": (*DRIVERS, "tools/newworld/world/mapdata.py"),
         "texgen": (*DRIVERS, *PLAN),
         "dyndolod": (*DRIVERS, *PLAN, "tools/newworld/world/lodmodels.py", "tools/newworld/world/squares.py", "tools/newworld/niflod/niflod.cpp"),
         "edit": (*DRIVERS, "tools/newworld/world/farland.py", "tools/newworld/world/maptrees.py", "tools/newworld/niflod/niflod.cpp")}


def proof_keys(settings: dict | None = None, tools: dict | None = None, repo: Path = REPO) -> dict:
    settings = settings or json.loads(SETTINGS.read_text())
    tools = tools or {m["id"]: m["sha256"] for m in json.loads(TOOLS.read_text())["mods"]}
    grass = [settings["grass"], tools["fasterngio"]] if settings.get("grass", {}).get("on") else []
    # TexGen's grass billboards are of the grass models, whatever the density or the cache's cells: it reads grass.on alone
    tex_grass = [{"on": True}] if grass else []
    own = {"terrain": [tools["xlodgen"]], "texgen": [tools["dyndolod"], tools["dyndolod-resources"], *tex_grass],
           "dyndolod": [tools["dyndolod"], tools["dyndolod-resources"], *grass],
           "edit": [tools["xlodgen"], tools["dyndolod"], tools["dyndolod-resources"], *grass]}
    return {step: _sha("proof", step, [hashlib.sha256((repo / f).read_bytes()).hexdigest() for f in files],
                       settings if step == "edit" else settings[step], own[step]) for step, files in PROOF.items()}


def small_keys(esm: Path, proof: dict, preset: str = "") -> dict:
    sha = hashlib.sha256(esm.read_bytes()).hexdigest()
    return {k: _sha("small", k, v, sha, preset) for k, v in proof.items()}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--esm", default="", help="the small world's file")
    ap.add_argument("--preset", default="", help="DynDOLOD's preset")
    a = ap.parse_args(argv)
    proof = proof_keys()
    print(json.dumps({"proof": proof, **({"small": small_keys(Path(a.esm), proof, a.preset)} if a.esm else {})}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
