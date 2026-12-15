# blender -b -P scene.py -- <kit folder> <test|all> [assets mesh dir]
# The kit's trial: every made piece graded to the brief's stone colour, the owned pieces it mixes with, laid as
# kit.json's trial placements, bare and dressed (moss shader, owned plants), from kit.json's cameras with 1.8 m figures;
# then each piece alone and in wireframe. Renders go to <kit>/trial/renders/, the grade to <kit>/trial/grade.json.
import bpy, sys, math, os, json, random
import numpy as np
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index("--") + 1:]
K = os.path.expanduser(ARGS[0]); STAGE = ARGS[1]
A = os.path.expanduser(ARGS[2] if len(ARGS) > 2 else "~/skyrim-argonia/out/places/assets/mesh")
BRIEF = json.load(open(f"{K}/brief.json")); KIT = json.load(open(f"{K}/kit.json")); TRIAL = KIT["trial"]
OUT = f"{K}/trial/renders"; os.makedirs(OUT, exist_ok=True)
M = KIT["module_m"]; H = M / 2
MADE = [p for p in KIT["pieces"] if os.path.exists(f"{K}/pieces/{p}/piece.glb")]
OWNED = {**BRIEF.get("owned_mix", {}), **BRIEF.get("dress", {})}
def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
    if len(ms) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob

def made(p):
    ob = imp(f"{K}/pieces/{p}/piece.glb")
    ob.name = p; ob.location = (0, 0, -80); ob.hide_render = True; return ob

def owned(n):
    ob = imp(f"{A}/{OWNED[n]}.l0.glb")
    for im in bpy.data.images:
        if "path=" in im.filepath:
            p = im.filepath.split("path=")[1].split("&")[0]
            if p in TEX: im.filepath = TEX[p]; im.reload()
    ob.data.transform(Matrix.Scale(M / 256, 4) @ Matrix.Rotation(math.radians(90), 4, "X")); ob.data.update()
    vs = ob.data.vertices; lo = min(v.co.z for v in vs); cx = sum(v.co.x for v in vs) / len(vs); cy = sum(v.co.y for v in vs) / len(vs)
    if n in BRIEF.get("owned_mix", {}):  # grid pieces snap by bounds centre so tiles meet on the grid
        xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]; cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    for v in vs: v.co.z -= lo; v.co.x -= cx; v.co.y -= cy
    for m in ob.data.materials:
        if m and m.use_nodes:
            nt = m.node_tree
            for l in list(nt.links):
                if l.from_node.type in ("VERTEX_COLOR", "ATTRIBUTE") or "NORMAL_MAP" in (l.to_node.type, l.from_node.type): nt.links.remove(l)
            for nd in nt.nodes:
                if nd.type == "MIX" and nd.data_type == "RGBA" and nd.blend_type == "MULTIPLY": nd.inputs["Factor"].default_value = 0.0
            if hasattr(m, "blend_method"): m.blend_method = "CLIP"
    ob.name = "own_" + n; ob.location = (0, 0, -80); ob.hide_render = True
    print("OWNED", n, [round(d, 2) for d in ob.dimensions]); return ob

def base_image(mat):
    bs = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    l = next((l for l in mat.node_tree.links if l.to_socket == bs.inputs["Base Color"]), None)
    return bs, l

GRADE = {}
TEX = json.load(open(f"{K}/trial/texmap.json")) if os.path.exists(f"{K}/trial/texmap.json") else {}
def grade(objs):
    """one stone: scale each made piece's colour texture to the kit's common mean colour"""
    means = {}
    for o in objs:
        m = o.data.materials[0]; bs, l = base_image(m)
        img = l.from_node.image; px = np.empty(len(img.pixels), dtype=np.float32); img.pixels.foreach_get(px)
        px = px.reshape(-1, 4)[::97, :3]; means[o.name] = px.mean(0)
    target = np.array(BRIEF["grade_target_rgb"]) / 255.0
    for o in objs:
        m = o.data.materials[0]; nt = m.node_tree; bs, l = base_image(m)
        g = (target / means[o.name]) ** 2.2  # the texture's bytes are sRGB; the shader multiplies in linear light
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
        nt.links.new(l.from_socket, mix.inputs[6]); mix.inputs[7].default_value = (*g, 1); nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
        GRADE[o.name] = {"mean_rgb": np.round(means[o.name] * 255).astype(int).tolist(), "gain": np.round(g, 3).tolist()}
    GRADE["target_rgb"] = np.round(target * 255).astype(int).tolist()

def world(sc):
    sc.render.engine = "CYCLES"; sc.cycles.samples = 12 if STAGE == "test" else 40; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 800; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = TRIAL.get("light", {}).get("exposure", 0.0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(TRIAL.get("light", {}).get("sun_elevation", 42)); sky.sun_rotation = math.radians(TRIAL.get("light", {}).get("sun_rotation", 215))
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0]); w.node_tree.nodes["Background"].inputs[1].default_value = TRIAL.get("light", {}).get("sky_strength", 0.3)
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = TRIAL.get("light", {}).get("sun_energy", 3.0); sd.angle = math.radians(2); sd.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(-145))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); cam.data.lens = 30; sc.collection.objects.link(cam); sc.camera = cam
    return cam

