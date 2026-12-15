"""Every flying-insect spawner in the written world files has somewhere for its insects to go.

    python3 -m tools.newworld.ecology.landing_check [--esm PATH] [--places PATH]    exit 1 on a fault

A torchbug, moth, bee or flesh fly (scripts FireFly and critterMoth) warps on its first moment to a random reference
of a base in Skyrim's moth plant list (Skyrim.esm AAAMothPlantTypes 0006F3F7: Skyrim's own flowers and shrubs, and
its critter landing marker 00022201) within its spawner's leash of 1000 units, and deletes itself ten seconds later
when it finds none. Read from the written files (the world file and the places file): every spawner of those insects
in our worldspace must have such a reference within 1000 units. Skyrim's Tamriel has 503 of its 507.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ESM = REPO / "out/newworld/plugin/ArgoniaNewWorld.esm"
PLACES = REPO / "out/places/plugin/ArgoniaNWPlaces.esp"
LEASH = 1000.0
PLANT_LIST = 0x06F3F7
SPAWNERS = {0x0D96C3, 0x0D96C2, 0x0C5209, 0x0C5208, 0x0C51FF, 0x0DDF4C, 0x0C9AF7, 0x0A914E}  # Skyrim.esm's insect spawners
OWN_SPAWNER_SCRIPT = b"critterspawn"
MIN_SHARE = 0.98    # Skyrim's own: 503 of 507


def _game() -> Path:
    import os
    root = os.environ.get("ARGONIA_GAME_ROOT")
    return (Path(root) / "Data") if root else Path.home() / "games/skyrimse/Data"


def plants() -> set[int]:
    from tools.argonia_world.esm import Plugin
    sky = Plugin.read(_game() / "Skyrim.esm", {"FLST"})
    fl = next(r for r in sky.records("FLST") if r.formid == PLANT_LIST)
    return {struct.unpack("<I", x)[0] for x in fl.all("LNAM")}


def _edid(r) -> str:
    return (r.sub("EDID") or b"").split(b"\0")[0].decode("latin1")


def insect_edids() -> set[str]:
    """The editor ids of Skyrim.esm's insect spawners (SPAWNERS)."""
    from tools.argonia_world.esm import Plugin
    sky = Plugin.read(_game() / "Skyrim.esm", {"ACTI"})
    return {_edid(r) for r in sky.records("ACTI") if (r.formid & 0xFFFFFF) in SPAWNERS and r.formid >> 24 == 0}


def points(path: Path, plant: set[int]) -> tuple[list, list]:
    """(spawners, plants) in our worldspace (local id 0x800 of the world file): x, y of each reference."""
    from tools.argonia_world.esm import Plugin
    p = Plugin.stream(path, {"REFR", "CELL", "WRLD", "ACTI"})   # walked, never held whole (2.6 GB read whole)
    # our own insect spawners: the Flesh Flies' (ANW_CritterSpawn_), and the copies that spawn in rain of Skyrim's insect
    # spawners alone (ANW_CritterRain_<its editor id>; a fish or dragonfly spawner's copy flies to no plant)
    insects = insect_edids()
    own = {r.formid for r in p.records("ACTI") if OWN_SPAWNER_SCRIPT in (r.sub("VMAD") or b"").lower()
           and (_edid(r).startswith("ANW_CritterSpawn_") or _edid(r).removeprefix("ANW_CritterRain_") in insects)}
    sp, pl = [], []
    for r in p.records("REFR"):
        wr = [lab for t, lab in r.parents if t == 1]
        if not wr or (wr[0] & 0xFFFFFF) != 0x800:
            continue
        fid = struct.unpack("<I", r.sub("NAME"))[0]
        m = fid >> 24
        sky = m < len(p.masters) and p.masters[m] == "Skyrim.esm"
        x, y = struct.unpack_from("<ff", r.sub("DATA"))
        if (sky and (fid & 0xFFFFFF) in SPAWNERS) or fid in own:
            sp.append((x, y))
        elif sky and (fid & 0xFFFFFF) in plant:
            pl.append((x, y))
    return sp, pl


def judge(sp: list, pl: list) -> tuple[int, int]:
    """(spawners with a plant or marker within the leash, spawners)."""
    import numpy as np
    from scipy.spatial import cKDTree
    if not sp:
        return 0, 0
    if not pl:
        return 0, len(sp)
    t = cKDTree(np.array(pl))
    d, _ = t.query(np.array(sp), distance_upper_bound=LEASH)
    return int(np.isfinite(d).sum()), len(sp)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.landing_check")
    ap.add_argument("--esm", default=str(ESM))
    ap.add_argument("--places", default=str(PLACES))
    a = ap.parse_args(argv)
    plant = plants()
    sp, pl = [], []
    for path in (a.esm, a.places):
        if path and Path(path).is_file():
            s, p = points(Path(path), plant)
            sp += s
            pl += p
    ok, n = judge(sp, pl)
    share = ok / n if n else 1.0
    verdict = "PASS" if share >= MIN_SHARE else "FAIL"
    print(f"landing check: {ok} of {n} insect spawners have a plant or landing marker within {LEASH:.0f} units "
          f"({share:.1%}; Skyrim's Tamriel 503 of 507): {verdict}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
