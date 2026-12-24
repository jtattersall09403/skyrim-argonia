"""The still bodies of our places. Skyrim keeps its set corpses as containers with a still model (Skyrim.esm TreasBurntCorpse01,
DesecratedImperial); ours are the same, of held worn models. Poses are in game units on the skeleton's own axes: the body looks
along y, its back to y 0, the floor at z 0."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import make, pose
from . import bones as skeleton

CHAR = "meshes\\actors\\character\\character assets\\"
SKIN = "textures\\actors\\character\\"
COM = "NPC COM [COM ]"


def _limb(side: str, up: str, down: str) -> tuple[str, str]:
    code = {"UpperArm": "Uar", "Forearm": "Lar", "Hand": "Hnd", "Thigh": "Thg", "Calf": "Clf", "Foot": "ft ", "Toe0": "Toe"}
    return tuple(f"NPC {side} {n} [{side}{code[n]}]" for n in (up, down))


def sitting_arms_in_wall(rest: dict, sockets=((-13.0, 0.0, 31.5), (13.0, 0.0, 31.5))) -> dict:
    """Sat on the floor with the back to a wall, one leg out and one knee up, the head fallen forward, the tail along the wall,
    and each arm going straight into the wall at its socket, in it from the elbow."""
    turns = {COM: ((1, 0, 0), 10), "NPC Spine2 [Spn2]": ((-1, 0, 0), 14), "NPC Neck [Neck]": ((-1, .25, 0), 34),
             "NPC Head [Head]": ((-1, .3, .1), 22)}
    aims = {_limb("L", "Thigh", "Calf"): (-.26, .96, 0), _limb("L", "Calf", "Foot"): (-.12, .98, -.09),
            _limb("R", "Thigh", "Calf"): (.34, .72, .6), _limb("R", "Calf", "Foot"): (.1, .42, -.9),
            _limb("R", "Foot", "Toe0"): (.25, .93, -.3), ("TailBone01", "TailBone02"): (.8, .25, -.5),
            ("TailBone02", "TailBone03"): (.9, .3, -.12), ("TailBone04", "TailBone05"): (.85, .5, 0),
            ("TailBone06", "TailBone07"): (.6, .8, 0)}
    sat = pose(rest, COM, (0, 14, 10.5), turns, aims)
    for side, socket in zip("LR", sockets):
        arm = _limb(side, "UpperArm", "Forearm")
        way = [s - v for s, v in zip(socket, sat[arm[0]][:, 3])]
        aims[arm] = aims[_limb(side, "Forearm", "Hand")] = way
    return pose(rest, COM, (0, 14, 10.5), turns, aims)


BODIES = {
    "DeadArgonianAgainstWall": {
        "about": "a dead Argonian man in a poor brown tunic and worn boots, sat against a wall that has his arms to the elbow",
        "name": "Dead Man", "copy": "Skyrim.esm:042745", "donor": "meshes\\clutter\\burntcorpses\\corpse01.nif", "solid": (0, 17, 0),
        "skeleton": CHAR + "skeletonbeast.nif", "pose": sitting_arms_in_wall,
        "worn": ["meshes\\clothes\\saxhleelclothes\\m\\tunicshort_1.nif", "meshes\\clothes\\beggarclothes\\bootsm_1.nif",
                 CHAR + "malehandsargonian_1.nif", CHAR + "maletailargonian.nif",
                 "meshes\\actors\\character\\facegendata\\facegeom\\skyrim.esm\\00103512.nif"],     # WEThiefArgonianM's face
        # the race's skin for the body's stand-in map, and the brown the tunic's record (SaxhleelTunicShortBrown) puts on it
        "skins": {SKIN + "male\\malebody_1.dds": SKIN + "argonianmale\\argonianmalebody.dds",
                  "textures\\clothes\\monk\\vaerminavariantrobes.dds": "textures\\clothes\\monk\\robes_color2.dds"}},
}


def main() -> int:
    from tools.navmesh.nif_bounds import bounds
    from tools.places import kit_intake
    from tools.places.assets.resolve import default, remade
    held = default()
    dest = kit_intake.DERIVED / "argonia-bodies" / "meshes" / "Argonia" / "Bodies"
    dest.mkdir(parents=True, exist_ok=True)
    bases = {}
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)

        def got(path: str) -> Path:
            raw = held.read(path)
            if raw is None:
                raise SystemExit(f"{path} is in no archive or mod we hold")
            f = tmp / path.rsplit("\\", 1)[1]
            f.write_bytes(raw)
            return f
        for name, b in BODIES.items():
            at = b["pose"](skeleton(got(b["skeleton"])))
            n = make(at, got(b["donor"]), [got(w) for w in b["worn"]], dest / f"{name}.nif", b["skins"], b["solid"])
            box = bounds((dest / f"{name}.nif").read_bytes())
            bases[name] = {"sig": "CONT", "copy": b["copy"], "name": b["name"], "model": f"Argonia\\Bodies\\{name}.nif",
                           "obnd": [*(int(v // 1) for v in box["lo"]), *(int(-(-v // 1)) for v in box["hi"])]}
            print(name, n, bases[name]["obnd"])
        remade(kit_intake.DERIVED)
        (tmp / "bases.json").write_text(json.dumps(bases))
        kit_intake.statics(tmp, "bodies", bases_file=tmp / "bases.json")
    return 0