def ground():
    bpy.ops.mesh.primitive_plane_add(size=90, location=(6, -2, -0.002)); g = bpy.context.active_object
    mat = bpy.data.materials.new("ground"); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.5; nz.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    el[0].position = 0.42; el[0].color = (0.025, 0.022, 0.012, 1); el[1].position = 0.6; el[1].color = (0.045, 0.06, 0.02, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[1].default_value = 0.38; rr.inputs[2].default_value = 0.48; rr.inputs[3].default_value = 0.08; rr.inputs[4].default_value = 0.9
    nt.links.new(nz.outputs["Fac"], rr.inputs[0]); nt.links.new(rr.outputs[0], bs.inputs["Roughness"]); g.data.materials.append(mat)

def figure(x, y, z):
    # a plain grey 1.8 m person: legs, body, arms, head (scale only, never a kit piece)
    mat = bpy.data.materials.new("fig"); mat.use_nodes = True; mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.08, 0.08, 1)
    parts = [("cyl", 0.08, 0.85, (x - 0.1, y, z + 0.425)), ("cyl", 0.08, 0.85, (x + 0.1, y, z + 0.425)),
             ("cyl", 0.19, 0.65, (x, y, z + 1.17)), ("cyl", 0.06, 0.62, (x - 0.26, y, z + 1.17)), ("cyl", 0.06, 0.62, (x + 0.26, y, z + 1.17)),
             ("sph", 0.12, 0, (x, y, z + 1.67))]
    for kind, r, d, loc in parts:
        if kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc)
        else: bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc)
        bpy.context.active_object.data.materials.append(mat)

