"""The woven Argonian trade disc as place-dressing hangs it: a short held beam out from the wall or post (King of the
Murkmire's stockadewoodbeamshort01 at 0.6 scale, 1.2 m), two painted discs (Mud Mother Grove's WallHanging01) back to back, its
back being bare, hung edge-on to the wall under its outer end, tied by two short lengths of the game's hanging rope, and Mud Mother Grove's bone chimes under its inner end, as the lore puts chimes at
every threshold. One GLB in the hanging's own frame: wall at z = 0, beam out along +z, the disc's face across x, ground
at y = 0 for a beam at `height`. Its numbers are what place-dressing places (docs/research/new-art/signs-how-skyrim-does-it.md).
usage: hang.py DISC.glb OUT.glb [disc_m=0.8] [height=2.9]   (DISC.glb: the painted disc from picture.py, scale 1)"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.newart.held import held

MODS = Path.home() / ".argonia/stack/MO2/mods"
BEAM = MODS / "king-of-the-murkmire/meshes/argonia/stockades/stockadewoodbeamshort01.nif"
ROPE = "meshes/dungeons/mines/scaffolding/minescaffoldfreerope01.nif"   # vanilla hanging rope, 0.89 m, cut to two short ties
TIE = 0.12                                                                  # the ties' drop from beam to disc, m
CHIME = MODS / "mud-mother-grove/Meshes/GV_Meshes/ArgonianNest/ArgonianBoneChime01.nif"


def R(axis, deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), axis)


def hang(disc_glb: str, out: str, disc_m: float = 0.8, height: float = 2.9) -> dict:
    tmp = Path(out).with_suffix(""); tmp.mkdir(exist_ok=True)
    held(str(BEAM), str(tmp / "beam.glb"), 1024); held(str(CHIME), str(tmp / "chime.glb"), 1024); held(ROPE, str(tmp / "rope.glb"), 512)
    scene = trimesh.Scene(); parts = {}
    beam = trimesh.load(tmp / "beam.glb"); beam.apply_scale(0.6); bb = beam.bounds      # long axis already along z
    beam.apply_translation([-(bb[0][0] + bb[1][0]) / 2, height - bb[0][1], -bb[0][2]])
    bl = beam.bounds
    disc = trimesh.load(disc_glb); e = disc.extents
    disc.apply_scale(disc_m / max(e)); disc.apply_transform(R([0, 0, 1], -90)); disc.apply_transform(R([1, 0, 0], 90))   # thin axis to x (face across the street), picture upright
    db = disc.bounds; zc = bl[1][2] - disc_m / 2 - 0.02
    disc.apply_translation([-db[0][0], bl[0][1] - TIE - db[1][1], zc - (db[0][2] + db[1][2]) / 2])
    back = disc.copy(); back.apply_transform(R([0, 1, 0], 180)); bb2 = back.bounds        # the disc's back is bare: a second disc back to back
    back.apply_translation([0, 0, zc - (bb2[0][2] + bb2[1][2]) / 2])
    chime = trimesh.load(tmp / "chime.glb"); chime.apply_scale(0.15); chime.apply_transform(R([0, 1, 0], 90)); cb = chime.bounds
    chime.apply_translation([-(cb[0][0] + cb[1][0]) / 2, bl[0][1] - cb[1][1], 0.05 - cb[0][2]])
    ties = []
    for dz in (-0.22, 0.22):                                  # two ties, as Skyrim's two rings, from the beam to the disc's frame
        r = trimesh.load(tmp / "rope.glb"); r.apply_scale((TIE + 0.08) / r.extents[1]); rb = r.bounds
        r.apply_translation([-(rb[0][0] + rb[1][0]) / 2, bl[0][1] - TIE - 0.05 - rb[0][1], zc + dz - (rb[0][2] + rb[1][2]) / 2]); ties.append(r)
    for n, g in (("beam", beam), ("disc", disc), ("disc_back", back), ("chime", chime), ("tie_a", ties[0]), ("tie_b", ties[1])):
        for i, m in enumerate(g.dump() if isinstance(g, trimesh.Scene) else [g]):
            scene.add_geometry(m, node_name=f"{n}{i}")
        parts[n] = [[round(float(v), 3) for v in g.bounds[0]], [round(float(v), 3) for v in g.bounds[1]]]
    scene.export(out)
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir()
    return {"disc_scale": round(disc_m / 0.474, 2), "beam_scale": 0.6, "chime_scale": 0.15, "tie_drop_m": TIE, "beam_height_m": height, "bounds": parts}


if __name__ == "__main__":
    a = sys.argv
    print(json.dumps(hang(a[1], a[2], float(a[3]) if len(a) > 3 else 0.8, float(a[4]) if len(a) > 4 else 2.9)))
