"""The woven Argonian trade disc as place-interiors hangs it: a short held beam out from the wall or post (King of the
Murkmire's stockadewoodbeamshort01 at 0.6 scale, 1.2 m), two painted discs (Mud Mother Grove's WallHanging01) back to back, its
back being bare, hung edge-on to the wall under its outer end, tied by two short lengths of the game's hanging rope, and Mud Mother Grove's bone chimes under its inner end, as the lore puts chimes at
every threshold. One GLB in the hanging's own frame: wall at z = 0, beam out along +z, the disc's face across x, ground
at y = 0 for a beam at `height`. Its numbers are what place-interiors places (docs/research/new-art/signs-how-skyrim-does-it.md).
The beam's inner end is let into the post or wall it hangs from, never stood off it: `seat` measures the post's real
surface where the beam's end face (the beam's own vertices, not its box) meets it, by rays along the beam's line, and
gives the hanging's origin so every point of that end face reaches the surface and goes SET_IN beyond it.
usage: hang.py DISC.glb OUT.glb [disc_m=0.8] [height=2.9]   (DISC.glb: the painted disc from picture.py, scale 1)
       hang.py banner BANNER.glb OUT.glb [length_m=1.5] [height=3.3]   (a trade banner as a blade sign, face_on model)
       hang.py seat POST.glb X Z [facing_deg=0] [height=2.9]  (the origin and turn for a post at about X, Z, the beam
                                                              out along facing_deg, turned from +z about y)"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.newart.held import held

MODS = Path.home() / ".argonia/stack/MO2/mods"
BEAM = MODS / "king-of-the-murkmire/meshes/argonia/stockades/stockadewoodbeamshort01.nif"
ROPE = "meshes/dungeons/mines/scaffolding/minescaffoldfreerope01.nif"   # vanilla hanging rope, 0.89 m, cut to two short ties
SET_IN = 0.03                                                               # the beam end let into the post beyond its deepest surface point, m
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


def end_face(height: float = 2.9) -> np.ndarray:
    """The beam's inner end face as it stands in the hanging's frame: its own vertices within 4 cm of the end."""
    tmp = Path.home() / ".argonia/scratch/hang-beam.glb"; tmp.parent.mkdir(parents=True, exist_ok=True)
    if not tmp.exists(): held(str(BEAM), str(tmp), 256)
    beam = trimesh.load(tmp, force="mesh"); beam.apply_scale(0.6); bb = beam.bounds
    beam.apply_translation([-(bb[0][0] + bb[1][0]) / 2, height - bb[0][1], -bb[0][2]])
    v = beam.vertices; return v[v[:, 2] < 0.04]


def seat(post_glb: str, x: float, z: float, facing: float = 0.0, height: float = 2.9) -> dict:
    """Where to put the hanging (its frame from hang()) so its beam is let into the post at about (x, z): rays from
    outside along the beam's line through each point of the beam's end face onto the post's triangles; the origin goes
    to the deepest hit less SET_IN, so the whole end is buried in the post and none of it stands clear."""
    post = trimesh.load(post_glb, force="mesh"); f = end_face(height)
    a = np.radians(facing); out = np.array([np.sin(a), 0, np.cos(a)]); side = np.array([np.cos(a), 0, -np.sin(a)])
    origins = np.array([[x, 0, z]]) + f[:, :1] * side + f[:, 1:2] * np.array([0, 1, 0]) + 3.0 * out
    locs, idx, _ = post.ray.intersects_location(origins, np.repeat(-out[None], len(origins), 0), multiple_hits=False)
    if len(set(idx)) < len(origins): raise SystemExit(f"{len(origins) - len(set(idx))} of the beam end's points miss the post: move x, z")
    depth = (locs - np.array([x, 0, z])) @ out                      # each hit's distance out from (x, z) along the beam
    o = np.array([x, 0, z]) + (depth.min() - SET_IN) * out
    return {"pos": [round(float(o[0]), 3), 0.0, round(float(o[2]), 3)], "rot": [0, round(facing, 1), 0],
            "surface_m": [round(float(depth.min()), 3), round(float(depth.max()), 3)], "set_in_m": SET_IN,
            "end_points": len(f)}


def hang_banner(banner_glb: str, out: str, length_m: float = 1.5, height: float = 3.3) -> dict:
    """A trade banner hung as a blade sign from the same beam as the disc: a rod (the beam's own log, thin) across the
    banner's top edge under the beam's outer end, tied up to the beam by two ropes, the banner face across the street.
    banner_glb is the banner model faced on (distances.face_on), length_m its hanging length."""
    tmp = Path(out).with_suffix(""); tmp.mkdir(exist_ok=True)
    held(str(BEAM), str(tmp / "beam.glb"), 1024); held(ROPE, str(tmp / "rope.glb"), 512)
    scene = trimesh.Scene(); parts = {}
    beam = trimesh.load(tmp / "beam.glb"); beam.apply_scale(0.6); bb = beam.bounds
    beam.apply_translation([-(bb[0][0] + bb[1][0]) / 2, height - bb[0][1], -bb[0][2]]); bl = beam.bounds
    ban = trimesh.load(banner_glb); ban.apply_scale(length_m / ban.extents[1]); ban.apply_transform(R([0, 1, 0], 90))   # face across x
    w = ban.extents[2]; zc = bl[1][2] - w / 2 - 0.08; rod_y = bl[0][1] - TIE - 0.02
    nb = ban.bounds; ban.apply_translation([-(nb[0][0] + nb[1][0]) / 2, rod_y + 0.04 - nb[1][1], zc - (nb[0][2] + nb[1][2]) / 2])
    rod = trimesh.load(tmp / "beam.glb"); rb0 = rod.bounds; ln = rb0[1][2] - rb0[0][2]
    rod.apply_transform(np.diag([0.22, 0.22, (w + 0.16) / ln, 1])); rb = rod.bounds          # the log made a rod, along z, the banner's width and a hand more
    rod.apply_translation([-(rb[0][0] + rb[1][0]) / 2, rod_y - (rb[0][1] + rb[1][1]) / 2, zc - (rb[0][2] + rb[1][2]) / 2])
    ties = []
    for dz in (-w / 2 + 0.05, w / 2 - 0.05):
        r = trimesh.load(tmp / "rope.glb"); r.apply_scale((TIE + 0.06) / r.extents[1]); q = r.bounds
        r.apply_translation([-(q[0][0] + q[1][0]) / 2, rod_y - 0.02 - q[0][1], zc + dz - (q[0][2] + q[1][2]) / 2]); ties.append(r)
    for n, g in (("beam", beam), ("rod", rod), ("banner", ban), ("tie_a", ties[0]), ("tie_b", ties[1])):
        for i, m in enumerate(g.dump() if isinstance(g, trimesh.Scene) else [g]):
            scene.add_geometry(m, node_name=f"{n}{i}")
        parts[n] = [[round(float(v), 3) for v in g.bounds[0]], [round(float(v), 3) for v in g.bounds[1]]]
    scene.export(out)
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir()
    return {"banner_length_m": length_m, "beam_height_m": height, "bounds": parts}


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "banner":
        print(json.dumps(hang_banner(a[2], a[3], float(a[4]) if len(a) > 4 else 1.5, float(a[5]) if len(a) > 5 else 3.3))); sys.exit()
    if a[1] == "seat":
        print(json.dumps(seat(a[2], float(a[3]), float(a[4]), float(a[5]) if len(a) > 5 else 0.0, float(a[6]) if len(a) > 6 else 2.9))); sys.exit()
    print(json.dumps(hang(a[1], a[2], float(a[3]) if len(a) > 3 else 0.8, float(a[4]) if len(a) > 4 else 2.9)))