def bank():
    # wet earth under the buildings and paving (kit.json trial "bank": [x0, x1, y0, y1] rectangles): two scales of
    # noise for colour, wet patches for gloss and a bump, so the ground reads as mud with grain, not a flat colour
    mat = bpy.data.materials.new("bank"); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]
    big = nt.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.35; big.inputs["Detail"].default_value = 6
    fine = nt.nodes.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 18.0; fine.inputs["Detail"].default_value = 10
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = 0.35
    nt.links.new(fine.outputs["Fac"], mix.inputs[0]); nt.links.new(big.outputs["Fac"], mix.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    el[0].position = 0.3; el[0].color = (0.004, 0.004, 0.002, 1); el[1].position = 0.9; el[1].color = (0.06, 0.05, 0.026, 1)
    nt.links.new(mix.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    wet = nt.nodes.new("ShaderNodeMapRange"); wet.inputs[1].default_value = 0.4; wet.inputs[2].default_value = 0.6; wet.inputs[3].default_value = 0.8; wet.inputs[4].default_value = 1.0
    nt.links.new(big.outputs["Fac"], wet.inputs[0]); nt.links.new(wet.outputs[0], bs.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    nt.links.new(fine.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    for x0, x1, y0, y1 in TRIAL.get("bank", []):
        bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, TRIAL.get("bank_top", 0.0) - 0.15)); b = bpy.context.active_object
        b.scale = ((x1 - x0) / 2, (y1 - y0) / 2, 0.15); b.data.materials.append(mat)

def put(src, x, y, z, r, out, sx=1.0, sz=1.0, sy=1.0, rx=0.0):
    o = src.copy(); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_mode = "XYZ"; o.rotation_euler = (math.radians(rx), 0, math.radians(r))
    o.scale = (sx, sy, sz); o.hide_render = False; out.append(o); return o

def assemble(S):
    out = []
    for pl in TRIAL["placements"]:
        n = pl["piece"][4:] if pl["piece"].startswith("own:") else pl["piece"]
        put(S[n], pl["x"], pl["y"], pl["z"], pl["rot"], out, pl.get("sx", 1.0), pl.get("sz", 1.0), pl.get("sy", 1.0), pl.get("rx", 0.0))
    return out

def moss_on(mat):
    if not mat or not mat.use_nodes or mat.get("mossed"): return
    nt = mat.node_tree; bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf: return
    link = next((l for l in nt.links if l.to_socket == bsdf.inputs["Base Color"]), None); src = link.from_socket if link else None
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 6; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.1
    up = nt.nodes.new("ShaderNodeMapRange"); up.inputs[1].default_value = 0.6; up.inputs[2].default_value = 0.92; nt.links.new(sep.outputs["Z"], up.inputs[0])
    cav = nt.nodes.new("ShaderNodeMath"); cav.operation = "SUBTRACT"; cav.inputs[0].default_value = 1.0; nt.links.new(ao.outputs["AO"], cav.inputs[1])
    cav2 = nt.nodes.new("ShaderNodeMapRange"); cav2.inputs[1].default_value = 0.15; cav2.inputs[2].default_value = 0.5; nt.links.new(cav.outputs[0], cav2.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    foot = nt.nodes.new("ShaderNodeMapRange"); foot.inputs[1].default_value = 0.6; foot.inputs[2].default_value = 0.0; nt.links.new(sp.outputs["Z"], foot.inputs[0])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ADD"; a1.use_clamp = True; nt.links.new(cav2.outputs[0], a1.inputs[0]); nt.links.new(foot.outputs[0], a1.inputs[1])
    u2 = nt.nodes.new("ShaderNodeMath"); u2.operation = "MULTIPLY"; u2.inputs[1].default_value = 0.45; nt.links.new(up.outputs[0], u2.inputs[0])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "ADD"; a2.use_clamp = True; nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(u2.outputs[0], a2.inputs[1])
    thr = nt.nodes.new("ShaderNodeMapRange"); thr.inputs[1].default_value = TRIAL.get("light", {}).get("sky_strength", 0.3); thr.inputs[2].default_value = 0.6; nt.links.new(nz.outputs["Fac"], thr.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.use_clamp = True; nt.links.new(a2.outputs[0], mul.inputs[0]); nt.links.new(thr.outputs[0], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    if src: nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (*BRIEF.get("moss_rgb", [0.055, 0.085, 0.022]), 1); nt.links.new(mul.outputs[0], mix.inputs["Factor"]); nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    mat["mossed"] = 1

def dress(S, placed):
    D = TRIAL.get("dress", {}); rnd = random.Random(7); out = []
    for o in placed:
        if not o.name.startswith("own_"):
            for m in o.data.materials: moss_on(m)
    def p(n, x, y, s, z=0.0):
        if n in S:
            o = put(S[n], x, y, z, rnd.uniform(0, 360), out); o.scale = (s, s, s)
    x0, x1, y0, y1 = D.get("area", [-10, 10, -10, 10]); bx = D.get("dense_box")
    for k in range(D.get("count", 0)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(a < x < b and c < y < d for a, b, c, d in D.get("keep_out", [])): continue
        near = any(abs((x if ax == "x" else y) - v) < r for v, ax, r in D.get("dense_near", [])) or bool(bx and bx[0] < x < bx[1] and bx[2] < y < bx[3])
        if not near and rnd.random() < 0.6: continue
        n = "fern"; p(n, x, y, (0.4 if n == "fern" else 1.0) * rnd.uniform(0.8, 1.3))
    for it in D.get("ivy", []): p("ivy", it[0], it[1], it[3] if len(it) > 3 else 0.6, it[2] if len(it) > 2 else 0.0)
    for (x, y) in D.get("rubble", []): p("rubble", x, y, 0.3)
    for (x, y, z) in D.get("on_top", []): p("fern", x, y, 0.3, z)
    return out

CAMS = {int(k): v for k, v in TRIAL["cameras"].items()}

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; cam = world(sc); ground(); bank()
    S = {p: made(p) for p in MADE}
    grade([S[p] for p in MADE if KIT["pieces"][p].get("grade", True)])
    for n in OWNED: S[n] = owned(n)
    placed = assemble(S); [figure(*f) for f in TRIAL.get("figures", [])]
    json.dump(GRADE, open(f"{K}/trial/grade.json", "w"), indent=1)
    tc = [int(c) for c in TRIAL.get("test_cams", [])] or list(CAMS)[:2]
    cams = CAMS if STAGE != "test" else {c: CAMS[c] for c in tc}
    for k, (l, t) in cams.items():
        cam.location = Vector(l); cam.rotation_euler = (Vector(t) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{OUT}/house_bare_cam{k}.png"; bpy.ops.render.render(write_still=True)
    dressed = dress(S, placed)
    for k, (l, t) in cams.items():
        cam.location = Vector(l); cam.rotation_euler = (Vector(t) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{OUT}/house_dressed_cam{k}.png"; bpy.ops.render.render(write_still=True)
    if STAGE in ("test", "house"): return
    for o in placed + dressed: o.hide_render = True
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("Cylinder", "Sphere")): o.hide_render = True
    wm = bpy.data.materials.new("wire"); wm.use_nodes = True; wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
    cam.data.lens = 50; sc.render.resolution_x = sc.render.resolution_y = 900
    for p in MADE:
        s = S[p]; o = s.copy(); o.data = s.data.copy(); bpy.context.collection.objects.link(o); o.location = (40, 40, 0); o.hide_render = False
        d = o.dimensions; rr = max(d) * 1.3; tgt = Vector((40, 40, d.z / 2))
        cam.location = tgt + Vector((rr * 0.6, -rr * 1.05, rr * 0.45)); cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, math.radians(KIT["pieces"][p].get("view_rot", 0)))
        sc.render.filepath = f"{OUT}/piece_{p}.png"; bpy.ops.render.render(write_still=True)
        w = o.modifiers.new("w", "WIREFRAME"); w.thickness = 0.0025 * max(d); w.use_replace = False; w.material_offset = 1
        o.data.materials.append(wm); sc.render.filepath = f"{OUT}/piece_{p}_wire.png"; bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)
    print("RENDERED", flush=True)
main()
