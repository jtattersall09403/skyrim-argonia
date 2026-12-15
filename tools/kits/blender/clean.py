# blender -b -P clean.py -- <kit folder> <piece> <python with pymeshlab>
# The generator's mesh made a kit piece: stray shells under 1% dropped, long side along x, fitted to the piece's grid
# box (or scaled uniformly to its height), base flat at z=0, then the seam-keeping triangle cut (pymeshlab's
# texture-aware quadric collapse) to kit.json's cut_tris, keeping the generator's textures and UVs.
import bpy, bmesh, sys, os, math, json, subprocess, tempfile
import numpy as np
from mathutils import Matrix
K, P, PY = sys.argv[sys.argv.index("--") + 1:][:3]
kit = json.load(open(f"{K}/kit.json")); spec = kit["pieces"][P]; T = int(kit.get("cut_tris", 30000)); D = f"{K}/pieces/{P}"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"{D}/raw.glb")
ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
for o in list(bpy.data.objects):
    if o.type != "MESH": bpy.data.objects.remove(o)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data; n0 = len(me.polygons)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bm.faces.ensure_lookup_table(); seen = set(); isl = []
for f in bm.faces:
    if f.index in seen: continue
    st = [f]; cur = []; seen.add(f.index)
    while st:
        g = st.pop(); cur.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    isl.append(cur)
big = max(len(i) for i in isl); drop = [f for i in isl if len(i) < 0.01 * big for f in i]
bmesh.ops.delete(bm, geom=drop, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(me); bm.free()
co = np.array([v.co for v in me.vertices]); size = co.max(0) - co.min(0)
if "box" in spec and size[1] > size[0]:
    me.transform(Matrix.Rotation(math.pi / 2, 4, "Z")); me.update()
    co = np.array([v.co for v in me.vertices]); size = co.max(0) - co.min(0)
lo, hi = co.min(0), co.max(0)
co = co - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
s = np.array(spec["box"]) / size if "box" in spec else np.array([spec["height"] / size[2]] * 3)
co = co * s; et = 1.0
if spec.get("end_trim"):  # ragged ends stretched past the grid length, then cut square at it (kit.end_trim_scale)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from tools.kits.kit import end_trim_scale
    L = spec["box"][0]; et = end_trim_scale(co[:, 0].tolist(), L); co[:, 0] *= et
nb = int((co[:, 2] < 0.015).sum()); co[co[:, 2] < 0.015, 2] = 0.0
me.vertices.foreach_set("co", co.ravel()); me.update()
if spec.get("end_trim"):
    bm = bmesh.new(); bm.from_mesh(me); L = spec["box"][0]
    for sgn in (1, -1):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(sgn * L / 2, 0, 0), plane_no=(sgn, 0, 0), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)  # close the cut ends
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-12], context="FACES")
    bm.to_mesh(me); bm.free(); me.update()
info = {"raw_tris": n0, "islands": len(isl), "dropped_faces": len(drop), "raw_size": np.round(size, 3).tolist(),
        "scale_xyz": np.round(s, 3).tolist(), "base_verts_flattened": nb, "end_trim": round(float(et), 3) if spec.get("end_trim") else None, "textures": [list(i.size) for i in bpy.data.images]}
tmp = tempfile.mkdtemp(prefix="kitclean-")
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
bpy.ops.wm.obj_export(filepath=f"{tmp}/full.obj", export_selected_objects=True, export_materials=False, export_uv=True,
                      export_normals=False, forward_axis="Y", up_axis="Z")
r = subprocess.run([PY, "-c", "import pymeshlab,sys;ms=pymeshlab.MeshSet();ms.load_new_mesh(sys.argv[1]);"
    "ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=int(sys.argv[3]),qualitythr=0.5,preserveboundary=True,preservenormal=True,planarquadric=True);"
    "ms.save_current_mesh(sys.argv[2],save_textures=False,save_wedge_texcoord=True)", f"{tmp}/full.obj", f"{tmp}/dec.obj", str(T)], capture_output=True, text=True); print("PML", r.returncode, r.stderr[-600:], flush=True); r.check_returncode()
mat = ob.data.materials[0]; bpy.data.objects.remove(ob)
bpy.ops.wm.obj_import(filepath=f"{tmp}/dec.obj", forward_axis="Y", up_axis="Z")
ob = bpy.context.selected_objects[0]; ob.data.materials.clear(); ob.data.materials.append(mat); bpy.ops.object.shade_smooth()
info["tris"] = len(ob.data.polygons); info["size_m"] = [round(d, 3) for d in ob.dimensions]
bpy.ops.export_scene.gltf(filepath=f"{D}/piece.glb", use_selection=True, export_format="GLB", export_image_format="JPEG", export_jpeg_quality=92)
pass
import shutil; shutil.rmtree(tmp, ignore_errors=True)
meta = json.load(open(f"{D}/piece.json")) if os.path.exists(f"{D}/piece.json") else {"piece": P}
meta["clean"] = info; json.dump(meta, open(f"{D}/piece.json", "w"), indent=1)
print("CLEANED", P, json.dumps(info), flush=True)
